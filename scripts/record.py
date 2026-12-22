"""Exercise the exported replay in Chrome and capture the verified states for the talk."""
from pathlib import Path
import json
import subprocess as sp
from playwright.sync_api import sync_playwright
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.app import build, dest

tmp=ROOT/'.media'
parts=[(0,10,'兩週保留資料  /  336 個時段，335 筆有效'),
       (0,9,'拖動時間軸追查缺測點，兩週沒有超門檻事件'),
       (1,10,'切換人工注入副本，聚焦偏差最大的偏高事件'),
       (1,12,'E117    0.3325 ＋ 0.1750 − 0.1925 ＝ 0.3150 kWh'),
       (1,9,'模型取回 12.8 °C，卻選了核對電表。補充提醒不計分'),
       (2,11,'六個零值合併為一件，先查通訊與供電'),
       (3,10,'遮罩前 80 格，覆蓋率低於 90% 時停止分析'),
       (4,10,'缺少氣溫只停用天氣工具，仍可分析電表'),
       (5,9,'總表無法確診設備，需補分表、工單與介入紀錄')]


def record():
    (tmp/'review').mkdir(parents=True,exist_ok=True)
    build()
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='chrome',headless=True)
        page=browser.new_page(viewport={'width':1440,'height':810})
        errors=[]
        page.on('pageerror',lambda e: errors.append(e))
        page.goto(dest.resolve().as_uri())
        page.set_default_timeout(5000)
        nav=page.locator('nav button')
        for width in [390,768,1024,1440]:
            page.set_viewport_size({'width':width,'height':810})
            for i in range(6):
                nav.nth(i).click()
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(i,width)
                assert page.locator('#type').inner_text()
                if width==390 and i==1:
                    page.screenshot(path=str(tmp/'mobile.png'),full_page=True)
        nav.nth(1).click()
        page.locator('#zoom').click()
        assert page.locator('#cursor').get_attribute('max')=='335'
        page.locator('#zoom').click()
        with page.expect_download() as dl:
            page.locator('#download').click()
        export=json.loads(Path(dl.value.path()).read_text(encoding='utf8'))
        assert export['report']['claim']['id']=='E117' and len(export['raw'])==336
        page.locator('summary').click()
        assert page.locator('#rows tr').count()==336
        page.locator('summary').click()
        page.evaluate("window.scrollTo(0,0)")
        page.add_style_tag(content="""
            .trace{margin-top:9px;padding:9px 16px} #ledger,footer{display:none}
            body:after{content:attr(data-caption);position:fixed;bottom:0;left:0;right:0;background:#102d40;color:white;
            text-align:center;font:bold 25px/62px 'Microsoft JhengHei'}
            .focus{outline:3px solid #de802b;outline-offset:3px;border-radius:4px}
        """)
        for j,(idx,sec,caption) in enumerate(parts):
            nav.nth(idx).click()
            page.mouse.move(0,0)
            page.evaluate("""(s)=>{document.querySelectorAll('.focus').forEach(el=>el.classList.remove('focus'));document.body.dataset.caption=s}""",caption)
            if j==1:
                page.locator('#cursor').fill('50')
                assert '缺測' in page.locator('#tip').inner_text()
            focus=['#kpi article:first-child','#tip','nav .on','#proof','#message','#proof','#banner','#message','#message'][j]
            page.locator(focus).evaluate("el=>el.classList.add('focus')")
            bottom=page.evaluate("document.querySelector('.trace').getBoundingClientRect().bottom")
            print(j,round(bottom),page.locator('#type').inner_text())
            assert bottom<=747, (j,bottom)
            page.screenshot(path=str(tmp/f'frame{j}.png'))
        assert not errors,errors
        browser.close()
    listing=tmp/'frames.txt'
    listing.write_text(''.join(f"file 'frame{i}.png'\nduration 1\n"*part[1] for i,part in enumerate(parts))+"file 'frame8.png'\n")
    sp.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(listing),'-vf',
            'fps=10,format=yuv420p','-c:v','libx264','-preset','fast','-crf','16','-movflags','+faststart',
            '-t',str(sum(t for _,t,_ in parts)),str(tmp/'review'/'Demo.mp4')],check=True)

if __name__=='__main__':
    record()
