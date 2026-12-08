from playwright.sync_api import sync_playwright
OUT='/tmp/claude-0/s/020260768702/scratchpad/'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1100,'height':800})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/index.html');pg.wait_for_selector('h1')
    # add gear manually: PC and a display, then check type-aware options
    pg.click('text=Computers');pg.select_option('#gs',label='HP EliteDesk 800 computer');pg.click('button.pri:has-text("Add")')
    pg.click('a:has-text("Hall setup"), button:has-text("Hall setup")');pg.click('.tile:has-text("Video")')
    pg.select_option('#gs',label='65 inch display');pg.click('button.pri:has-text("Add")')
    pg.select_option('#gs',label='HDMI to SDI converter');pg.click('button.pri:has-text("Add")')
    pg.goto('file:///home/claude/index.html#/');pg.click('.tile:has-text("Computers")');pg.click('.tile:has-text("EliteDesk")')
    print('dev page',pg.inner_text('h1'))
    # HDMI out jack options
    sel=pg.locator('select[data-jack$="|hdmi"]');opts=sel.locator('option').all_inner_texts();print('HDMI out options:',opts)
    sel.select_option(index=1);print('connected; cable select:',pg.locator('select[data-cable]').count())
    # DP out options (no display DP) 
    print('DP out options:',pg.locator('select[data-jack$="|dp1"] option').all_inner_texts())
    # sample + graph
    pg.goto('file:///home/claude/index.html#/');pg.click('text=Load sample hall');pg.click('text=Clear all') if False else None
    pg.on('dialog',lambda d:d.accept())
    pg.click('text=Load sample hall'); 
    pg.wait_for_timeout(200)
    print('toast',[t for t in pg.locator('.toast').all_inner_texts()])
    pg.click('text=Load sample hall')
    pg.goto('file:///home/claude/index.html#/graph');pg.wait_for_selector('.gc')
    print('cards',pg.locator('.gc').count(),'lines',pg.locator('path.cl').count())
    pg.screenshot(path=OUT+'graph.png')
    for c in ['Audio','Video','Computers','Security Cameras']: pg.click('button.sm:has-text("%s")'%c)
    pg.click('button:has-text("Auto-arrange")');print('visible cards after filter',pg.locator('.gc').count())
    # drag: remove connection by dragging connected port to empty space
    ref=pg.locator('.pn.c').first;ref_ref=ref.get_attribute('data-ref');bb=ref.bounding_box()
    n0=pg.locator('path.cl').count()
    pt=pg.evaluate('''()=>{const r=document.querySelector('#cv').getBoundingClientRect();for(let y=r.bottom-20;y>r.top+20;y-=15)for(let x=r.right-30;x>r.left+30;x-=15){const e=document.elementFromPoint(x,y);if(e&&(e.id==='cvi'||e.id==='cv'))return [x,y]}return null}''');print('empty pt',pt)
    pg.mouse.move(bb['x']+7,bb['y']+7);pg.mouse.down();pg.mouse.move(pt[0],pt[1],steps=8);pg.mouse.up()
    print('after remove',pg.locator('path.cl').count(),'(was',n0,')')
    pg.click('.toast button')  # undo
    print('after undo',pg.locator('path.cl').count())
    # drag an unconnected jack of PC (hdmi? connected). find free valid: pc dp2 -> monitor? no monitor in sample. use pc 'usb3' -> ...none. Use 'conf24' hdmi in <- pc hdmi out? pc hdmi connected.
    # create new: drag udm lan2 (free) to usw card
    free=pg.locator('.gc:has-text("Dream Machine") .pn:not(.c)').first;fb=free.bounding_box()
    sw=pg.locator('.gc:has-text("24-port PoE") .gh').bounding_box()
    pg.mouse.move(fb['x']+7,fb['y']+7);pg.mouse.down();pg.mouse.move(sw['x']+100,sw['y']+60,steps=10);pg.mouse.up()
    print('picker options',pg.locator('.pop button.opt').count())
    pg.locator('.pop button.opt').first.click();print('after connect',pg.locator('path.cl').count())
    # card drag
    h=pg.locator('.gh >> nth=0');hb=h.bounding_box();pg.mouse.move(hb['x']+20,hb['y']+15);pg.mouse.down();pg.mouse.move(hb['x']+120,hb['y']+90,steps=5);pg.mouse.up()
    print('card moved',pg.locator('.gc >> nth=0').evaluate('e=>e.style.left+","+e.style.top'))
    # line click popup
    pg.locator('path.cl').first.click(force=True);print('line popup',pg.locator('.pop select').count())
    pg.screenshot(path=OUT+'graph2.png')
    print('ERR',errs)
