import asyncio, json
from playwright.async_api import async_playwright
URL='file:///home/claude/sk-v43/_test.html'
res=[]
def check(name, ok, detail=''):
    res.append((name, bool(ok), detail)); print(('PASS ' if ok else 'FAIL ')+name+((' :: '+str(detail)) if detail and not ok else ''))
STUB="window.__vib=[]; navigator.vibrate = p => { window.__vib.push({t: performance.now(), p: Array.isArray(p) ? p.slice() : p}); return true; };"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        ctx=await b.new_context(viewport={'width':390,'height':760}); await ctx.add_init_script(STUB)
        pg=await ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
        D=lambda c: pg.evaluate("c => __dbg(c)", c)
        J=lambda c: pg.evaluate("c => JSON.parse(__dbg('JSON.stringify('+c+')'))", c)
        vib=lambda: pg.evaluate("window.__vib")
        clr=lambda: pg.evaluate("window.__vib=[]")
        saved=lambda: pg.evaluate("JSON.parse(localStorage.getItem('smackingKraken.v2')||'{}')")
        async def fresh(save=None):
            await pg.goto(URL)
            if save is None: await pg.evaluate("localStorage.clear()")
            else: await pg.evaluate("s => localStorage.setItem('smackingKraken.v2', s)", json.dumps(save))
            await pg.reload(); await pg.wait_for_timeout(400)
        # ---------- the King's Contest: crack the safe by feel
        await fresh({'level':4,'score':300,'sound':False,'sceneAt':4})
        check("level 4 opens with the King's Contest", await D('lock.type')=='contest' and 'crack the safe' in await pg.inner_text('#pz-title') and 'THE KING' in await pg.inner_text('#pz-msg'))
        check('dial track shows, secret spot is not drawn', await pg.is_visible('#pz-track') and not await pg.is_visible('#pz-zone') and await pg.is_visible('#pz-heat'))
        a1=await pg.evaluate("document.getElementById('pz-arrow').style.left"); await pg.wait_for_timeout(500); a2=await pg.evaluate("document.getElementById('pz-arrow').style.left")
        check('the dial sweeps by itself', a1!=a2, (a1,a2))
        # ticking speeds up near the secret spot
        await D("lock.game.target = safePos() > 0.5 ? 0.02 : 0.98"); await clr(); await pg.wait_for_timeout(1200); far=len(await vib())
        await D("window.__pin = setInterval(() => { if (lock.game) lock.game.target = safePos(); }, 16)"); await clr(); await pg.wait_for_timeout(1200); near=await vib()
        check('phone ticks much faster near the secret spot', len(near) >= far*3 and far>=1, (far, len(near)))
        check('near ticks are stronger (longer buzz) than far ticks', near and max(v['p'] for v in near if isinstance(v['p'],(int,float)))==30)
        check('screen clue says HOT at the spot', 'HOT' in await pg.inner_text('#pz-heat'))
        parts0=await D('total()')
        await pg.locator('#pz-btns button', has_text='Stop the dial').click(); await pg.wait_for_timeout(100)
        check('stopping on the spot opens a tumbler with a clunk buzz', await D('lock.game.n')==1 and 'Tumbler 1 of 3' in await pg.inner_text('#pz-msg') and any(v['p']==[40,30,90] for v in await vib()))
        await pg.evaluate("clearInterval(window.__pin)"); await D("lock.game.target = safePos() > 0.5 ? 0.02 : 0.98"); await pg.wait_for_timeout(80)
        ht=await pg.inner_text('#pz-heat')
        check('screen clue goes cold away from the spot', any(w in ht for w in ('Cold','Cool','Warm')) and 'HOT' not in ht, ht)
        await pg.locator('#pz-btns button', has_text='Stop the dial').click()
        check('stopping in the wrong place: the King heckles, nothing lost', await D('lock.game.miss')==1 and await D('lock.game.n')==1 and 'THE KING' in await pg.inner_text('#pz-msg'))
        await pg.locator('#pz-btns button', has_text='Hide the clue').click(); await pg.wait_for_timeout(80)
        check('clue can be hidden for feel-only play', 'Clue hidden' in await pg.inner_text('#pz-heat') and await D('lock.game.blind')==True)
        await D("window.__pin = setInterval(() => { if (lock.game) lock.game.target = safePos(); }, 16)"); await pg.wait_for_timeout(60)
        await pg.locator('#pz-btns button', has_text='Stop the dial').click(); await pg.wait_for_timeout(60)
        await pg.locator('#pz-btns button', has_text='Stop the dial').click(); await pg.wait_for_timeout(150)
        await pg.evaluate("clearInterval(window.__pin)")
        S=await J('S')
        check('three tumblers wins the contest (feel-only gives 5 parts)', S['st']['contests']==1 and S['st']['blind']==1 and S['st']['safes']==1 and S['safeAt']==4, S['st'])
        check('medals for the contest are awarded', S['medals'].get('safe') and S['medals'].get('feel'))
        await pg.wait_for_timeout(2500)
        check('then the usual tap-to-release, with the King sulking', await D('lock.type')=='none' and not await pg.is_visible('#puz') and 'sulking' in await D('banner.text'))
        check('timing-lock box is restored for other puzzles', await pg.evaluate("document.getElementById('pz-zone').hidden")==False)
        await pg.mouse.click(200,700); await pg.wait_for_timeout(300)
        check('tap releases the Kraken as before', await D('phase')=='play')
        await pg.reload(); await pg.wait_for_timeout(400)
        check('a finished contest does not replay after reload', await D('lock.type')=='none')
        # losing path
        await fresh({'level':8,'score':500,'sound':False,'sceneAt':8})
        check('level 8 also has a contest, with a different stolen item', await D('lock.type')=='contest')
        for i in range(3): await D("lock.game.target = safePos() > 0.5 ? 0.02 : 0.98"); await pg.locator('#pz-btns button', has_text='Stop the dial').click()
        await D("window.__pin = setInterval(() => { if (lock.game) lock.game.target = safePos(); }, 16)"); await pg.wait_for_timeout(60)
        for i in range(3): await pg.locator('#pz-btns button', has_text='Stop the dial').click(); await pg.wait_for_timeout(60)
        await pg.evaluate("clearInterval(window.__pin)"); await pg.wait_for_timeout(2500)
        check('3 misses: the King claims the win, the game still goes on', await D('S.st.contests')==0 and await D('lock.type')=='none' and 'says he won' in await D('banner.text'))
        # story off: no contest
        await fresh({'level':4,'score':300,'sound':False,'story':False})
        check('Story OFF: no contest, no King', await D('lock.type')=='none' and await pg.evaluate("document.getElementById('royal').hidden"))
        # ---------- decrees
        ids={}
        for L in (3,4,5,6,7,8):
            await fresh({'level':L,'score':300,'sound':False,'sceneAt':L,'safeAt':L})
            await D("unlock('t')"); await pg.wait_for_timeout(120); ids[L]=await D('decree')
            if L==3: check('a royal decree is posted when the level starts', await pg.is_visible('#royal') and 'ROYAL DECREE' in await pg.inner_text('#royal'))
            if L==4: check('decree: points renamed King Points', await pg.inner_text('#count small')=='King Points')
            if L==5:
                check('decree: boats 12 percent faster', abs(await D("(() => { targets=[]; const a=spawn('row').speed; decree=null; const b=spawn('row').speed; decree='faster'; return a/b; })()")-1.12)<0.001)
            if L==7:
                await D("S.score=50; hits=9; targets=[]; const c=spawn('row'); c.x=kx+off(); c.speed=0; tent.on=false"); await pg.mouse.click(200,700); await pg.wait_for_timeout(600)
                check('decree: smack tax takes 1 point on the 10th smack', await D('S.score')==50+1-1 and await D("pops.some(p=>p.text.startsWith('Royal tax'))"), await D('S.score'))
        check('six different decrees rotate by level', ids=={3:'tuesday',4:'rename',5:'faster',6:'crown',7:'tax',8:'cheer'}, ids)
        await D("royalT=0.05"); await pg.wait_for_timeout(300)
        check('royal notices go away by themselves', not await pg.is_visible('#royal'))
        await D("noticeT=0"); await pg.wait_for_timeout(300)
        check('the King nags the player directly during play', await pg.is_visible('#royal') and 'ROYAL NOTICE' in await pg.inner_text('#royal'))
        box=await pg.locator('#royal').bounding_box()
        check('the notice does not block taps', await pg.evaluate("getComputedStyle(document.getElementById('royal')).pointerEvents")=='none' and box['y']+box['height']<=760)
        # ---------- the King as a boss, credit stealing
        await fresh({'level':5,'score':300,'sound':False,'sceneAt':5})
        await pg.locator('#pz-btns button', has_text='Anchor').click(); await pg.wait_for_timeout(1400)
        await D("lvlPts=goal()"); await pg.wait_for_timeout(300)
        check('level 5 boss is the King in his swan', await D('boss.king')==True and 'Royal Swan' in await D('boss.name'))
        await pg.screenshot(path='/home/claude/sk-tests/king_boss.png')
        await D("boss.speed=0; boss.x=kx+off(); tent.on=false"); await pg.mouse.click(200,700); await pg.wait_for_timeout(600)
        check('the King complains when smacked', await D("pops.some(p=>KINGSAY.ouch.includes(p.text))"))
        await D("boss.hp=1; boss.speed=0; boss.x=kx+off(); tent.on=false"); await pg.wait_for_timeout(500); await pg.mouse.click(200,700); await pg.wait_for_timeout(600)
        check('beating the King counts and still leads to the loot swim', await D('S.st.kings')==1 and await D('phase')=='swimwait')
        await pg.wait_for_timeout(2300)
        await clr(); await D("sw.haz=[{x: sw.x+W*0.3+150*u, y: sw.yp/(swBot()-swTop()), type:'grump', ph:0}]; sw.inv=9"); await pg.wait_for_timeout(120)
        check('swim: a warning buzz when a grump is coming', any(v['p']==[10,40,10] for v in await vib()) and await D('sw.haz[0].warned')==True)
        await D("sw.x=sw.len-1"); await pg.wait_for_timeout(400)
        rs=await pg.inner_text('#reason'); cr=await J('CREDIT'); lab=await pg.inner_text('#count small')
        check('level clear: the King steals the credit on the sign', any(c in rs for c in cr) and 'his' in lab, (rs,lab))
        # ---------- haptic signatures + buzz switch
        await fresh({'level':1,'score':0,'sound':False})
        await clr(); await pg.click('#sc-next'); await pg.click('#sc-next'); await pg.click('#sc-next')
        pats=[v['p'] for v in await vib()]
        check('each speaker has their own buzz pattern (Dave, King, Kraken)', [15,60,15] in pats and [60,40,20,40,20] in pats and [10,20,10,20,10] in pats, pats)
        if await pg.is_visible('#b-menu'): await pg.click('#b-menu')
        await pg.click('#b-buzz'); l1=await pg.inner_text('#b-buzz'); await pg.click('#b-buzz'); await clr()
        check('Buzz dial cycles FULL, LIGHT, OFF and is saved', l1=='Buzz: LIGHT' and await pg.inner_text('#b-buzz')=='Buzz: OFF' and (await saved()).get('buzzLv')==0)
        await pg.mouse.click(200,700); await pg.wait_for_timeout(200)
        await D("buzz(50); fx('wood')")
        check('with Buzz off the phone never vibrates', len(await vib())==0, await vib())
        # ---------- story edits
        t11=await J("STORY.scenes[11].lines.map(l=>l[1]).join(' ')")
        check('chapter 11: the King stays petty (no bucket for him)', 'bucket' not in t11 and 'decree' in t11)
        check('chapter 13 exists', 'True King of the Seas' in await D('STORY.scenes[13].title'))
        # ---------- saves
        v41={'level':9,'score':640,'sound':False,'story':True,'sceneAt':9,'parts':{'wood':12,'metal':3,'rubber':4,'cloth':5,'goo':6,'junk':7,'quack':1},'st':{'smacks':240,'doubles':11,'inks':6,'bosses':8,'swims':8,'perfect':2,'haul':17,'rides':1},'medals':{'m100':True,'swim':True}}
        await fresh(v41); S=await J('S')
        check('build 4.1 save loads unchanged, new fields default safely', S['level']==9 and S['parts']['wood']==12 and S['st']['swims']==8 and S['st']['contests']==0 and S['buzz'] is True and S['safeAt']==0)
        # sideways
        c2=await b.new_context(viewport={'width':800,'height':360}); await c2.add_init_script(STUB); p2=await c2.new_page(); e2=[]; p2.on('pageerror',lambda e:e2.append(str(e)))
        await p2.goto(URL); await p2.evaluate("localStorage.setItem('smackingKraken.v2', JSON.stringify({level:4,score:300,sound:false,sceneAt:4}))"); await p2.reload(); await p2.wait_for_timeout(500)
        bx=await p2.locator('#puz').bounding_box()
        await p2.screenshot(path='/home/claude/sk-tests/safe_landscape.png')
        check('contest card fits on a sideways phone', bx and bx['y']>=0 and bx['y']+bx['height']<=360 and not e2, bx)
        await c2.close()
        await fresh({'level':4,'score':300,'sound':False,'sceneAt':4}); await pg.wait_for_timeout(300); await pg.screenshot(path='/home/claude/sk-tests/safe.png')

        # ================= build 4.3 =================
        async def contest(level, kind, extra=None):
            sv={'level':level,'score':400,'sound':False,'sceneAt':level,'st':{'safes':['safe','knock','stamp','seek','nibble'].index(kind)}}
            if extra: sv.update(extra)
            await fresh(sv)
            return await D('lock.game && lock.game.kind')
        # --- Dave's secret knock
        check("contests rotate: second one is Dave's secret knock", await contest(7,'knock')=='knock' and 'secret knock' in await pg.inner_text('#pz-title'))
        for rnd in range(2):
            await pg.wait_for_function("() => __dbg('lock.game && lock.game.listening === true')", timeout=9000)
            if rnd==0:
                await clr(); await pg.locator('#pz-btns button', has_text='Feel it again').click()
                await pg.wait_for_function("() => __dbg('lock.game.listening === true')", timeout=9000)
                gaps=await J('lock.game.gaps'); pulses=[v for v in await vib() if v['p']==35]
                check('the knock is played as one buzz per knock', len(pulses)==len(gaps)+1, (len(pulses),gaps))
                ds=[pulses[i+1]['t']-pulses[i]['t'] for i in range(len(pulses)-1)]
                check('long pauses in the buzz are clearly longer than short ones', all((d>500)==(g==1) for d,g in zip(ds,gaps)), (ds,gaps))
                check('the pattern is also drawn on screen with a dash for the long pause', '—' in await pg.inner_text('#pz-heat'))
            gaps=await J('lock.game.gaps')
            kb=pg.locator('#pz-btns button', has_text='Knock').first
            await kb.click()
            for g in gaps:
                await pg.wait_for_timeout(820 if g else 180); await kb.click()
            await pg.wait_for_timeout(200)
        check('knocking the rhythm back twice wins', await D('S.st.contests')==1 and await D('lock.game.done')==True, await J('[S.st.contests, lock.game.miss]'))
        # a wrong rhythm
        await contest(7,'knock'); await pg.wait_for_function("() => __dbg('lock.game && lock.game.listening === true')", timeout=9000)
        kb=pg.locator('#pz-btns button', has_text='Knock').first
        for i in range(4): await kb.click(); await pg.wait_for_timeout(120)
        check('a wrong rhythm is a miss and it plays again', await D('lock.game.miss')==1 and 'Feel it again' in await pg.inner_text('#pz-msg'))
        # --- Department stamps
        check('third contest is Department stamps', await contest(8,'stamp')=='stamp')
        await clr(); seen=0; last=None
        for i in range(400):
            st=await J('lock.game ? {i: lock.game.i, ok: !!(lock.game.cur && lock.game.cur.ok), hit: !!(lock.game.cur && lock.game.cur.hit), done: lock.game.done} : null')
            if not st or st['done']: break
            if st['i']!=last:
                last=st['i']; seen+=1
                if st['ok']: await pg.locator('#pz-btns button', has_text='STAMP').click()
            await pg.wait_for_timeout(60)
        vs=[v['p'] for v in await vib()]
        check('approved forms buzz twice short, denied forms buzz once long', [25,60,25] in vs and [120] in vs)
        check('stamping only the approved forms wins', await D('S.st.contests')==1 and await D('lock.game.miss')==0, await J('[S.st.contests, lock.game.miss, lock.game.n]'))
        await contest(8,'stamp'); await D('lock.game.seq=[true,false,false,true,false,true,false,true]')
        for i in range(260):
            st=await J('lock.game ? {done: lock.game.done} : null')
            if not st or st['done']: break
            await pg.locator('#pz-btns button', has_text='STAMP').click(force=True); await pg.wait_for_timeout(80)
        await pg.wait_for_timeout(2600)
        check('stamping everything loses: the King gets a trophy, play goes on', await D('S.ktro')==1 and await D('S.st.contests')==0 and await D('lock.type')=='none', await J('[S.ktro,S.st.contests]'))
        # --- Bigfoot hide and seek
        check('fourth contest is Bigfoot hide and seek', await contest(13,'seek')=='seek' and await pg.is_visible('#pz-pad'))
        for f in range(2):
            r=await pg.locator('#pz-pad').bounding_box(); sp=await J('lock.game.spot')
            fx,fy=r['x']+r['width']*(1-sp['x'] if abs(sp['x']-0.5)<0.2 else 1-sp['x']), r['y']+r['height']*(1-sp['y'])
            await pg.mouse.move(fx,fy); await pg.mouse.down(); await pg.wait_for_timeout(250)
            cold=await pg.inner_text('#pz-heat')
            await pg.mouse.move(r['x']+r['width']*sp['x'], r['y']+r['height']*sp['y'], steps=6); await pg.wait_for_timeout(200)
            if f==0: check('sliding onto Bigfoot turns the clue HOT', 'HOT' in await pg.inner_text('#pz-heat') and 'HOT' not in cold, cold)
            await pg.wait_for_timeout(900); await pg.mouse.up(); await pg.wait_for_timeout(150)
        check('holding on him twice finds Bigfoot and wins', await D('S.st.contests')==1 and await D('lock.game.done')==True)
        # --- Nessie's nibble
        check("fifth contest is Nessie's nibble", await contest(14,'nibble',{'sceneAt':14})=='nibble')
        await pg.locator('#pz-btns button', has_text='PULL').click()
        check('pulling on a tease is a miss', await D('lock.game.miss')==1 and 'Too soon' in await pg.inner_text('#pz-msg'))
        await clr()
        for c in range(3):
            await pg.wait_for_function("() => __dbg(\"lock.game && lock.game.state === 'bite'\")", timeout=15000)
            await pg.locator('#pz-btns button', has_text='PULL').click(); await pg.wait_for_timeout(100)
        vs=[v['p'] for v in await vib()]
        check('teases are tiny buzzes, the real bite is one big buzz', 12 in vs and [150] in vs)
        check('three good pulls wins (one miss allowed)', await D('S.st.contests')==1)
        await pg.wait_for_timeout(2500)
        check('after any contest: tap-to-release as before', await D('lock.type')=='none' and not await pg.is_visible('#puz'))
        # --- trophy shelf + practice
        await fresh({'level':6,'score':400,'sound':False,'sceneAt':6,'station':True,'ktro':2,'story':True})
        await D("unlock('t')")
        if await pg.is_visible('#b-menu'): await pg.click('#b-menu')
        await pg.click('#b-craft'); await pg.click('#r-medal'); await pg.wait_for_timeout(150)
        txt=await pg.inner_text('#c-list')
        check("Medals room shows the King's trophy shelf", "KING'S TROPHY SHELF (2)" in txt and 'Golden Me (small)' in txt and 'Best King' in txt)
        st0=await J('S.st')
        await pg.locator('#c-list button', has_text="Practice: Nessie's nibble").click(); await pg.wait_for_timeout(200)
        check('practice opens the contest and pauses the level', await D('lock.game.practice')==True and await D('paused')==True and await pg.is_visible('#puz') and await D('phase')=='play')
        await pg.locator('#pz-btns button', has_text='Leave practice').click(); await pg.wait_for_timeout(150)
        check('leaving practice resumes play; no stats, prizes or trophies change', await D('paused')==False and not await pg.is_visible('#puz') and await J('S.st')==st0 and await D('S.ktro')==2)
        # --- buzz dial: Light
        await D("S.buzzLv=1"); await clr(); await D("buzz(10); buzz(40); buzz([60,40,20]); buzz(10, true)")
        check('Light: tiny buzzes dropped, others halved, contest clues kept', [v['p'] for v in await vib()]==[20,[30,40,10],10], await vib())
        # --- tougher tuning
        z=await J("(() => { const r=[]; for (const L of [3,7,11,30]) { S.level=L; setZone(); r.push(zone/(30*u)); } return r; })()")
        check('smack rings shrink with level: 100%, 88%, 76%, then hold', [round(x,2) for x in z]==[1.0,0.88,0.76,0.76], z)
        sp=await J("[1,5,13,40].map(L => { S.level=L; return +tuneSpeed().toFixed(3); })")
        check('boats speed up 8.5% per level up to level 13', sp==[1.0,1.34,2.02,2.02], sp)
        # --- King reach: sticker, renamed menu, signs
        await fresh({'level':9,'score':400,'sound':False,'sceneAt':9}); await D("unlock('t')"); await pg.wait_for_timeout(150)
        mt=await pg.evaluate("document.getElementById('b-menu').textContent"); stick=await pg.evaluate("document.getElementById('score').classList.contains('kinged')")
        check('decree renames the Menu; royal sticker on the score card', await D('decree')=='menu' and 'Royal Menu' in mt and stick, (await D('decree'), mt))
        ry=await pg.inner_text('#royal')
        check('herald crab announces the decree', 'HERALD CRAB' in ry and 'ROYAL DECREE' in ry, ry)
        await D("noticeT=0; royalT=0"); await pg.wait_for_timeout(300)
        check('seagull repeats the notice badly', 'SEAGULL' in await pg.inner_text('#royal'))
        await fresh({'level':10,'score':400,'sound':False,'sceneAt':10}); await D("unlock('t')"); await pg.wait_for_timeout(150)
        check('decree: every sign ends with Long live the King', (await pg.inner_text('#reason')).endswith('Long live the King.'))
        # --- chapter 14 gift, finale, medal
        await fresh({'level':14,'score':900,'sound':False,'sceneAt':13,'safeAt':14,'parts':{'wood':1,'metal':1,'rubber':1,'cloth':1,'goo':1,'junk':1,'quack':0},'medals':{'lv10':True}})
        check('chapter 14 plays, with the crab and the seagull in it', 'Chapter 14' in await pg.inner_text('#sc-title'))
        await pg.click('#sc-skip'); await pg.wait_for_timeout(200)
        P=await J('S.parts')
        check('friends chip in 3 of every material, once', all(P[k]==4 for k in ('wood','metal','rubber','cloth','goo','junk')) and P['quack']==0, P)
        await pg.reload(); await pg.wait_for_timeout(400)
        check('the gift is not repeated on reload', (await J('S.parts'))['wood']==4 and not await pg.is_visible('#scene'))
        await D("unlock('t'); S.ship=SHIP.length; launchShip()"); await pg.wait_for_timeout(200)
        check('launch banner: everyone piles in', 'Everyone piles into the space ship' in await D('banner.text'))
        await D("rocket=0.999"); await pg.wait_for_timeout(500)
        check('the finale scene plays after the flight', await pg.is_visible('#scene') and 'Finale' in await pg.inner_text('#sc-title') and await D('S.finale')==True)
        n=0
        while await pg.is_visible('#scene') and n<12: await pg.click('#sc-next'); n+=1
        check('finale runs 6 lines, then play resumes', n==6 and await D('paused')==False)
        check('space medal is awarded', (await D("save(); S.medals.space"))==True)
        await D("launchShip(); rocket=0.999"); await pg.wait_for_timeout(500)
        check('flying again does not replay the finale', not await pg.is_visible('#scene'))
        # --- new game
        if await pg.is_visible('#b-menu'): await pg.click('#b-menu')
        await pg.click('#b-outfit'); await pg.click('#o-reset')
        check('Start a new game asks twice', 'Tap again' in await pg.inner_text('#o-reset') and (await saved()).get('level')==14)
        await pg.click('#o-reset'); await pg.wait_for_timeout(700)
        check('second tap erases the save and restarts at level 1', await D('S.level')==1 and await D('S.score')==0 and 'Chapter 1' in await pg.inner_text('#sc-title'))
        # --- saves from 4.2
        v42={'level':9,'score':640,'sound':False,'story':True,'sceneAt':9,'safeAt':8,'buzz':False,'parts':{'wood':12,'metal':3,'rubber':4,'cloth':5,'goo':6,'junk':7,'quack':1},'st':{'smacks':240,'swims':8,'contests':2,'blind':1,'safes':2,'kings':1},'medals':{'safe':True,'feel':True}}
        await fresh(v42); S=await J('S')
        check('build 4.2 save loads unchanged; Buzz OFF carries over to the dial', S['level']==9 and S['parts']['wood']==12 and S['st']['contests']==2 and S['medals'].get('feel') and S['buzzLv']==0 and S['ktro']==0, S)
        # --- sideways: the tallest contest still fits or scrolls
        c3=await b.new_context(viewport={'width':800,'height':360}); await c3.add_init_script(STUB); p3=await c3.new_page(); e3=[]; p3.on('pageerror',lambda e:e3.append(str(e)))
        await p3.goto(URL); await p3.evaluate("localStorage.setItem('smackingKraken.v2', JSON.stringify({level:13,score:300,sound:false,sceneAt:13,st:{safes:3}}))"); await p3.reload(); await p3.wait_for_timeout(500)
        bx=await p3.locator('#puz').bounding_box()
        check('sideways: hide and seek card stays on screen (scrolls inside)', bx and bx['y']>=0 and bx['y']+bx['height']<=360 and not e3, bx)
        await p3.screenshot(path='/home/claude/sk-tests/seek_landscape.png'); await c3.close()
        await contest(13,'seek'); await pg.wait_for_timeout(300); await pg.screenshot(path='/home/claude/sk-tests/seek.png')
        await contest(7,'knock'); await pg.wait_for_function("() => __dbg('lock.game && lock.game.listening === true')", timeout=9000); await pg.screenshot(path='/home/claude/sk-tests/knock.png')
        check('no page errors in the whole run', not errs, errs[:3])
        await b.close()
    print(f'RESULT {sum(1 for r in res if r[1])} of {len(res)} checks passed')
    json.dump(res, open('/home/claude/sk-tests/results_v43.json','w'))
asyncio.run(main())
