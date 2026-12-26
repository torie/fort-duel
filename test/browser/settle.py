from paths import *
from screens import *
F=[x['cells'] for x in G]
JS="""F=>{TEST.manual=true;const S=TEST.S;S.scores=[0,0];const T=[],M=[];let moved=0;for(let i=0;i<120;i++){const c=F[i%F.length];S.maps=[i*53*8+i%8];S.round=0;S.site=null;S.cells=c;S.phase='raid';TEST.setMap();
 TEST.load(c.map(c=>{const f=TEST.shape(c.t,c.k);return{t:c.t,k:c.k||0,x:c.c+f.w/2,y:c.r+f.h/2}}));let g=0;S.phase='settle';while(S.phase==='settle'&&g++<1300)TEST.tick(1/60);TEST.load(S.fort);S.phase='raid';S.usedTools=[];S.shots=[];S.cracked=false;TEST.tool='treb';
 const m=TEST.map,tx=1+3*(i%5)/4,dx=tx-m.tx,dy=1+(i%3)-m.y0-2.6,[v0,v1]=TEST.V();let a=.6+.1*(i%6),p=(Math.sqrt(10*dx*dx/(2*Math.cos(a)**2*(dx*Math.tan(a)-dy)))-v0)/v1;if(!(p>=0&&p<=1))continue;
 TEST.aim={a,p};TEST.fire();let n=0;while(TEST.busy&&n++<1500)TEST.tick(1/60);if(S.cracked)continue;T.push(n/60);
 const w=TEST.bodies.map(b=>[b,b.getPosition().x,b.getPosition().y]);for(let q=0;q<180;q++)TEST.world.step(1/60,10,6);
 const d=Math.max(...w.map(([b,x,y])=>Math.hypot(b.getPosition().x-x,b.getPosition().y-y)));M.push(d);if(d>.1)moved++}
 T.sort((a,b)=>a-b);M.sort((a,b)=>a-b);return{shots:T.length,'still moving after the pause':moved,'worst':M[M.length-1].toFixed(2),'seconds median':T[T.length>>1].toFixed(1),'p90':T[Math.floor(T.length*.9)].toFixed(1),'max':T[T.length-1].toFixed(1)}}"""
with sync_playwright() as p:
    b=p.chromium.launch()
    for f in('v15t','index'):
        pg=b.new_page(viewport={'width':390,'height':760});pg.on('pageerror',lambda e:print('ERR',e));fonts(pg);pg.goto(PAGE);pg.wait_for_timeout(500);print(f,pg.evaluate(JS,F))
