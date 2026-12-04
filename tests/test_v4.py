import asyncio, json, sys
from playwright.async_api import async_playwright
import os
URL=os.environ.get('SK_URL','file:///home/claude/sk-v4/_test.html')
STORY_OFF=os.environ.get('SK_STORY_OFF')=='1'
res=[]
def check(name, ok, detail=''):
    res.append((name, bool(ok), detail)); print(('PASS ' if ok else 'FAIL ')+name+((' :: '+str(detail)) if detail and not ok else ''))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':760})
        pg=await ctx.new_page()
        errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        D=lambda c: pg.evaluate("c => __dbg(c)", c)
        J=lambda c: pg.evaluate("c => JSON.parse(__dbg('JSON.stringify('+c+')'))", c)
        async def fresh(save=None):
            await pg.goto(URL)
            if save is None: await pg.evaluate("localStorage.clear()")
            else:
                if STORY_OFF: save=dict(save, story=False)
                await pg.evaluate("s => localStorage.setItem('smackingKraken.v2', s)", json.dumps(save))
            await pg.reload(); await pg.wait_for_timeout(400)
        # ---- T1 old save loads untouched
        old={'level':3,'score':120,'cleaned':12,'outfit':'yeti','slow':False,'sound':False,'waves':1,'parts':{'wood':7,'metal':9,'rubber':3,'cloth':2,'goo':1,'junk':4,'quack':0},'made':{'pan':True},'gear':'pan','gifts':1,'ship':1,'station':True,'flown':False,'pets':{'gerald':True},'farm':{'crop':'goo','grow':4}}
        await fresh(old)
        S=await J('S')
        check('old save: level, score, outfit kept', S['level']==3 and S['score']==120 and S['outfit']=='yeti', S)
        check('old save: parts, gear, pets, farm, ship kept', S['parts']['metal']==9 and S['gear']=='pan' and S['pets'].get('gerald') and S['farm']['crop']=='goo' and S['ship']==1, S)
        check('old save: new fields get safe defaults', S['st']['smacks']==0 and S['medals']=={}, S.get('st'))
        # ---- T2 boss beaten -> loot swim starts
        await fresh({'level':1,'score':0,'sound':False})
        await pg.click('#pz-btns button:nth-child(3)'); await pg.wait_for_timeout(1300)
        check('level 1 lock still opens', await D('phase')=='play')
        await D("lvlPts=goal()"); await pg.wait_for_timeout(300)
        check('boss appears at the point goal', await D('phase')=='boss')
        await D("boss.hp=1; boss.speed=0; boss.x=kx+off(); tent.on=false"); await pg.mouse.click(200,650); await pg.wait_for_timeout(500)
        check('beating the boss queues the swim', await D('phase')=='swimwait', await D('phase'))
        await pg.wait_for_timeout(2200)
        check('loot swim starts', await D('phase')=='swim' and await D('!!sw'))
        check('HUD shows swim', 'LOOT SWIM' in await pg.inner_text('#because') and 'Loot' in await pg.inner_text('#next'))
        # ---- T3 swim mechanics
        y1=await D('sw.yp'); await pg.wait_for_timeout(500); y2=await D('sw.yp')
        check('swimmer sinks when not tapping', y2>y1, (y1,y2))
        await pg.mouse.click(200,650); await pg.wait_for_timeout(250); y3=await D('sw.yp')
        check('a tap paddles up', y3<y2, (y2,y3))
        await pg.keyboard.press('Space'); await pg.wait_for_timeout(200)
        check('Space key also paddles', await D('sw.taps')>=2)
        before=await D('S.parts.metal')
        await D("sw.items.push({x: sw.x+W*0.3, y: sw.yp/(swBot()-swTop()), kind:'part', k:'metal'})"); await pg.wait_for_timeout(120)
        check('touching a material collects it', await D('S.parts.metal')==before+1 and await D('sw.n')>=1)
        sc=await D('S.score'); await D("sw.items.push({x: sw.x+W*0.3, y: sw.yp/(swBot()-swTop()), kind:'coin'})"); await pg.wait_for_timeout(120)
        check('doubloon adds 2 points', await D('S.score')==sc+2)
        await D("sw.items.push({x: sw.x+W*0.3, y: sw.yp/(swBot()-swTop()), kind:'chest'})"); await pg.wait_for_timeout(120)
        n0=await D('sw.n'); tot0=await D('total()')
        check('chest gives 4 materials', n0>=5, n0)
        await D("sw.haz=[{x: sw.x+W*0.3, y: sw.yp/(swBot()-swTop()), type:'grump', ph:0}]"); await pg.wait_for_timeout(150)
        n1=await D('sw.n'); tot1=await D('total()')
        check('bonk drops 2 materials, swim continues', await D('sw.bonks')==1 and n1==n0-2 and tot1==tot0-2 and await D('phase')=='swim', (n0,n1,tot0,tot1))
        await D("sw.haz=[{x: sw.x+W*0.3, y: sw.yp/(swBot()-swTop()), type:'jelly', ph:0}]"); await pg.wait_for_timeout(150)
        check('brief safety after a bonk (no double hit)', await D('sw.bonks')==1)
        await D("sw.haz=[]; sw.items=[]; sw.next=1e9; sw.idle=0; sw.yp=30*u"); await pg.wait_for_timeout(5200)
        mid=await D('Math.abs(sw.yp-(swBot()-swTop())/2)/(swBot()-swTop())')
        check('float assist: no taps drifts to the middle', mid<0.15, mid)
        await pg.screenshot(path='/home/claude/sk-tests/swim_empty.png')
        await D("sw.next=sw.x+W*0.5"); await pg.wait_for_timeout(2500)
        await pg.screenshot(path='/home/claude/sk-tests/swim.png')
        lvl=await D('S.level'); await D("sw.x=sw.len-1"); await pg.wait_for_timeout(300)
        check('reaching the end returns to the cage scene', await D('phase')=='chain' and await D('sw===null'))
        await pg.wait_for_timeout(4500)
        check('then chained up and next level', await D('S.level')==lvl+1 and await D('phase')=='locked')
        saved=json.loads(await pg.evaluate("localStorage.getItem('smackingKraken.v2')"))
        check('save holds level, swim count and medal', saved['level']==lvl+1 and saved['st']['swims']==1 and saved['medals'].get('swim') is True, saved.get('st'))
        # ---- T4 reload keeps everything
        partsA=await J('S.parts'); await pg.reload(); await pg.wait_for_timeout(400)
        S=await J('S')
        check('reload keeps level, parts, stats, medals', S['level']==lvl+1 and S['parts']==partsA and S['st']['swims']==1 and S['medals'].get('swim') is True)
        # ---- T5 medals room
        await D("S.station=true; hud()"); 
        if await pg.is_visible('#b-menu'): await pg.click('#b-menu')
        await pg.click('#b-craft'); await pg.click('#r-medal'); await pg.wait_for_timeout(200)
        txt=await pg.inner_text('#c-list')
        check('Medals room lists earned and locked medals', 'EARNED: Water Level Survivor' in txt and 'Not yet: Century' in txt and (await pg.inner_text('#ct'))=='Medals')
        await pg.click('#r-craft'); check('Craft room still opens', 'THINGS TO BUILD' in await pg.inner_text('#c-list'))
        await pg.click('#r-tank'); await pg.click('#r-farm'); await pg.click('#c-close')
        # medal pays once
        await fresh({'level':2,'score':10,'sound':False,'st':{'smacks':99}})
        j0=await D('S.parts.junk'); await D("S.st.smacks=100; save()"); j1=await D('S.parts.junk'); await D("save(); save()"); j2=await D('S.parts.junk')
        check('medal reward pays exactly once', j1==j0+5 and j2==j1, (j0,j1,j2))
        # ---- T6 new lock mini games
        await fresh({'level':5,'score':200,'sound':False})
        check('level 5 uses the odd-one-out lock', await D('lock.type')=='odd' and 'Odd one out' in await pg.inner_text('#pz-title'))
        btn=pg.locator('#pz-btns button', has_text='Anchor'); wrong=pg.locator('#pz-btns button', has_text='Rubber duck')
        await wrong.click(); check('wrong answer gives a hint, stays locked', 'Not that one' in await pg.inner_text('#pz-msg') and await D('phase')=='locked')
        await btn.click(); await pg.wait_for_timeout(1400)
        check('right answer releases', await D('phase')=='play')
        check('level 5 twist is set and announced', await D('twist')=='rush' and 'RUSH' in (await D('banner?banner.text:""')), await D('twist'))
        await fresh({'level':10,'score':300,'sound':False})
        check('level 10 uses the pairs lock', await D('lock.type')=='pairs')
        names={}
        for i in range(0,6,2):
            for k in (i,i+1):
                await pg.click(f'#pz-btns button:nth-child({k+1})'); names[k]=await pg.inner_text(f'#pz-btns button:nth-child({k+1})')
            await pg.wait_for_timeout(1250)
        byname={}
        for k,v in names.items(): byname.setdefault(v,[]).append(k)
        for v,ks in byname.items():
            for k in ks:
                if not await pg.is_disabled(f'#pz-btns button:nth-child({k+1})'): await pg.click(f'#pz-btns button:nth-child({k+1})')
            await pg.wait_for_timeout(150)
        await pg.wait_for_timeout(1200)
        check('matching all three pairs releases', await D('phase')=='play', names)
        await fresh({'level':7,'score':300,'sound':False}); await D("unlock('t')"); await pg.wait_for_timeout(200)
        check('level 7 twist is fog', await D('twist')=='fog')
        # ---- T7 tricksters
        await D("targets=[]; const s=spawn('sub'); s.x=kx+off(); s.speed=0; s.age=2.5")
        await pg.wait_for_timeout(60)
        check('a dived submarine cannot be hit', await D("targets[0].down===true && !inZone(targets[0])"))
        await D("targets[0].age=0.2"); await pg.wait_for_timeout(60)
        check('a surfaced submarine can be hit', await D("targets[0].down===false && inZone(targets[0])"))
        await D("targets=[]; lvlPts=goal()"); await pg.wait_for_timeout(300)
        await D("boss.hp=7; boss.speed=0; boss.x=kx+off(); tent.on=false"); await pg.mouse.click(200,650); await pg.wait_for_timeout(500)
        check('boss calls ducklings at later levels', await D("targets.filter(t=>t.type==='duckling').length")==2, await D('boss&&boss.hp'))
        # ---- T8 land level + Bigfoot ride
        await fresh({'level':6,'score':300,'sound':False})
        check('level 6 is a land level', await D('isLandLevel()') is True)
        await D("unlock('test')"); await pg.wait_for_timeout(200)
        check('land level announced, road is flat', 'Land level' in await D('banner.text') and await D('wave(10)===surfY && wave(300)===surfY'))
        await pg.wait_for_timeout(6000)
        kinds=await J("targets.map(t=>t.type)")
        check('land level spawns traffic only', len(kinds)>0 and all(k in ('car','bus','icecream','house','trash','nessie','bigfoot','yeti','mothman') for k in kinds), kinds)
        z0=await D('zone'); await D("lvlPts=Math.ceil(goal()*0.5)"); await pg.wait_for_timeout(700)
        check('Bigfoot ride starts mid level', await D('ride>0') and await D('S.st.rides')==1 and await D('zone')>z0)
        await D("targets=[]; const c=spawn('car'); c.x=kx+off(); c.speed=0; tent.on=false"); sc=await D('S.score'); await pg.mouse.click(200,650); await pg.wait_for_timeout(600)
        check('ride doubles points (car 2 -> 4)', await D('S.score')==sc+4, (sc, await D('S.score')))
        await pg.screenshot(path='/home/claude/sk-tests/land_ride.png')
        await D("ride=0.05"); await pg.wait_for_timeout(400)
        check('ride ends cleanly, ring size restored', await D('ride')==0 and abs(await D('zone')-z0)<0.01)
        check('Piggyback medal earned on save', (await D("save(); S.medals.ride"))==True)
        # ---- T9 soak: random play across a full level cycle, incl. swim
        await fresh({'level':9,'score':500,'sound':False,'cleaned':20})
        await D("unlock('soak')")
        import random
        random.seed(4)
        swam=False
        for i in range(520):
            await pg.mouse.click(200,650); await pg.wait_for_timeout(random.choice([120,200,320]))
            ph=await D('phase')
            if ph=='play' and i==60: await D("lvlPts=goal()")
            if ph=='boss' and i%10==0: await D("if(boss){boss.hp=Math.min(boss.hp,2)}")
            if ph=='swim': swam=True
            if ph=='locked': break
        check('soak: level 9 played through boss, swim and re-chain', swam and await D('S.level')==10, (await D('phase'), await D('S.level')))
        # ---- T10 landscape + reduced motion
        ctx2=await b.new_context(viewport={'width':800,'height':360}, reduced_motion='reduce')
        p2=await ctx2.new_page(); e2=[]; p2.on('pageerror',lambda e:e2.append(str(e)))
        await p2.goto(URL); await p2.evaluate("localStorage.setItem('smackingKraken.v2', JSON.stringify({level:4,score:300,sound:false,story:false}))"); await p2.reload(); await p2.wait_for_timeout(300)
        await p2.evaluate("__dbg(\"unlock('x'); startSwim()\")")
        for i in range(40):
            await p2.mouse.click(400,300); await p2.wait_for_timeout(150)
        await p2.screenshot(path='/home/claude/sk-tests/swim_landscape.png')
        check('landscape + reduced motion: swim runs with no errors', not e2 and await p2.evaluate("__dbg('phase')")=='swim', e2)
        await ctx2.close()
        check('no page errors in the whole run', not errs, errs[:3])
        await b.close()
    passed=sum(1 for r in res if r[1]); print(f'RESULT {passed} of {len(res)} checks passed')
    json.dump(res, open('/home/claude/sk-tests/results.json','w'))
asyncio.run(main())
