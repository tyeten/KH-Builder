from playwright.sync_api import sync_playwright
OUT='/tmp/claude-0/s/020260768702/scratchpad/'
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1300,'height':900})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('file:///home/claude/index.html');pg.click('text=Load sample hall');pg.goto('file:///home/claude/index.html#/graph');pg.wait_for_selector('.gc')
    def side(card,label):
        return pg.evaluate('''([c,l])=>{const g=[...document.querySelectorAll('.gc')].find(x=>x.querySelector('.gh span').textContent.startsWith(c));const lab=[...g.querySelectorAll('.pl')].find(x=>x.textContent===l);const n=lab.previousElementSibling;return [parseFloat(n.style.left),parseFloat(n.style.top)]}''',[card,label])
    print('PC USB 1 (source->uca):',side('HP EliteDesk','USB 1'),' USB 2 (camera feeds PC):',side('HP EliteDesk','USB 2'),' USB 3 (free):',side('HP EliteDesk','USB 3'))
    print('Camera USB out:',side('USB camera','USB out'))
    print('UCA USB in:',side('Behringer','USB in'))
    # add a second camera via filter-free page: drag test with PC free usb: use camera? create new camera
    pg.goto('file:///home/claude/index.html#/cat/Computers');pg.select_option('#gs',label='USB camera');pg.click('button.pri:has-text("Add")')
    pg.goto('file:///home/claude/index.html#/graph');pg.wait_for_selector('.gc')
    cam=pg.locator('.gc:has-text("USB camera")').last;cam.scroll_into_view_if_needed();pg.evaluate("document.querySelector('#cv').scrollTop=0;document.querySelector('#cv').scrollLeft=700");cb=cam.locator('.pn').first.bounding_box();print('cam bbox',cb)
    pg.mouse.move(cb['x']+7,cb['y']+7);pg.mouse.down();pg.mouse.move(cb['x']+60,cb['y']+60,steps=5)
    print('DURING DRAG PC USB 3:',side('HP EliteDesk','USB 3'),'(x=-7 means left/input side)')
    pg.mouse.up()
    pg.screenshot(path=OUT+'g3.png')
    print('ERR',errs)
