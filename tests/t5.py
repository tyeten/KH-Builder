from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':900,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/index.html');pg.click('text=Load sample hall')
    pg.goto('file:///home/claude/index.html#/');pg.click('.tile:has-text("Video")');pg.click('.tile:has-text("65 inch")')
    print('jacks before',pg.locator('.jack').count())
    pg.click('button:has-text("Customize jacks")')
    pg.fill('#npl','DisplayPort in');pg.select_option('#npt','dp');pg.select_option('#npd','in');pg.click('.pe button.pri')
    print('jacks after add',pg.locator('.jack').count(),pg.locator('select[data-jack$="|dp"]').count() if False else '')
    # now the PC DP out should list this new DP input
    pg.goto('file:///home/claude/index.html#/');pg.click('.tile:has-text("Computers")');pg.click('.tile:has-text("EliteDesk")')
    opts=pg.locator('select[data-jack$="|dp2"] option').all_inner_texts();print('PC DisplayPort out 2 options:',opts)
    # rename + change type of connected jack on projector: HDMI in -> DP: connection should be removed
    pg.goto('file:///home/claude/index.html#/');pg.click('.tile:has-text("Video")');pg.click('.tile:has-text("65 inch")')
    pg.locator('input[data-pe=label]').first.fill('Main HDMI')
    pg.locator('select[data-pe=type]').first.select_option('dp')
    print('toast:',pg.locator('.toast').inner_text())
    pg.click('button:has-text("Reset to library jacks")');pg.click('button:has-text("Reset to library jacks")')
    print('after reset jacks',pg.locator('.jack').count())
    # custom gear with own jacks
    pg.goto('file:///home/claude/index.html#/cat/Audio');pg.fill('#gc','Stage monitor');pg.click('text=Add custom');pg.click('.tile:has-text("Stage monitor")')
    pg.fill('#npl','Speaker in');pg.select_option('#npt','spk70');pg.select_option('#npd','in');pg.click('.pe button.pri')
    print('custom jack count',pg.locator('.jack').count())
    pg.goto('file:///home/claude/index.html#/graph');pg.wait_for_selector('.gc');print('graph has custom card',pg.locator('.gc:has-text("Stage monitor") .pn').count())
    print('ERR',errs)
