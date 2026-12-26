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
        c=b.new_context(viewport={'width':390,'height':760},has_touch=True);pg=c.new_page();pg.on('pageerror',lambda e:errs.append(n+': '+str(e)));pg.on('console',lambda m:errs.append(n+' log: '+m.text) if m.type=='error' and 'ERR_' not in m.text else None)
        fonts(pg);pg.add_init_script(ADAPT);pg.goto(PAGE);pg.wait_for_timeout(300);return pg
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
    A.click('#online');A.fill('#nick','Ada');A.click('#less');snap(A,'new');A.click('#next')
    build(A,1,True);until(A,vis('Castle ready'));snap(A,'invite')
    code=A.evaluate("TEST.net.code");tok=A.evaluate("TEST.net.token");assert tok not in A.url
    B.goto(A.url);B.reload();until(B,vis('challenges you'));snap(B,'join');B.fill('#nick','Bo');B.click('#next');until(B,vis('Match started'));print('joined:',h(B));snap(B,'started');B.click('#next')
    until(A,vis('is attacking'));snap(A,'wait')
    E=phone('Eve');E.goto(A.url);E.reload();until(E,vis('full'));print('third phone:',h(E));E.context.close()
    seenlive=[]
    def peek():
        until(A,vis('Watch'),30);snap(A,'watchcard');A.click('#next');A.wait_for_timeout(2600);snap(A,'watch');seenlive.append(A.evaluate('TEST.S.phase'))
    # A stays and watches while B reloads the page with a shot in the air
    attack(B,True);until(A,vis('Round 1 of 2'));print('A watched live:',h(A));A.click('#next');until(A,vis('is building'))
    until(B,vis('Round 1 of 2'));print('B result:',h(B));B.click('#next')
    away(A);A.wait_for_timeout(500);snap(A,'menu');print('A menu:',h(A)[-90:])
    build(B,2);until(B,vis('is attacking'))
    until(A,"true");A.wait_for_timeout(300);A.evaluate("location.reload()");A.wait_for_timeout(900);snap(A,'yourturn');print('A menu again:',h(A)[-90:]);A.click('#mine button');attack(A,peek=None)
    until(A,vis('Round 1 of 2'));print('A result 2:',h(A));A.click('#next')
    until(B,vis('Round 1 of 2'));B.click('#next');build(A,3);until(A,vis('is attacking'));away(A);attack(B);until(B,vis('Round 2 of 2'));A.evaluate('location.reload()');A.wait_for_timeout(900);A.click('#mine button')
    until(A,vis('Watch'));snap(A,'watchcard');A.click('#next');A.wait_for_timeout(2300);snap(A,'watch')
    CHK='''async()=>{const p=TEST.play,x=p.shots[p.i],s=JSON.parse(x.state),b=TEST.bodies.map(b=>({t:b.u.t,x:b.at.x,y:b.at.y}));return[p.i,s.length-b.length,+Math.max(0,...s.map((q,i)=>b[i]?Math.hypot(b[i].x-q.x,b[i].y-q.y):99)).toFixed(3),x.rec.length]}'''
    got=[]
    for i in range(6):
        try:until(A,"TEST.play&&TEST.play.i>=%d&&TEST.play.end>.3||(!document.getElementById('over').hidden&&document.getElementById('over').innerText.includes('Round 2 of 2')&&!TEST.play)"%i,45)
        except Exception as e:print('stuck',h(A));raise
        if A.evaluate('!TEST.play'):break
        got.append(A.evaluate(CHK))
    print('replays [shot, pieces off, worst distance, bytes]:',got)
    until(A,vis('Round 2 of 2'));print('A after recordings:',h(A));A.click('#next');away(A);B.click('#next');build(B,4)
    A.wait_for_timeout(400);A.click('#mine button');attack(A);until(A,vis('Round 2 of 2'));A.click('#next');until(A,vis('Game over'));snap(A,'end');print('A end:',h(A))
    until(B,vis('Round 2 of 2'));B.click('#next');until(B,vis('Game over'));print('B end:',h(B))
    st=json.load(urllib.request.urlopen('http://127.0.0.1:8801/stats'));print('calls',st['calls'],'KB',st['bytes']//1024);print('\n'.join(st['results']))
    # pass and play still works after an online match
    away(A);A.wait_for_timeout(300);A.click('#start');until(A,vis('Place castle'));print('local:',h(A),A.evaluate('TEST.S.names'),A.url[-12:])
    print('errors',errs)
    w=Image.new('RGB',(390*6,760*2))
    for i,(t,x) in enumerate(shots[:12]):w.paste(x,(390*(i%6),760*(i//6)))
    w.resize((1950,1267)).save('n.png');print([t for t,_ in shots])
finally:srv.kill()
