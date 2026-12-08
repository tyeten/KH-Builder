from playwright.sync_api import sync_playwright
OUT='/tmp/claude-0/s/020260768702/scratchpad/'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/index.html');pg.click('text=Load sample hall')
    pg.goto('file:///home/claude/index.html#/graph');pg.wait_for_selector('.gc')
    print('z-order: svg',pg.evaluate("getComputedStyle(document.querySelector('#lines')).zIndex"),'card',pg.evaluate("getComputedStyle(document.querySelector('.gc')).zIndex"),'node',pg.evaluate("getComputedStyle(document.querySelector('.pn')).zIndex"))
    # first path midpoint
    mid=lambda:pg.evaluate('''()=>{const p=document.querySelector('path.cl');const l=p.getTotalLength();const q=p.getPointAtLength(l*0.5);const m=p.getScreenCTM();return [q.x*m.a+m.e,q.y*m.d+m.f]}''')
    d0=pg.evaluate("document.querySelector('path.cl').getAttribute('d')");x,y=mid()
    pg.mouse.move(x,y);pg.mouse.down()
    for k in range(1,9):pg.mouse.move(x+k*6,y+k*10)
    pg.mouse.up()
    d1=pg.evaluate("document.querySelector('path.cl').getAttribute('d')")
    print('repathed:',d0!=d1,'| waypoints',pg.locator('circle.vh').count(),'| popup opened after drag (should be 0):',pg.locator('.pop').count())
    print('via saved:',pg.evaluate("S.conns.filter(c=>c.via).map(c=>c.via)"))
    # drag the waypoint
    h=pg.locator('circle.vh').first.bounding_box();hx=h['x']+h['width']/2;hy=h['y']+h['height']/2
    pg.mouse.move(hx,hy);pg.mouse.down()
    for k in range(1,7):pg.mouse.move(hx-k*10,hy-k*5)
    pg.mouse.up();print('moved via:',pg.evaluate("S.conns.filter(c=>c.via).map(c=>c.via)"))
    # add a second waypoint by dragging another spot on the same path
    pg.evaluate("document.querySelector('#cv').scrollTop=0")
    # click (no drag) on a different line -> popup
    pg.evaluate("window.__x=1")
    n=pg.evaluate("document.querySelectorAll('path.cl').length")
    pt=pg.evaluate('''()=>{const p=document.querySelectorAll('path.cl')[3];const l=p.getTotalLength();const q=p.getPointAtLength(l*0.3);const m=p.getScreenCTM();return [q.x*m.a+m.e,q.y*m.d+m.f]}''')
    pg.mouse.click(pt[0],pt[1]);print('click opens popup:',pg.locator('.pop select').count()==1)
    pg.keyboard.press('Escape')
    # double-click waypoint removes it
    h=pg.locator('circle.vh').first.bounding_box();pg.mouse.dblclick(h['x']+h['width']/2,h['y']+h['height']/2)
    print('waypoints after dblclick',pg.locator('circle.vh').count(),'| via left',pg.evaluate("S.conns.filter(c=>c.via).length"))
    # undo restores
    pg.click('button:has-text("Undo")');print('undo -> waypoints',pg.locator('circle.vh').count())
    # existing behaviors: drop on card through a line; remove by dragging end to empty
    ref=pg.locator('.pn.c').first;bb=ref.bounding_box();n0=pg.evaluate("S.conns.length")
    pt2=pg.evaluate('''()=>{const r=document.querySelector('#cv').getBoundingClientRect();for(let y=r.bottom-20;y>r.top+20;y-=15)for(let x=r.right-30;x>r.left+30;x-=15){const es=document.elementsFromPoint(x,y).filter(e=>!e.closest('#lines'));if(es[0]&&(es[0].id==='cvi'||es[0].id==='cv'))return [x,y]}return null}''')
    pg.mouse.move(bb['x']+7,bb['y']+7);pg.mouse.down();pg.mouse.move(pt2[0],pt2[1],steps=8);pg.mouse.up()
    print('remove-by-drag still works:',pg.evaluate("S.conns.length")==n0-1)
    pg.screenshot(path=OUT+'via.png');print('ERR',errs)
