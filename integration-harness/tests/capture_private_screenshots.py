"""Capture clean release screenshots on the loopback-only private dashboard."""
import sys
from pathlib import Path
sys.path.append('/usr/local/lib/python3.12/dist-packages')
from playwright.sync_api import sync_playwright
from harness.api import make_server
import threading
server=make_server(0);thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
base='http://127.0.0.1:'+str(server.server_port);output=Path(__file__).resolve().parent.parent/'verification'
try:
    with sync_playwright()as p:
        browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
        for width,height in [(1440,900),(768,1024),(390,844)]:
            page=browser.new_page(viewport={'width':width,'height':height},device_scale_factor=1)
            page.goto(base);page.wait_for_selector('#fixture-rows tr',state='attached')
            page.locator('[data-stage="4"]').click();page.evaluate('window.scrollTo(0, 0)')
            page.screenshot(path=str(output/('private-lab-'+str(width)+'.png')),full_page=False)
            print('Captured',width,'×',height,'private controlled-write dashboard')
            page.close()
        browser.close()
finally:
    server.shutdown();server.server_close();thread.join(timeout=5)
