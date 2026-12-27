from paths import *
import subprocess,time,json,urllib.request,sys
from screens import *
srv=subprocess.Popen(['node','test/fake-server.mjs'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);print(srv.stdout.readline().strip())
ADAPT="""window.NETTEST={async call(name,args){if(window.OFF)throw new Error('offline');const r=await(await fetch('http://127.0.0.1:8801/',{method:'POST',body:JSON.stringify({name,args})})).json();if(r.error)throw Object.assign(new Error(r.error),{data:r.error});return r.ok},ask(n,a){return this.call(n,a)},
 watch(n,a,cb){let last,on=true;const go=async()=>{if(!on)return;try{const v=await this.call(n,a),s=JSON.stringify(v);if(s!==last&&on){last=s;cb(v)}}catch(e){}setTimeout(go,120)};go();return()=>{on=false}}};"""
try:
  with sync_playwright() as p:
    b=p.chromium.launch();errs=[];shots=[]
    def phone(n):
        c=b.new_context(viewport={'width':390,'height':760},has_touch=True);pg=c.new_page();pg.on('pageerror',lambda e:errs.append(n+': '+str(e)+' '+(e.stack or '').split(chr(10))[1].strip()[-70:] if len((e.stack or '').split(chr(10)))>1 else str(e)));pg.on('console',lambda m:errs.append(n+' log: '+m.text) if m.type=='error' and 'ERR_' not in m.text else None)
        fonts(pg);pg.on('console',lambda m:print('   ',n,m.text) if m.text.startswith('LV') else None);pg.add_init_script(ADAPT);pg.goto(PAGE);pg.wait_for_timeout(300);return pg
    def snap(pg,t):pg.screenshot(path='a.png');shots.append((t,Image.open('a.png').convert('RGB')))
    def away(pg):
        pg.click('#end')
        if pg.locator('#ask').is_visible():pg.click('#go')
    def h(pg):return pg.locator('#over').inner_text().replace('\n',' | ')[:110] if pg.locator('#over').is_visible() else '('+pg.evaluate('TEST.S.phase')+')'
    def until(pg,js,t=40):pg.wait_for_function(js,timeout=t*1000)
    def vis(txt):return "!document.getElementById('over').hidden&&document.getElementById('over').innerText.includes(%s)"%json.dumps(txt)
    def build(pg,k,reload=False):
        until(pg,vis('Place castle'));pg.click('#next');pg.wait_for_timeout(80);pg.click('#rt');pg.click('#done');until(pg,"TEST.S.phase==='build'")
        pg.evaluate("c=>{TEST.S.cells=c;TEST.panel()}",G[k]['cells'])
        if reload:
            pg.wait_for_timeout(2500);pg.reload();until(pg,vis('Continue building'));print('  card:',h(pg));pg.wait_for_timeout(1500);pg.click('#next');until(pg,"TEST.S.phase==='build'");print('  after reload: pieces',pg.evaluate('TEST.S.cells.length'),'clock',pg.locator('#count').inner_text())
        pg.click('#done')
    AIM="""()=>{const m=TEST.map,k=TEST.bodies.find(b=>b.getUserData().t==='king').getPosition(),dx=k.x-.8-m.tx,dy=k.y+1-m.y0-2.6,[v0,v1]=TEST.V();for(const a of [.75,.95,1.15,.5]){const p=(Math.sqrt(10*dx*dx/(2*Math.cos(a)**2*(dx*Math.tan(a)-dy)))-v0)/v1;if(p>=0&&p<=1){TEST.aim={a,p};break}}}"""
    def attack(pg,reload=False,peek=None):
        until(pg,"TEST.S.phase==='raid'||(!document.getElementById('over').hidden&&document.getElementById('over').innerText.includes('Attack'))");pg.evaluate('TEST.S.phase')=='raid' or pg.click('#next')
        for n in range(5):
            until(pg,"TEST.S.phase!=='raid'||!TEST.busy")
            if pg.evaluate('TEST.S.phase')!='raid':break
            pg.evaluate(AIM);pg.wait_for_timeout(60);pg.click('#fire')
            if reload and n==1:
                pg.wait_for_timeout(900);pg.reload();until(pg,vis('Continue'));print('  reload in the air:',h(pg));pg.click('#next');pg.wait_for_timeout(300);print('  fires again:',pg.evaluate('TEST.busy'),'shot',pg.evaluate('TEST.S.shots.length'))
            if peek and n==0:peek()
            until(pg,"TEST.S.phase!=='raid'||!TEST.busy")
            pg.wait_for_timeout(120)
    A=phone('A');B=phone('B')
    A.click('#online');A.fill('#nick','Ada');A.click('#less');A.click('#less') if A.locator('#less').is_enabled() else None;A.click('#next')
    until(A,vis('Place castle'));B.goto(A.url);B.reload();until(B,vis('challenges you'));B.fill('#nick','Bo');B.click('#next');until(B,vis('Match started'));print('joined:',h(B));snap(B,'started');B.click('#next')
    until(B,vis('is building'));until(B,"!document.getElementById('dot').hidden");snap(B,'here')
    A.click('#next');until(B,"TEST.play&&TEST.play.mode==='place'",10);A.click('#rt');A.click('#rt');until(B,"TEST.S.site!=null",5);A.wait_for_timeout(600);print('place: same spot',A.evaluate('TEST.S.site'),B.evaluate('TEST.S.site'));snap(B,'place')
    A.click('#done');until(B,"TEST.play&&TEST.play.mode==='build'",8)
    f=G[1]['cells']
    for n in range(1,len(f)+1):A.evaluate("c=>{TEST.S.cells=c;TEST.panel()}",f[:n]);A.wait_for_timeout(120)
    A.wait_for_timeout(500);print('build: pieces',A.evaluate('TEST.S.cells.length'),B.evaluate('TEST.S.cells.length'),'clock',A.locator('#count').inner_text());snap(B,'build')
    A.click('#done');until(B,vis('Attack'),25);A.wait_for_timeout(200);B.click('#next');until(A,"TEST.play&&TEST.play.live&&TEST.play.mode==='raid'",12)
    lag=[];cards=0
    for n in range(5):
        until(B,"TEST.S.phase!=='raid'||!TEST.busy")
        if B.evaluate('TEST.S.phase')!='raid':break
        B.evaluate(AIM)
        if n==2:B.click('[data-t=bomb]')
        B.wait_for_timeout(900)
        if n==0:print('aim:',B.evaluate('[TEST.aimNow.a,TEST.aimNow.p]'),A.evaluate('[TEST.aimNow.a,TEST.aimNow.p]'));snap(A,'aim')
        import time as T;B.click('#fire');t0=T.time()
        try:until(A,"TEST.busy",8);lag.append(round(T.time()-t0,2))
        except Exception:lag.append('missed: '+h(A)+str(A.evaluate('TEST.play&&JSON.stringify({l:TEST.play.live,m:TEST.play.missed,mode:TEST.play.mode})')))
        if n==0:A.wait_for_timeout(2300);snap(A,'flight')
        until(B,"TEST.S.phase!=='raid'||!TEST.busy");t1=T.time()
        try:until(A,"!TEST.busy||!TEST.play",15);print('  shot',n,'A finishes',round(T.time()-t1,2),'s after B; card shown:',A.locator('#over').is_visible() and 'Watch' in h(A),'same pieces',A.evaluate('TEST.bodies.length'),B.evaluate('TEST.bodies.length'))
        except Exception:print('  A stuck',h(A))
    print('start lag',lag)
    until(A,vis('Round 1 of 1'),20);print('A result:',h(A));until(B,vis('Round 1 of 1'));A.click('#next')
    # now A looks away, B builds and A comes back: replay still works
    away(A);B.click('#next');build(B,2);until(B,vis('is attacking'));away(B)
    A.click('#mine button');attack(A);until(A,vis('Round 1 of 1'));A.click('#next');until(A,vis('Game over'))
    B.click('#mine button');until(B,vis('Watch'));B.click('#next');B.wait_for_timeout(500);snap(B,'replay');B.click('#skip');until(B,vis('Round 1 of 1'));B.click('#next');until(B,vis('Game over'));print('end A/B:',h(A)[:40],'/',h(B)[:40])
    st=json.load(urllib.request.urlopen('http://127.0.0.1:8801/stats'));seen=[x.split('|')[-1] for x in st['results']];print('seen live, seconds:',seen);assert int(seen[0])>0 and seen[1]=='0';print('KB',st['bytes']//1024,{k:v for k,v in st['count'].items() if k not in('get','live','peer')});print('errors',errs)
    w=Image.new('RGB',(390*6,760))
    for i,(t,x) in enumerate(shots[:6]):w.paste(x,(390*i,0))
    w.resize((1950,633)).save('n.png');print([t for t,_ in shots])
finally:srv.kill()
