from paths import *
exec(open('live.py').read().split("    A=phone('A')")[0].replace("try:\n  with","if 1:\n  with")+'''
    A=phone('A');B=phone('B')
    A.click('#online');A.fill('#nick','Ada');A.click('#next');until(A,vis('Place castle'));url=A.url;snap(A,'yourturn')
    A.click('#next');A.click('#done');until(A,"TEST.S.phase==='build'")
    A.click('#done');print('finish with no walls:',A.locator('#done').inner_text(),A.evaluate('TEST.S.phase'))
    B.goto(url);B.reload();until(B,vis('challenges you'));snap(B,'join')
    A.evaluate("c=>{TEST.S.cells=c;TEST.panel()}",G[1]['cells'][:6])
    B.click('#end');B.wait_for_timeout(200);snap(B,'ask');B.click('#go');B.wait_for_timeout(300);snap(B,'home1');print('left before join:',B.locator('#mine').inner_text());B.click('#mine button');until(B,vis('challenges you'))
    B.fill('#nick','Bo');B.click('#next');until(B,vis('Match started'));until(A,"!document.getElementById('toast').hidden");snap(A,'toast');snap(B,'started');print('A toast:',A.locator('#toast').inner_text())
    B.click('#next');until(B,"TEST.play&&TEST.play.live");
    c1=int(A.locator('#count').inner_text());A.click('#quit');A.wait_for_timeout(3000);c2=int(A.locator('#count').inner_text());A.click('#stay');print('clock behind the dialog',c1,'->',c2)
    A.wait_for_timeout(200);A.click('#quit');A.click('#go');A.wait_for_timeout(400);print('A home:',A.locator('#mine').inner_text());A.wait_for_timeout(62000);snap(A,'home2');A.click('#mine button');until(A,vis('Continue building'));print('after 62 s away:',h(A));snap(A,'continue');A.click('#next');until(A,"TEST.S.phase==='build'");print('pieces',A.evaluate('TEST.S.cells.length'),'clock',A.locator('#count').inner_text())
    A.click('#done');until(B,vis('Attack'),25);snap(B,'attack');B.click('#end');B.click('#go');B.wait_for_timeout(500);print('B home:',B.locator('#mine').inner_text());B.click('#mine button');until(B,vis('Your turn'));B.click('#next');until(B,"TEST.S.phase==='raid'");print('B is back in the attack')
    print('errors',errs)
    w=Image.new('RGB',(390*5,1520))
    for i,(t,x) in enumerate(shots[:10]):w.paste(x,(390*(i%5),760*(i//5)))
    w.save('j.png');print([t for t,_ in shots]);srv.kill()
''')
