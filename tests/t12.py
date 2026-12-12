# Equipment Configurator list view: one row per card, sortable, Advanced mode fields (name, label, location, Existing), Edit, Delete (twice).
# Usage: python -I tests/t12.py <url or path of index.html> <output folder>
import sys,os,pathlib
from playwright.sync_api import sync_playwright
A=sys.argv[1];URL=A if A.startswith('http') else pathlib.Path(A).resolve().as_uri();OUT=sys.argv[2] if len(sys.argv)>2 else '.'
with sync_playwright() as p:
    b=p.chromium.launch(**({'executable_path':os.environ['PWCHROME']} if os.environ.get('PWCHROME') else {}));pg=b.new_page(viewport={'width':1600,'height':1000})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(URL);pg.evaluate("localStorage.clear()");pg.reload()
    pg.click('text=Create sample hall');pg.wait_for_function("typeof S!='undefined'&&S.inst&&S.inst.length>5",timeout=15000)
    assert pg.locator('[data-act=exall]').count()==0
    pg.evaluate("location.hash='#/lib'");pg.wait_for_selector('.lsc')
    pg.click('[data-act=lall][data-v="1"]');pg.wait_for_selector('.dbt')
    assert pg.locator('.dbt [data-etag]').count()==0 and pg.locator('[data-act=rdel]').count()==0
    pg.screenshot(path=os.path.join(OUT,'cfg-readonly.png'),full_page=True)
    pg.click('[data-act=adv]');pg.wait_for_selector('.dbt [data-etag]')
    n=pg.evaluate("S.inst.length");iid=pg.locator('tr[data-iid]').first.get_attribute('data-iid')
    row=lambda: pg.locator('tr[data-iid="%s"]'%iid)
    row().locator('[data-act=tagauto]').click();assert pg.evaluate("!!S.inst.find(i=>i.iid=='%s').tag"%iid)
    row().locator('[data-act=tagclr]').click();assert pg.evaluate("!S.inst.find(i=>i.iid=='%s').tag"%iid)
    row().locator('[data-iex]').check();assert pg.evaluate("S.inst.find(i=>i.iid=='%s').ex===true"%iid)
    loc=pg.evaluate("S.locs[1]");row().locator('[data-loc]').select_option(loc);assert pg.evaluate("S.inst.find(i=>i.iid=='%s').loc"%iid)==loc
    f=row().locator('[data-rn]');f.fill('My amp');f.press('Tab');assert pg.evaluate("S.inst.find(i=>i.iid=='%s').nm"%iid)=='My amp'
    pg.locator('[data-act=lsort][data-k=tag]').first.click();pg.locator('[data-act=lsort][data-k=tag]').first.click()
    pg.screenshot(path=os.path.join(OUT,'cfg-advanced.png'),full_page=True)
    row().locator('[data-act=rdel]').click();assert pg.evaluate("S.inst.length")==n
    row().locator('[data-act=rdel]').click();assert pg.evaluate("S.inst.length")==n-1
    iid=pg.locator('tr[data-iid]').first.get_attribute('data-iid')
    row().locator('[data-act=go]').last.click();pg.wait_for_function("location.hash=='#/dev/%s'"%iid)
    print('errors:',errs);assert not errs
    b.close()
print('t12 ok')
