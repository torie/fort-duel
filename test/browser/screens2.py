from paths import *
from screens import *
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},device_scale_factor=2,has_touch=True);pg=c.new_page();errs=[];ims=[]
    def snap():pg.screenshot(path='a.png');ims.append(Image.open('a.png').convert('RGB'))
    pg.on('pageerror',lambda e:errs.append(str(e)));fonts(pg)
    pg.goto(PAGE);pg.wait_for_timeout(900);snap();pg.click('#start')
    for n,k in((5+8*30,0),(7+8*32,2)):
        pg.evaluate("([n,c])=>{const S=TEST.S;S.maps=[n];S.round=0;S.site=null;S.phase='build';TEST.setMap();S.cells=c;S.fort=null;S.phase='raid';S.usedTools=[];S.shots=[];S.fort=c.map(c=>{const f=TEST.shape(c.t,c.k);return{t:c.t,k:c.k||0,x:c.c+f.w/2,y:c.r+f.h/2}});localStorage.setItem('fort-relay-v1',JSON.stringify(S))}",[n,G[k]['cells']]);pg.reload();pg.wait_for_timeout(300);pg.click('#next');pg.click('[data-t=fire]');pg.wait_for_timeout(900);snap()
    print(pg.evaluate("()=>{const t=performance.now();for(let i=0;i<60;i++)TEST.draw(1/60);return ((performance.now()-t)/60).toFixed(2)+' ms a frame'}"))
    pg.evaluate("()=>{const S=TEST.S;S.phase='duelOver';S.last={held:true,pts:5};S.scores=[5,3];localStorage.setItem('fort-relay-v1',JSON.stringify(S))}");pg.reload();pg.wait_for_timeout(500);snap()
    pg.set_viewport_size({'width':375,'height':600});pg.evaluate("()=>{const S=TEST.S;S.phase='passBuild';localStorage.setItem('fort-relay-v1',JSON.stringify(S))}");pg.reload();pg.wait_for_timeout(300);pg.click('#next');pg.click('#done');pg.wait_for_timeout(800);pg.screenshot(path='a.png');ims.append(Image.open('a.png').convert('RGB'))
    w=Image.new('RGB',(780*5,1520))
    for i,x in enumerate(ims):w.paste(x,(780*i,0))
    w.resize((1950,760)).save('k4.png');print(errs)
