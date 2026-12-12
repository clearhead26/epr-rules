import sys, subprocess, time, asyncio
from playwright.async_api import async_playwright
APP='/home/claude/epr-rules/EPR_app_pwa'
srv=subprocess.Popen(['python3','-m','http.server','8792'],cwd=APP,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch();pg=await b.new_page(viewport={'width':400,'height':1500})
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('http://localhost:8792/index.html');await pg.wait_for_timeout(2000)
        for d,label,fn in [x.split(':') for x in sys.argv[1:]]:
            await pg.click('[data-tab=browse]');await pg.wait_for_timeout(300);await pg.click(f'[data-d="{d}"]');await pg.wait_for_timeout(500)
            if label.startswith('S'): await pg.click('[data-act=btab][data-t=sch]');await pg.wait_for_timeout(400)
            await pg.locator('#view [data-go]').filter(has_text=label[1:] if label.startswith('S') else label).first.click();await pg.wait_for_timeout(700)
            await pg.screenshot(path=f'shots/{fn}.png')
        print('ERR',errs);await b.close()
asyncio.run(main());srv.terminate()
