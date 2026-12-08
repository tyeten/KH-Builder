# Box select, Shift/Ctrl-click toggle, Ctrl+A, group move (with waypoints) under zoom 1 and 1.5
from playwright.sync_api import sync_playwright
U='file:///home/claude/index.html'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(U);pg.click('text=Load sample hall')
    pg.goto(U+'#/graph');pg.wait_for_selector('.gc');pg.click('button:has-text("Auto-arrange")')
    pg.evaluate("setZoom(1);document.querySelector('#cv').scrollLeft=0;document.querySelector('#cv').scrollTop=0")
    def hdr(k):
        g=pg.locator('.gc[data-iid="s'+str([5,2,3,4][k])+'"] .gh > span:first-child').bounding_box();x,y=g['x']+5,g['y']+5
        print(k,x,y,pg.evaluate(f"(()=>{{const e=document.elementFromPoint({x},{y});return e.className+'/'+e.tagName}})()"));return x,y
    x,y=hdr(2);pg.keyboard.down('Control');pg.mouse.click(x,y);pg.keyboard.up('Control');print(pg.evaluate("[...SEL]"))
    x,y=hdr(3);pg.keyboard.down('Shift');pg.mouse.click(x,y);pg.keyboard.up('Shift');print(pg.evaluate("[...SEL]"))
    pg.keyboard.press('Control+a')
    pg.evaluate("window.CI=S.conns.findIndex(c=>c.a.split('|')[0]!==c.b.split('|')[0])");pg.evaluate("S.conns[CI].via=[{x:500,y:500}]")
    pg.evaluate('scrollTo(0,0)');x,y=hdr(0);pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x+45,y+25,steps=4);pg.mouse.up()
    print(pg.evaluate("[SEL.size,S.conns[CI].via,S.conns[CI].a,S.conns[CI].b]"))
    pg.evaluate("setZoom(1.5);document.querySelector('#cv').scrollLeft=0;document.querySelector('#cv').scrollTop=0")
    pg.evaluate('scrollTo(0,0)');b0=pg.evaluate("({...S.pos.s5})");x,y=hdr(0);pg.keyboard.press('Control+a');pg.mouse.move(x,y);pg.mouse.down();pg.mouse.move(x+100,y+50,steps=5);pg.mouse.up();print(b0,pg.evaluate("S.pos.s5"))
    print(errs)
