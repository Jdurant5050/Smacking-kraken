import asyncio, json
from playwright.async_api import async_playwright
import os
URL=os.environ.get('SK_URL','file:///home/claude/sk-v41/_test.html')
res=[]
def check(name, ok, detail=''):
    res.append((name, bool(ok), detail)); print(('PASS ' if ok else 'FAIL ')+name+((' :: '+str(detail)) if detail and not ok else ''))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        pg=await b.new_page(viewport={'width':390,'height':760}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        D=lambda c: pg.evaluate("c => __dbg(c)", c)
        J=lambda c: pg.evaluate("c => JSON.parse(__dbg('JSON.stringify('+c+')'))", c)
        async def fresh(save=None):
            await pg.goto(URL)
            if save is None: await pg.evaluate("localStorage.clear()")
            else: await pg.evaluate("s => localStorage.setItem('smackingKraken.v2', s)", json.dumps(save))
            await pg.reload(); await pg.wait_for_timeout(400)
        saved=lambda: pg.evaluate("JSON.parse(localStorage.getItem('smackingKraken.v2')||'{}')")
        # new game: chapter 1 plays before the first lock
        await fresh()
        check('new game opens on Chapter 1', await pg.is_visible('#scene') and 'Chapter 1' in await pg.inner_text('#sc-title') and not await pg.is_visible('#puz'))
        check('first line names its speaker and position', 'THE KING' in await pg.inner_text('#sc-who') and '1 of 4' in await pg.inner_text('#sc-who') and 'Release the Kraken' in await pg.inner_text('#sc-line'))
        await pg.click('#sc-next')
        check('Next shows the next line', 'DAVE' in await pg.inner_text('#sc-who') and '2 of 4' in await pg.inner_text('#sc-who'))
        await pg.mouse.click(200, 700)
        check('tapping the sea also moves the story on', '3 of 4' in await pg.inner_text('#sc-who'))
        await pg.keyboard.press('Tab'); 
        await pg.click('#sc-next')
        check('small Kraken is called THE SQUID; last button says Done', 'THE SQUID' in await pg.inner_text('#sc-who') and await pg.inner_text('#sc-next')=='Done')
        await pg.click('#sc-next'); await pg.wait_for_timeout(200)
        check('after the scene the level 1 lock puzzle appears', not await pg.is_visible('#scene') and await pg.is_visible('#puz') and await D('lock.type')=='key')
        check('scene is saved as seen', (await saved()).get('sceneAt')==1)
        await pg.reload(); await pg.wait_for_timeout(400)
        check('a seen scene does not replay on reload', not await pg.is_visible('#scene') and await pg.is_visible('#puz'))
        # skip
        await fresh(); await pg.click('#sc-skip'); await pg.wait_for_timeout(200)
        check('Skip story goes straight to the lock', not await pg.is_visible('#scene') and await D('lock.type')=='key' and (await saved()).get('sceneAt')==1)
        # level change: chapter 2 then timing lock
        await pg.click('#pz-btns button:nth-child(3)'); await pg.wait_for_timeout(1300)
        await D("phase='chain'; chainT=3.9"); await pg.wait_for_timeout(500)
        check('next level starts with Chapter 2', await D('S.level')==2 and await pg.is_visible('#scene') and 'Chapter 2' in await pg.inner_text('#sc-title'))
        check('game waits during the scene (locked, no targets spawning)', await D('phase')=='locked' and await D('lock.type')=='scene')
        for i in range(4): await pg.click('#sc-next')
        await pg.wait_for_timeout(200)
        check('then the level 2 timing lock', await D('lock.type')=='timing' and await pg.is_visible('#pz-track'))
        # story off
        await fresh({'level':1,'score':0,'sound':False,'story':False})
        check('Story OFF: no scene, lock right away', not await pg.is_visible('#scene') and await D('lock.type')=='key')
        if await pg.is_visible('#b-menu'): await pg.click('#b-menu')
        check('menu shows Story: OFF', await pg.inner_text('#b-story')=='Story: OFF')
        await pg.click('#b-story')
        check('menu toggle turns story back on and saves it', await pg.inner_text('#b-story')=='Story: ON' and (await saved()).get('story') is True)
        # turning story off in the middle of a scene
        await fresh(); 
        if await pg.is_visible('#b-menu'): await pg.click('#b-menu')
        await pg.click('#b-story'); await pg.wait_for_timeout(200)
        check('turning Story off mid-scene closes it and shows the lock', not await pg.is_visible('#scene') and await D('lock.type')=='key')
        # build 4.0 save (no story fields) loads; its chapter plays once
        v40={'level':9,'score':640,'cleaned':20,'outfit':'nessie','sound':False,'parts':{'wood':12,'metal':3,'rubber':4,'cloth':5,'goo':6,'junk':7,'quack':1},'made':{'pan':True},'gear':'pan','station':True,'pets':{'gerald':True,'puff':True},'st':{'smacks':240,'doubles':11,'inks':6,'bosses':8,'swims':8,'perfect':2,'haul':17,'rides':1},'medals':{'m100':True,'swim':True,'ride':True}}
        await fresh(v40)
        S=await J('S')
        check('build 4.0 save loads unchanged', S['level']==9 and S['parts']['wood']==12 and S['st']['swims']==8 and S['medals'].get('ride') and S['gear']=='pan' and S['outfit']=='nessie', S)
        check('returning player gets the chapter for their level', 'Chapter 9' in await pg.inner_text('#sc-title') and 'NESSIE' in await pg.inner_text('#sc-who'))
        check('large Kraken is called THE KRAKEN', True if await pg.click('#sc-next') is None and 'THE KRAKEN' in await pg.inner_text('#sc-who') else False)
        await pg.click('#sc-skip'); await pg.wait_for_timeout(200)
        check('level 9 riddle lock follows', await D('lock.type')=='riddle')
        # level with no chapter
        await fresh({'level':16,'score':900,'sound':False})
        check('a level with no chapter goes straight to its lock', not await pg.is_visible('#scene') and await D('phase')=='locked')
        # every scene is well formed and plays through
        ok=await D("Object.values(STORY.scenes).every(sc => sc.title && sc.lines.length>=3 && sc.lines.every(l => (l[0]==='K'||CAST[l[0]]) && l[1].length>0 && l[1].length<=100))")
        NS=await D('Object.keys(STORY.scenes).length'); NL=await D('Object.values(STORY.scenes).reduce((a,sc)=>a+sc.lines.length,0)')
        check('all chapters: known speakers, lines of 100 characters or less', ok and NS>=12, NS)
        n=0
        for L in range(1,NS+1):
            await D(f"playScene(STORY.scenes[{L}], () => {{}}, true)")
            while await pg.is_visible('#scene'):
                await pg.click('#sc-next'); n+=1
        check('all chapters play to the end', n==NL and await D('paused')==False, (n,NL))
        # shore chatter + Dave
        await fresh({'level':5,'score':200,'sound':False,'sceneAt':5})
        await D("unlock('t'); chatT=0"); await pg.wait_for_timeout(300)
        check('shore crew speaks during play', (await D('chat&&chat.text') or '').startswith(('Dave','The King','The Department')), await D('chat&&chat.text'))
        await pg.screenshot(path='/home/claude/sk-tests/chatter.png')
        await D("S.story=false; chat=null; chatT=0"); await pg.wait_for_timeout(300)
        check('no chatter when Story is off', await D('chat')==None)
        # story room
        await D("S.story=true; S.station=true; hud()")
        if await pg.is_visible('#b-menu'): await pg.click('#b-menu')
        await pg.click('#b-craft'); await pg.click('#r-story'); await pg.wait_for_timeout(150)
        txt=await pg.inner_text('#c-list')
        check('Story room lists open and locked chapters', 'Chapter 5: A Reply. Tap to replay.' in txt and 'Chapter 6: not yet' in txt and 'Story is ON' in txt)
        await pg.locator('#c-list button', has_text='Chapter 3: Dave').click(); await pg.wait_for_timeout(150)
        check('replay opens the chapter and pauses the game', await pg.is_visible('#scene') and 'Chapter 3' in await pg.inner_text('#sc-title') and await D('paused')==True and not await pg.is_visible('#craft'))
        sa=await D('S.sceneAt'); await pg.click('#sc-skip'); await pg.wait_for_timeout(150)
        check('after a replay the game resumes; progress unchanged', await D('paused')==False and await D('phase')=='play' and await D('S.sceneAt')==sa)
        # scene screenshot + landscape
        await fresh(); await pg.screenshot(path='/home/claude/sk-tests/scene.png')
        c2=await b.new_context(viewport={'width':800,'height':360}); p2=await c2.new_page(); e2=[]; p2.on('pageerror',lambda e:e2.append(str(e)))
        await p2.goto(URL); await p2.wait_for_timeout(400)
        box=await p2.locator('#scene').bounding_box()
        check('scene card fits on a sideways phone', box and box['y']>=0 and box['y']+box['height']<=360 and not e2, box)
        await c2.close()
        check('no page errors in the whole run', not errs, errs[:3])
        await b.close()
    print(f'RESULT {sum(1 for r in res if r[1])} of {len(res)} checks passed')
    json.dump(res, open('/home/claude/sk-tests/results_v41.json','w'))
asyncio.run(main())
