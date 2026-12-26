from paths import *
import json,sys
from multiprocessing import Pool
lib=open(ROOT+'/planck.min.js').read()
JS=r'''([forts,kinds,reps,o,K,seed0])=>{TEST.manual=true;const S=TEST.S;S.mode='duel';S.cells=[];S.scores=[0,0,0,0];const SK=o._s;{const {_s,...q}=o;TEST.tune(q)};
let q=seed0;const R=()=>{q=(q*1664525+1013904223)>>>0;return q/4294967296},G=()=>Math.sqrt(-2*Math.log(R()+1e-9))*Math.cos(6.283*R());
const PC=TEST.PIECE,vb=()=>TEST.bodies.find(b=>b.getUserData().t==='king');
const out=[];
function sim(state,sh){TEST.load(state);S.phase='raid';S.raid=0;S.usedTools=[];S.shots=[];S.cracked=false;TEST.tool=sh.t;if(false)TEST.ramY=sh.y;else TEST.aim={a:sh.a,p:sh.p};
 const L=S.log.length,ph=S.phase;let n=0;TEST.fire();while(TEST.busy&&n++<1500)TEST.tick(1/60);S.log.length=L;const v=vb();return{s:TEST.snapshot(),hp:S.cracked||!v?0:v.getUserData().hp,tot:TEST.bodies.reduce((a,b)=>a+b.getUserData().hp,0)}}
for(const k of kinds)forts.forEach((cells,fi)=>{for(let z=0;z<reps;z++){
 S.maps=[k+8*Math.floor(R()*9999)];S.cells=cells;S.round=0;S.site=null;TEST.setMap();TEST.site=TEST.land.sites[Math.floor(R()*TEST.land.sites.length)];const m=TEST.map,[V0,V1]=TEST.V(),y0=m.y0+2.6;
 let st=cells.map(c=>{const f=TEST.shape(c.t,c.k);return{t:c.t,k:c.k||0,x:c.c+f.w/2,y:c.r+f.h/2}}),used=[],won=0,by='',skill=SK;
 S.phase='settle';TEST.load(st);{let n=0;S.fort=null;while(S.phase==='settle'&&n++<1500)TEST.tick(1/60);st=S.fort||st;}
 for(let i=0;i<5&&!won;i++){
  TEST.load(st);const v=vb();if(!v)break;const vp=v.getPosition(),c=[];
  for(let j=0;j<K;j++){let t=R();t=(!used.includes('fire')&&t<.3)?'fire':(!used.includes('bomb')&&t<.6)?'bomb':'treb';
   
   const tx=vp.x+(R()-.6)*2.5,ty=Math.max(.4,vp.y+R()*2.2-.4);let best=null;
   for(let h=0;h<12&&!best;h++){const a=.02+R()*R()*1.35,dx=tx-m.tx,dy=ty-y0,ca=Math.cos(a),den=2*ca*ca*(dx*Math.tan(a)-dy);if(den<=0)continue;const sp=Math.sqrt(10*dx*dx/den),p=(sp-V0)/V1;if(p<0||p>1)continue;if(!TEST.reach(m,a,sp))continue;best={t,a,p}}
   if(best)c.push(best)}
  if(!c.length){used.push('treb');continue}
  let b=null;for(const x of c){const r=sim(st,x);r.x=x;if(!b||r.hp<b.hp-1||Math.abs(r.hp-b.hp)<=1&&r.tot<b.tot)b=r}
  const x={...b.x};{x.a=Math.max(-.2,Math.min(1.45,x.a+G()*skill));x.p=Math.max(0,Math.min(1,x.p+G()*skill));skill=Math.min(SK,.02)}
  const r=sim(st,x);used.push(x.t);if(r.hp<=0){won=i+1;by=x.t}st=r.s}
 out.push([k,fi,won,by,used.join(','),-m.tx])}});return out}'''
def work(a):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b=p.chromium.launch();pg=b.new_page(viewport={'width':390,'height':700})
        pg.on('pageerror',lambda e:print('ERR',e))
        pg.route('**/planck.min.js',lambda r:r.fulfill(body=lib,content_type='text/javascript'))
        pg.goto(PAGE);pg.wait_for_timeout(300);pg.set_default_timeout(0)
        return pg.evaluate(JS,a)
if __name__=='__main__':
    F=[[{**c,'t':'king' if c['t']=='vault' else c['t']} for c in x['cells']] for f in sys.argv[4].split(',') for x in json.load(open(f))]
    step=int(sys.argv[2]);
    G=[]
    for c in F:
        W=lambda x:3 if x['t'] in('beam','ell','tee') and x.get('k',0)%2==0 else 2 if x['t'] in('corner','ell','tee') else 1
        lo=min(x['c'] for x in c);hi=max(x['c']+W(x) for x in c)
        if hi-lo>7: continue
        d=max(0,hi-7);G.append([{**x,'c':x['c']-d} for x in c])
    F=G[::step];K=int(sys.argv[3])
    for o in json.loads(sys.argv[1]):
        with Pool(2) as P: R=sum(P.map(work,[[F,[0,2,4,6],3,o,K,11],[F,[1,3,5,7],3,o,K,77]]),[])
        n=len(R);N=['Plains','Hill','Island','Ridge','Terr','Canyon','Valley','Twin']
        from collections import Counter
        pts=sum(3*(6-r[2]) for r in R if r[2])/n
        dp=sum(max(1,16-(len(F[r[1]])-1)) for r in R if not r[2])/n
        print('attacker %.1f defender %.1f points a turn'%(pts,dp))
        print(o,'cracked %d%% of %d'%(100*sum(1 for r in R if r[2])/n,n),{N[k]:round(100*sum(1 for r in R if r[0]==k and r[2])/max(1,sum(1 for r in R if r[0]==k))) for k in range(8)},dict(Counter(r[3] for r in R)),dict(Counter(r[2] for r in R)),'uses',dict(Counter(u for r in R for u in r[4].split(','))),'near/far %d/%d'%tuple(100*sum(1 for r in q if r[2])/len(q) for q in([r for r in R if r[5]<14],[r for r in R if r[5]>=14])),flush=True)
