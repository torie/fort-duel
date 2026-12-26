from paths import *
from playwright.sync_api import sync_playwright
from PIL import Image
import json,sys
lib=open(ROOT+'/planck.min.js').read();G=json.load(open('gen.json'))
F=lambda n:open(ROOT+'/node_modules/@fontsource/'+n,'rb').read()
css="@font-face{font-family:'Lilita One';src:url(https://f.test/l)}"+''.join("@font-face{font-family:Figtree;font-weight:%d;src:url(https://f.test/%d)}"%(w,w) for w in(400,600,800))
def fonts(pg):
    H={'Access-Control-Allow-Origin':'*'}
    pg.route('**/fonts.googleapis.com/**',lambda r:r.fulfill(body=css,content_type='text/css',headers=H))
    pg.route('https://f.test/*',lambda r:r.fulfill(body=F('lilita-one/files/lilita-one-latin-400-normal.woff2') if r.request.url.endswith('/l') else F('figtree/files/figtree-latin-%s-normal.woff2'%r.request.url.split('/')[-1]),headers=H))
    pg.route('**/planck.min.js',lambda r:r.fulfill(body=lib,content_type='text/javascript'))
if __name__=='__main__':
  with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':760},device_scale_factor=2,has_touch=True);pg=c.new_page();errs=[];ims=[]
    def snap():pg.screenshot(path='a.png');ims.append(Image.open('a.png').convert('RGB'))
    pg.on('pageerror',lambda e:errs.append(str(e)));fonts(pg)
    pg.goto(PAGE);pg.wait_for_timeout(900);snap();pg.click('#start')
    def seed(n):pg.evaluate("n=>{const S=TEST.S;S.maps=[n,n];localStorage.setItem('fort-relay-v1',JSON.stringify(S))}",n);pg.reload();pg.wait_for_timeout(500)
    seed(2+8*31);snap();pg.click('#next');pg.wait_for_timeout(400);snap();pg.click('#done');pg.wait_for_timeout(900)
    pg.evaluate("c=>{TEST.S.cells=c;TEST.panel()}",G[1]['cells']);pg.wait_for_timeout(150);snap();pg.click('#done')
    pg.wait_for_selector('#next',timeout=15000);pg.wait_for_timeout(300);snap();pg.click('#next');pg.wait_for_timeout(900)
    aim='''()=>{const m=TEST.map,dx=2.5-m.tx,dy=1.5-m.y0-2.6,a=.75,[v0,v1]=TEST.V();TEST.aim={a,p:(Math.sqrt(10*dx*dx/(2*Math.cos(a)**2*(dx*Math.tan(a)-dy)))-v0)/v1}}'''
    pg.evaluate(aim);pg.click('#fire');pg.wait_for_timeout(2300);snap();pg.wait_for_function('!TEST.busy',timeout=15000);pg.wait_for_timeout(900);snap()
    pg.click('[data-t=bomb]');pg.evaluate(aim);pg.click('#fire');pg.wait_for_timeout(1000)
    for i in range(60):
        pg.wait_for_timeout(30)
        if pg.evaluate("!TEST.shot"):break
    pg.wait_for_timeout(120);snap();pg.wait_for_function('!TEST.busy',timeout=15000)
    if pg.evaluate("TEST.S.phase")=='raid':
        pg.evaluate("()=>{const k=TEST.bodies.find(b=>b.getUserData().t==='king');k.getUserData().hp=1}");pg.click('[data-t=treb]')
        for i in range(3):
            if pg.evaluate("TEST.S.phase")!='raid':break
            pg.evaluate(aim);pg.click('#fire');pg.wait_for_function('!TEST.busy',timeout=15000);pg.wait_for_timeout(200)
    pg.wait_for_timeout(400);snap()
    pg.evaluate("()=>{const S=TEST.S;S.phase='duelEnd';S.rounds=2;S.scores=[19,13];S.turns=[{b:0,held:true,pts:7,map:'Island',shots:5},{b:1,held:false,pts:6,map:'Island',shots:4},{b:0,held:true,pts:6,map:'Hill',shots:5},{b:1,held:true,pts:7,map:'Hill',shots:5}];localStorage.setItem('fort-relay-v1',JSON.stringify(S))}");pg.reload();pg.wait_for_timeout(700);snap();pg.click('#log');pg.wait_for_timeout(400);snap()
    n=5;w=Image.new('RGB',(780*n,1520*((len(ims)+n-1)//n)))
    for i,x in enumerate(ims):w.paste(x,(780*(i%n),1520*(i//n)))
    for q in range(w.height//1520):w.crop((0,1520*q,w.width,1520*q+1520)).resize((1950,760)).save(f'k{q+1}.png')
    print(errs)
