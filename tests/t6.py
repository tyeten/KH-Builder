from playwright.sync_api import sync_playwright
OUT='/tmp/claude-0/s/020260768702/scratchpad/'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/index.html');pg.click('text=Load sample hall')
    pg.goto('file:///home/claude/index.html#/graph');pg.wait_for_selector('.gc')
    card=lambda n:pg.locator('.gc:has-text("%s")'%n).first
    # filter to Audio so mixer + receivers visible
    for c in ['Video','Network','Security Cameras','Computers']: pg.click('.row >> button.sm:has-text("%s")'%c)
    pg.click('button:has-text("Auto-arrange")')
    nodeless=card('TOA A-824D').locator('.pl.pi').count();print('no image yet -> image chips:',nodeless)
    h0=card('TOA A-824D').evaluate('e=>e.style.height')
    # upload image via header link
    with pg.expect_file_chooser() as fc:
        card('TOA A-824D').locator('a:has-text("Image")').click()
    fc.value.set_files(OUT+'dev.png');pg.wait_for_selector('.gc:has-text("TOA A-824D") .gi img')
    c=card('TOA A-824D');print('image card height',h0,'->',c.evaluate('e=>e.style.height'),'chips',c.locator('.pl.pi').count(),'nodes',c.locator('.pn').count())
    # other cards untouched
    print('other card still normal (rows):',card('Behringer UCA222').locator('.pl.pi').count()==0)
    # move node: drag "Input 1" chip to middle of image
    chip=c.locator('.pl.pi:text-is("Input 1")');cb=chip.bounding_box();gi=c.locator('.gi').bounding_box()
    tx=gi['x']+gi['width']*0.5;ty=gi['y']+gi['height']*0.5
    pg.mouse.move(cb['x']+8,cb['y']+9);pg.mouse.down()
    for k in range(1,11):pg.mouse.move(cb['x']+8+(tx-cb['x']-8)*k/10,cb['y']+9+(ty-cb['y']-9)*k/10)
    pg.mouse.up()
    print('saved pp:',pg.evaluate("S.inst.find(i=>i.lib==='toa_a824d').pp"))
    # connection from moved node still attached? count conns unchanged and line anchored to node
    nb=c.locator('.pn[data-ref$="|in1"]').bounding_box();print('node center',round(nb['x']+7),round(nb['y']+7),'target',round(tx),round(ty))
    # connect from a node on the image card to another card (drag 'Input 2' node to UCA? just test new connection drag starts)
    n2=c.locator('.pn[data-ref$="|in2"]').bounding_box();print('conns before',pg.evaluate("S.conns.length"))
    pg.mouse.move(n2['x']+7,n2['y']+7);pg.mouse.down();pg.mouse.move(n2['x']-120,n2['y']+7,steps=6);print('drag kind',pg.evaluate("DR&&DR.kind"));pg.mouse.up()
    pg.screenshot(path=OUT+'img_card.png')
    # remove image -> normal again
    c.locator('a:has-text("Image")').click();pg.click('.pop button:has-text("Remove image")');pg.click('.pop button:has-text("Remove image")') if pg.locator('.pop').count() else None
    print('after remove chips',card('TOA A-824D').locator('.pl.pi').count(),'std labels',card('TOA A-824D').locator('.pl.L').count())
    print('ERR',errs)
