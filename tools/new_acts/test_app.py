import sys, subprocess, time, asyncio
from playwright.async_api import async_playwright
APP = '/home/claude/epr-rules/EPR_app_pwa'
ids = sys.argv[1].split(','); query = sys.argv[2] if len(sys.argv) > 2 else ''
srv = subprocess.Popen(['python3', '-m', 'http.server', '8791'], cwd=APP, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={'width': 400, 'height': 860})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append('console:' + m.text))
        await pg.goto('http://localhost:8791/index.html'); await pg.wait_for_timeout(2500)
        await pg.click('[data-tab=browse]'); await pg.wait_for_timeout(400)
        t = await pg.locator('#view').inner_text()
        for i in ids:
            print('in browse list:', i, '->', any(True for _ in [0]) and (await pg.evaluate(f"!!document.querySelector('[data-d=\"{i}\"]')")))
        for i in ids:
            await pg.click('[data-tab=browse]'); await pg.wait_for_timeout(300)
            await pg.click(f'[data-d="{i}"]'); await pg.wait_for_timeout(600)
            print(f'[{i} contents]', (await pg.locator('#view').inner_text())[:700].replace('\n', ' | '))
            await pg.screenshot(path=f'/home/claude/build_new/shots/{i}_toc.png', full_page=True)
            await pg.locator('#view [data-go]').first.click(); await pg.wait_for_timeout(600)
            print(f'[{i} reader]', (await pg.locator('#view').inner_text())[:400].replace('\n', ' | '))
            await pg.screenshot(path=f'/home/claude/build_new/shots/{i}_reader.png')
            await pg.click('[data-tab=browse]'); await pg.wait_for_timeout(300); await pg.click(f'[data-d="{i}"]'); await pg.wait_for_timeout(500)
            await pg.click('[data-act=btab][data-t=sch]'); await pg.wait_for_timeout(500)
            print(f'[{i} sched/forms]', (await pg.locator('#view').inner_text())[:500].replace('\n', ' | '))
            await pg.screenshot(path=f'/home/claude/build_new/shots/{i}_forms.png')
            await pg.click('[data-act=btab][data-t=pdf]'); await pg.wait_for_timeout(3500)
            print(f'[{i} pdf]', (await pg.locator('#view').inner_text())[:300].replace('\n', ' | '))
            await pg.screenshot(path=f'/home/claude/build_new/shots/{i}_pdf.png')
        if query:
            print('tabs', await pg.evaluate("[...document.querySelectorAll('[data-tab]')].map(b=>b.dataset.tab)"))
            await pg.click('[data-tab=home]'); await pg.wait_for_timeout(600)
            print('inputs', await pg.evaluate("[...document.querySelectorAll('input')].map(i=>i.id+':'+i.placeholder)"))
            await pg.get_by_text('Keyword', exact=True).first.click(); await pg.wait_for_timeout(400)
            inp = pg.locator('#kw'); await inp.fill(query); await inp.press('Enter'); await pg.wait_for_timeout(1500)
            print('[search]', (await pg.locator('#view').inner_text())[:500].replace('\n', ' | '))
            await pg.screenshot(path='/home/claude/build_new/shots/search.png')
        print('ERRORS', errs); await b.close()
asyncio.run(main()); srv.terminate()
