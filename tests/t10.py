# Cable labels: prefixes, fixed numbers, Renumber, hand edits, label sheet, takeoff and guides.
# Usage: python -I tests/t10.py <path to index.html> <output folder>
import sys,os
from playwright.sync_api import sync_playwright
import pathlib;URL=pathlib.Path(sys.argv[1]).resolve().as_uri();OUT=sys.argv[2] if len(sys.argv)>2 else '.'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.evaluate("localStorage.clear()");pg.reload();pg.click('text=Load sample hall')
    assert pg.evaluate("S.conns.every(c=>!c.lbl)"),'cables should start blank'
    pg.evaluate("assignLabels(S.conns);save()")
    L=lambda:pg.evaluate("S.conns.map(c=>[c.cable,c.lbl||null])")
    ls=L();print('labels:',ls)
    assert all((c in('wireless','toa_slot'))==(l is None) for c,l in ls)
    lbls=[l for c,l in ls if l];assert len(set(lbls))==len(lbls)
    pf={l[:3] for l in lbls};print('prefixes:',sorted(pf))
    assert pf<= {'AUD','VID','NET','CAM','CMP','PWR'} and 'AUD01' in lbls and 'VID01' in lbls and 'NET01' in lbls
    assert pg.evaluate("S.conns.find(c=>c.a.startsWith(S.inst.find(i=>i.lib==='g6').iid)||c.b.startsWith(S.inst.find(i=>i.lib==='g6').iid)).lbl").startswith('CAM')
    # delete NET01: gap stays, new cable takes next number
    pg.evaluate("S.conns=S.conns.filter(c=>c.lbl!=='NET01');save()")
    nets=sorted(l for c,l in L() if l and l.startswith('NET'));print('after delete:',nets);assert 'NET01' not in nets
    pg.evaluate("const u=S.inst.find(i=>i.lib==='usw24'),d=S.inst.find(i=>i.lib==='udm');addConn(d.iid+'|lan2',u.iid+'|port5');assignLabels([S.conns[S.conns.length-1]]);save()")
    nn=pg.evaluate("S.conns[S.conns.length-1].lbl");print('new cable:',nn);assert nn=='NET05',nn
    # hand edit
    pg.evaluate("const c=S.conns.find(c=>c.lbl==='AUD02');c.lbl='STAGE1';c.lblm=true;save()")
    # renumber closes gap, keeps edit
    pg.evaluate("renumberLabels()")
    ls2=L();nets=sorted(l for c,l in ls2 if l and l.startswith('NET'));print('renumbered NET:',nets);assert nets==['NET01','NET02','NET03','NET04']
    assert any(l=='STAGE1' for c,l in ls2) and 'AUD02' in [l for c,l in ls2]
    # label sheet
    pg.goto(URL+'#/labels');pg.wait_for_selector('.lbl')
    n=pg.locator('.lgrid .lbl:not(.eq)').count();k=len([1 for c,l in ls2 if l]);print('sheet labels:',n,'cables:',k);assert n==2*k
    pg.screenshot(path=os.path.join(OUT,'labels.png'),full_page=True)
    # graph: chip shows label; popup field edit
    pg.goto(URL+'#/graph');pg.wait_for_selector('.gc')
    assert pg.locator('#lines tspan',has_text='AUD01').count()==1
    pt=pg.evaluate('''()=>{const c=S.conns.find(c=>c.lbl==='VID01');const p=document.querySelector('path.cl[data-cid="'+c.id+'"]');p.scrollIntoView&&0;const l=p.getTotalLength(),q=p.getPointAtLength(l*0.3),m=p.getScreenCTM();return [q.x*m.a+m.e,q.y*m.d+m.f]}''')
    pg.evaluate("document.querySelector('#cv').scrollTo(0,0)")
    pg.mouse.click(pt[0],pt[1]);pg.wait_for_selector('.pop [data-clbl]')
    pg.fill('.pop [data-clbl]','vid-pc');pg.press('.pop [data-clbl]','Enter');pg.keyboard.press('Tab')
    print('popup edit:',pg.evaluate("S.conns.filter(c=>c.lblm).map(c=>c.lbl)"))
    assert 'VID-PC' in pg.evaluate("S.conns.filter(c=>c.lblm).map(c=>c.lbl)")
    pg.screenshot(path=os.path.join(OUT,'graph.png'))
    # takeoff and guide use the labels
    sched=pg.evaluate("takeoffData().sched.map(s=>s.lbl)");print('schedule order:',sched[:6]);assert sched[0]=='AUD01'
    pg.goto(URL+'#/guide/install');pg.wait_for_selector('.gdoc')
    assert pg.locator('.gt.cab .ltag',has_text='AUD01').count()>=1
    pg.goto(URL+'#/');assert pg.locator('text=Cable labels').count()>=1
    print('errors:',errs);assert not errs
    print('PASS')
