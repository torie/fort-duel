from paths import *
from playwright.sync_api import sync_playwright
from PIL import Image
import json
lib=open(ROOT+'/planck.min.js').read();G=json.load(open('gen.json'))
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':700},has_touch=True);errs=[];ims=[]
    def snap():pg.screenshot(path='a.png');ims.append(Image.open('a.png').convert('RGB'))
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/planck.min.js',lambda r:r.fulfill(body=lib,content_type='text/javascript'))
    pg.goto(PAGE);pg.wait_for_timeout(300);snap();pg.click('#start')
    pg.evaluate("()=>{TEST.S.maps=[1+8*31];localStorage.setItem('fort-relay-v1',JSON.stringify(TEST.S))}");pg.reload();pg.wait_for_timeout(200);pg.click('#next');pg.wait_for_timeout(100);pg.click('#done');pg.wait_for_timeout(900)
    # grid cell to screen, from the drawn build view
    bx=pg.locator('#cv').bounding_box();s=bx['width']/9.6;g=bx['height']-max(26,bx['height']*.07)-1.7*s
    tap=lambda c,r:(pg.mouse.click(bx['x']+(c+.5+1.3)*s,bx['y']+g-(r+.5)*s),pg.wait_for_timeout(40))
    tap(3,0)
    for m,turns,c,r in(('corner',0,1,0),('ell',1,4,1),('tee',0,3,1+2),('beam',1,0,1),('steel',0,2,1)):
        pg.click(f'[data-m={m}]')
        for _ in range(turns):pg.click('#turn')
        tap(c,r)
    pg.click('#wipe');tap(3,0);pg.click('[data-m=ell]');tap(1,0);snap()
    st=lambda:pg.evaluate("JSON.stringify(TEST.S.cells.filter(c=>c.t!=='king'))")
    seen=[st()]
    for i in range(4):
        pg.click('#turn');pg.wait_for_timeout(60);seen.append(st())
        if i in(0,1):snap()
    print(seen,'overlap',pg.evaluate("(()=>{const q=TEST.S.cells.flatMap(c=>TEST.shape(c.t,c.k).cells.map(([a,b])=>(c.c+a)+','+(c.r+b)));return q.length!==new Set(q).size})()"))
    pg.click('[data-m=tee]');pg.click('#turn');tap(5,0);pg.click('#turn');pg.click('[data-m=wood]');print('wood: rotate off',pg.locator('#turn').is_disabled());pg.evaluate("()=>localStorage.clear()")
    f=G[1]['cells'];pg.evaluate("c=>{TEST.S.cells=c;TEST.panel()}",f);pg.wait_for_timeout(100);snap();pg.click('#done')
    pg.wait_for_selector('#next',timeout=15000);snap();pg.click('#next');pg.wait_for_timeout(600)
    pg.evaluate('''()=>{const m=TEST.map,dx=2.5-m.tx,dy=1.5-m.y0-2.6,a=.75,[v0,v1]=TEST.V();TEST.aim={a,p:(Math.sqrt(10*dx*dx/(2*Math.cos(a)**2*(dx*Math.tan(a)-dy)))-v0)/v1}}''');pg.wait_for_timeout(150);snap()
    pg.click('#fire');pg.wait_for_timeout(2600);snap();pg.wait_for_function('!TEST.busy',timeout=15000);print(pg.evaluate('JSON.stringify(TEST.S.shots)'))
    pg.evaluate("()=>{const k=TEST.bodies.find(b=>b.getUserData().t==='king');k.getUserData().hp=1;TEST.tune({KING_CAP:999})}")
    pg.evaluate('''()=>{TEST.manual=true;TEST.aim={a:.75,p:.6}}''')
    pg.evaluate("()=>{TEST.fire();let n=0;while(!TEST.S.cracked&&TEST.busy&&n++<900){TEST.tick(1/60);if(n===60){const k=TEST.bodies.find(b=>b.getUserData().t==='king');if(k){TEST.tune({kingFloor:-999});k.getUserData().hp=0}}}for(let i=0;i<9;i++)TEST.tick(1/60);TEST.draw(1)}");print('popped',pg.evaluate('TEST.S.cracked'));pg.evaluate("()=>{TEST.draw(1)}");snap();pg.evaluate("()=>{TEST.manual=false}")
    pg.wait_for_function("TEST.S.phase==='duelOver'",timeout=9000)
    pg.wait_for_timeout(300);snap()
    w=Image.new('RGB',(390*len(ims),700))
    for i,x in enumerate(ims):w.paste(x,(390*i,0))
    w.crop((390,0,390*4,700)).save('h1.png');w.crop((390*4,0,w.width,700)).save('h2.png');print(errs)
