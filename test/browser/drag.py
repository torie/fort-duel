from paths import *
from playwright.sync_api import sync_playwright
import json
lib=open(ROOT+'/planck.min.js').read()
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':390,'height':700},has_touch=True,is_mobile=True);pg=c.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.route('**/planck.min.js',lambda r:r.fulfill(body=lib,content_type='text/javascript'))
    pg.goto(PAGE);pg.wait_for_timeout(300);pg.click('#start');pg.click('#next');pg.click('#done');pg.wait_for_timeout(900)
    bx=pg.locator('#cv').bounding_box();s=bx['width']/9.6;s=min(s,(bx['height']-max(26,bx['height']*.07))/10.4);g=bx['height']-max(26,bx['height']*.07)-1.7*s;x0=(bx['width']-9.6*s)/2+1.3*s
    P=lambda c,r:(bx['x']+x0+(c+.5)*s,bx['y']+g-(r+.5)*s)
    cd=c.new_cdp_session(pg)
    def touch(a,z,shot=None,n=8):
        cd.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':a[0],'y':a[1]}]})
        for i in range(1,n+1):
            cd.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':a[0]+(z[0]-a[0])*i/n,'y':a[1]+(z[1]-a[1])*i/n}]});pg.wait_for_timeout(16)
        if shot:pg.wait_for_timeout(60);pg.screenshot(path=shot)
        cd.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});pg.wait_for_timeout(60)
    def kit(t):
        q=pg.locator(f'[data-m={t}]').bounding_box();return(q['x']+q['width']/2,q['y']+q['height']/2)
    st=lambda n:print(n,pg.evaluate('JSON.stringify(TEST.S.cells)'))
    k=P(3,0);touch(kit('king'),(k[0],k[1]+.9*s));st('king from tray')
    k=P(1,0);touch(kit('ell'),(k[0],k[1]+.6*s));st('L from tray')
    pg.click('#turn');st('rotated')
    touch(P(0,1),P(4,1),'dr.png');st('moved L')
    touch(P(3,0),P(2,0));st('moved king')
    pg.touchscreen.tap(*P(4,1));pg.wait_for_timeout(60);pg.click('#turn');st('tap then rotate')
    q=pg.evaluate("TEST.S.cells.find(c=>c.t==='king')");touch(P(q['c'],q['r']),kit('wood'));st('king dragged off')
    pg.click('[data-m=wood]');touch(P(0,0),P(2,0),n=12);st('paint wood')
    touch(P(0,0),P(4,0));st('wood onto L (blocked or nudged)')
    print('dupes',pg.evaluate("(()=>{const q=TEST.S.cells.flatMap(c=>TEST.shape(c.t,c.k).cells.map(([a,b])=>(c.c+a)+','+(c.r+b)));return q.length-new Set(q).size})()"),errs)
    # timer ends in the middle of a drag
    a=P(0,0) ;cd.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':P(1,0)[0],'y':P(1,0)[1]}]});cd.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':P(1,3)[0],'y':P(1,3)[1]}]});n=pg.evaluate('TEST.S.cells.length');pg.evaluate('TEST.finishBuild()');pg.wait_for_timeout(200);print('held at time out',n,'->',pg.evaluate('TEST.S.cells.length'),pg.evaluate('TEST.S.phase'),errs)
