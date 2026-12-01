"""借書小幫手 模擬測試＋截圖（虛構資料）。用法：在 tests/ 內 python shoot.py；結果在 tests/out/"""
import asyncio, os, pathlib
HERE=pathlib.Path(__file__).resolve().parent
os.chdir(HERE); os.makedirs('out',exist_ok=True)
from playwright.async_api import async_playwright
EXT=str(HERE.parent/'借書小幫手')
HTML=open('demo-mock.html',encoding='utf-8').read(); JQ=open('jquery.min.js',encoding='utf-8').read()
async def main():
    async with async_playwright() as p:
        ctx=await p.chromium.launch_persistent_context(str(HERE/'.pwprofile'),headless=True,channel='chromium',viewport={'width':1600,'height':900},
            args=[f'--disable-extensions-except={EXT}',f'--load-extension={EXT}'],locale='zh-TW')
        async def route(r):
            if r.request.url.endswith('jquery.min.js'): await r.fulfill(body=JQ,content_type='application/javascript')
            else: await r.fulfill(body=HTML,content_type='text/html; charset=utf-8')
        await ctx.route('https://read.k12ea.gov.tw/**',route)
        sw=ctx.service_workers[0] if ctx.service_workers else await ctx.wait_for_event('serviceworker')
        op=await ctx.new_page(); op.on('pageerror',lambda e:print('ERR',e)); await op.set_viewport_size({'width':1000,'height':1000})
        await op.goto(f'chrome-extension://{sw.url.split("/")[2]}/options.html'); await op.wait_for_timeout(500)
        await op.set_input_files('#file','fake_roster.csv'); await op.wait_for_timeout(800)
        await op.screenshot(path='out/opt_import.png'); 
        await op.click('#save'); await op.wait_for_timeout(300)
        await op.screenshot(path='out/opt_full.png',full_page=True)
        pg=await ctx.new_page(); pg.on('pageerror',lambda e:print('PERR',e))
        await pg.goto('https://read.k12ea.gov.tw/main#'); await pg.wait_for_timeout(1500); k=pg.keyboard
        await pg.click('#rd'); await pg.wait_for_timeout(300); await pg.screenshot(path='out/01_idle.png')
        await k.type('5123'); await k.press('Enter'); await pg.wait_for_timeout(1500); await pg.screenshot(path='out/02_borrow.png')
        await k.type('00034001'); await k.press('Enter'); await pg.wait_for_timeout(400); await k.type('00034002'); await k.press('Enter'); await pg.wait_for_timeout(1500)
        await pg.screenshot(path='out/03_full.png')
        await k.type('2311'); await k.press('Enter'); await pg.wait_for_timeout(1500); await pg.screenshot(path='out/04_overdue.png')
        await k.press('NumpadAdd'); await k.type('5102'); await k.press('Enter'); await pg.wait_for_timeout(4800); await pg.screenshot(path='out/05_mismatch.png')
        await k.press('NumpadAdd'); await k.press('NumpadDecimal'); await k.type('90034926'); await k.press('Enter'); await pg.wait_for_timeout(1500); await pg.screenshot(path='out/06_return.png')
        await k.press('NumpadDivide'); await k.type('51'); await pg.wait_for_timeout(300); await pg.screenshot(path='out/07_pick.png')
        await k.press('NumpadEnter'); await pg.wait_for_timeout(400); await k.type('23'); await k.press('Enter'); await pg.wait_for_timeout(1500); await pg.screenshot(path='out/08_class.png')
        await ctx.close()
        b=await p.chromium.launch(); c=await b.new_page(viewport={'width':1100,'height':660})
        await c.goto((HERE.parent/'數字鍵盤操作卡.html').as_uri()); await c.screenshot(path='out/09_numpad.png'); await b.close()
asyncio.run(main())
