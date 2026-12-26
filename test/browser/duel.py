from paths import *
from playwright.sync_api import sync_playwright
lib=open(ROOT+'/planck.min.js').read()
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':700},has_touch=True);errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("window.DB={};navigator.share=async o=>{window.SENT=o.text};window.claude={use:async n=>n==='db'?{doc:p=>({set:async d=>{DB[p]=d}})}:null}")
    pg.route('**/planck.min.js',lambda r:r.fulfill(body=lib,content_type='text/javascript'))
    pg.goto(PAGE);pg.wait_for_timeout(600);pg.screenshot(path='d1.png')
    pg.fill('#nm0','Ada');pg.fill('#nm1','Bo');pg.click('#less');assert pg.input_value('#nm0')=='Ada'
    pg.click('#start');tr=[]
    F=["[{t:'king',c:5,r:0},{t:'wood',c:4,r:0},{t:'wood',c:6,r:0},{t:'beam',c:4,r:1}]","[{t:'king',c:5,r:0},{t:'stone',c:4,r:0},{t:'stone',c:3,r:0},{t:'stone',c:6,r:0},{t:'beam',c:4,r:1},{t:'beam',c:4,r:2}]"]
    t=0
    for i in range(40):
        pg.wait_for_function("!document.getElementById('over').hidden",timeout=15000);ph=pg.evaluate('TEST.S.phase');tr.append((ph,pg.locator('#over h1').inner_text()))
        if t==1 and ph=='passRaid':pg.screenshot(path='d2.png')
        if ph=='duelOver':
            pg.screenshot(path='d3.png')
            if pg.evaluate('TEST.S.round')==1:pg.reload();pg.wait_for_timeout(300);assert pg.evaluate('TEST.S.phase')=='duelOver'
            if pg.locator('#next').inner_text()=='Final result':
                pg.click('#next');pg.wait_for_timeout(80);pg.screenshot(path='f1.png',full_page=True);pg.reload();pg.wait_for_timeout(300);assert pg.evaluate('TEST.S.phase')=='duelEnd';print(pg.locator('#over').inner_text());pg.click('#log');pg.click('#back');assert pg.locator('.win').count()==1;pg.evaluate("document.getElementById('over').scrollTop=9999");pg.screenshot(path='f2.png');break
        pg.click('#next');ph=pg.evaluate('TEST.S.phase')
        if ph=='place':pg.wait_for_timeout(60);pg.click('#rt');pg.click('#done');ph=pg.evaluate('TEST.S.phase')
        if ph=='build':
            if t==0: print('clock',pg.locator('#count').inner_text())
            pg.evaluate("()=>{TEST.S.cells="+F[t%2]+";TEST.panel()}");t+=1;pg.wait_for_timeout(100);pg.click('#done')
        elif ph=='raid':
            while pg.evaluate("TEST.S.phase")=='raid':
                en=[q for q in('treb','bomb','fire') if pg.locator(f'[data-t={q}]').is_enabled()];pg.click(f'[data-t={en[0]}]');pg.click('#fire');pg.wait_for_function('!TEST.busy',timeout=15000);pg.wait_for_timeout(120)
    print(pg.evaluate('TEST.tools'))
    pg.screenshot(path='d4.png');pg.click('#send');pg.wait_for_timeout(50);print(pg.evaluate('SENT'));pg.click('#log');pg.wait_for_timeout(100);pg.screenshot(path='d5.png');print(pg.evaluate("JSON.stringify([TEST.S.scores,TEST.S.last,Object.keys(DB).length,Object.values(DB)[0]])"));
    pg.click('#back');pg.click('#end');pg.click('#start');pg.wait_for_timeout(80);pg.screenshot(path='e1.png');pg.click('#next');pg.wait_for_timeout(100);pg.click('#lt');pg.reload();pg.wait_for_timeout(200);assert pg.evaluate('TEST.S.phase')=='place';pg.click('#done');pg.wait_for_timeout(900);pg.screenshot(path='e2.png');pg.click('#quit');pg.wait_for_timeout(80);pg.click('#quit');assert pg.evaluate('TEST.S.phase')=='setup';pg.click('#start');pg.click('#next');pg.click('#done');pg.evaluate('()=>{TEST.S.cells='+F[1]+';TEST.panel()}');pg.click('#done');pg.wait_for_selector('#next',timeout=9000);pg.click('#next');pg.wait_for_timeout(500);pg.click('#fire');pg.wait_for_timeout(500);pg.wait_for_function('!TEST.busy',timeout=15000);pg.click('[data-t=bomb]');pg.click('#fire');pg.wait_for_timeout(100);pg.wait_for_function('!TEST.busy',timeout=15000);pg.wait_for_timeout(100);print('bomb after use',pg.locator('[data-t=bomb]').inner_text(),pg.locator('[data-t=bomb]').is_disabled()) if pg.evaluate('TEST.S.phase')=='raid' else None;pg.screenshot(path='e3.png');pg.click('#quit');pg.click('#quit');pg.wait_for_timeout(300);assert pg.evaluate('TEST.S.phase')=='setup' and not pg.evaluate('TEST.busy');pg.wait_for_timeout(100);pg.screenshot(path='d6.png');print(errs,pg.evaluate('document.documentElement.scrollWidth'))
