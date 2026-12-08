from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':420,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/index.html');pg.wait_for_selector('h1')
    pg.click('text=Start hall setup');pg.click('text=Load sample hall')
    print('conn cards',pg.locator('text=/^Connection \\d+/').count(),'jacks',pg.inner_text('text=/jacks connected/'))
    print('warnings',pg.locator('.call.warn').count())
    pg.screenshot(path='/tmp/claude-0/s/020260768702/scratchpad/conns.png')
    pg.goto('file:///home/claude/index.html#/c/front/1');pg.wait_for_selector('svg')
    print('svg nodes',pg.locator('svg rect').count())
    pg.screenshot(path='/tmp/claude-0/s/020260768702/scratchpad/diag.png',full_page=True)
    pg.goto('file:///home/claude/index.html#/c/front/2');pg.wait_for_selector('.tb');print('rows',pg.locator('.tb tr').count()-1,pg.inner_text('ul').replace('\n',' | '))
    pg.goto('file:///home/claude/index.html#/c/audio/6');print('als page',pg.inner_text('h1'),pg.inner_text('.fill >> nth=0'))
    # add connection with mismatch check via UI
    pg.goto('file:///home/claude/index.html#/setup');pg.click('text=Add connection')
    sels=pg.locator('select[data-cf=a]');n=sels.count();last=sels.nth(n-1)
    opts=last.locator('option').all_inner_texts();print(len(opts),'jack options')
    pg.screenshot(path='/tmp/claude-0/s/020260768702/scratchpad/new.png')
    # remove ALS tx -> page disappears
    pg.click('text=Gear');pg.locator('.pr2:has-text("Assistive listening transmitter") button').click()
    pg.goto('file:///home/claude/index.html#/c/audio/0');print('audio pages',pg.inner_text('text=/Page 1 of \\d+/'))
    print('ERR',errs)
