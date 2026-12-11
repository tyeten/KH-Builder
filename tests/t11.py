# Existing flag on cards and cables: device page, card menu, line popup, graph look, undo, save.
# Usage: python -I tests/t11.py <path to index.html> <output folder>
import sys,os,pathlib
from playwright.sync_api import sync_playwright
URL=pathlib.Path(sys.argv[1]).resolve().as_uri();OUT=sys.argv[2] if len(sys.argv)>2 else '.'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1400,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.evaluate("localStorage.clear()");pg.reload()
    pg.click('text=Create sample hall');pg.wait_for_function("window.S&&S.inst&&S.inst.length>5",timeout=15000)
    iid=pg.evaluate("S.inst[0].iid")
    pg.evaluate("location.hash='#/dev/"+iid+"'");pg.wait_for_selector('[data-iex]')
    pg.check('[data-iex]');assert pg.evaluate("S.inst[0].ex===true")
    assert pg.locator('h1 .exchip').count()==1
    pg.locator('[data-cex]').first.check();assert pg.evaluate("S.conns.some(c=>c.ex)")
    pg.evaluate("location.hash='#/graph'");pg.wait_for_selector('.gc')
    assert pg.locator('.gc.ex').count()==1 and pg.locator('.gc.ex .exchip').count()==1
    assert pg.locator('#lines path[stroke-dasharray="10 5"]').count()>=1
    pg.screenshot(path=os.path.join(OUT,'existing-graph.png'))
    # card menu with two selected
    ids=pg.evaluate("S.inst.slice(0,2).map(i=>i.iid)")
    pg.evaluate("SEL=new Set(%r);render()"%ids)
    pg.evaluate("openCardMenu('%s',{clientX:300,clientY:300})"%ids[0]);pg.wait_for_selector('.pop [data-iex]')
    assert 'some of the selected' in pg.inner_text('.pop .exck')
    pg.check('.pop [data-iex]');assert pg.evaluate("S.inst.slice(0,2).every(i=>i.ex)")
    pg.evaluate("undo()");assert pg.evaluate("S.inst[0].ex===true&&!S.inst[1].ex"),'undo'
    pg.reload();pg.wait_for_function("window.S&&S.inst&&S.inst.length>5")
    print('after reload ex cards:',pg.evaluate("S.inst.filter(i=>i.ex).length"),'ex conns:',pg.evaluate("S.conns.filter(c=>c.ex).length"))
    assert pg.evaluate("S.conns.filter(c=>c.ex).length")==1
    print('errors:',errs);assert not errs
    b.close()
print('t11 ok')
