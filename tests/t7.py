from playwright.sync_api import sync_playwright
OUT='/tmp/claude-0/s/020260768702/scratchpad/'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/index.html');pg.click('text=Load sample hall')
    pg.goto('file:///home/claude/index.html#/graph');pg.wait_for_selector('.gc')
    for c in ['Video','Network','Security Cameras','Computers']: pg.click('.row >> button.sm:has-text("%s")'%c)
    pg.click('button:has-text("Auto-arrange")')
    card=lambda n:pg.locator('.gc:has-text("%s")'%n).first
    print('normal card has handle:',card('TOA A-824D').locator('.rz').count())
    with pg.expect_file_chooser() as fc: card('TOA A-824D').locator('a:has-text("Image")').click()
    fc.value.set_files(OUT+'dev.png');pg.wait_for_selector('.gc:has-text("TOA A-824D") .rz')
    pg.click('button:has-text("Auto-arrange")')
    pg.evaluate("document.querySelector('#cv').scrollLeft=500")
    c=card('TOA A-824D');g=lambda:c.evaluate('e=>[parseFloat(e.style.width),parseFloat(e.style.height)]')
    print('size before',g())
    rz=c.locator('.rz').bounding_box();x=rz['x']+9;y=rz['y']+9
    pg.mouse.move(x,y);pg.mouse.down()
    for k in range(1,9):pg.mouse.move(x+k*15,y+k*8)
    pg.mouse.up();print('size after +120px',g(),'saved cw',pg.evaluate("S.inst.find(i=>i.lib==='toa_a824d').cw"))
    # node/line still aligned
    nb=card('TOA A-824D').locator('.pn[data-ref$="|scr1"]').bounding_box();print('node ok at',round(nb['x']+7),round(nb['y']+7))
    # shrink below min
    pg.evaluate("document.querySelector('#cv').scrollLeft=500")
    rz=card('TOA A-824D').locator('.rz').bounding_box();x=rz['x']+9;y=rz['y']+9
    pg.mouse.move(x,y);pg.mouse.down()
    for k in range(1,15):pg.mouse.move(x-k*40,y)
    pg.mouse.up();print('min clamp width',card('TOA A-824D').evaluate('e=>parseFloat(e.style.width)'))
    # reset size via menu
    card('TOA A-824D').locator('a:has-text("Image")').click();pg.click('.pop button:has-text("Reset card size")');print('after reset',card('TOA A-824D').evaluate('e=>parseFloat(e.style.width)'))
    pg.screenshot(path=OUT+'rsz.png')
    print('ERR',errs)
