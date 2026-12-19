"""Exercise the real HTML extracted from the signed APK on mobile Chromium."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from playwright.sync_api import sync_playwright
from package_app import HERE, build
from evidence.build import build as atlas

apk = Path(os.environ.get("APK", HERE / "build" / "AIdealAI-0.008.apk"))
with ZipFile(apk) as z:
    assert z.testzip() is None
    assert z.read("classes.dex").startswith(b"dex\n")
    assert z.read("assets/app.html") == build().encode()
    assert not any(name.endswith((".p12", ".keystore", ".pem")) for name in z.namelist())
    assert z.read("lib/arm64-v8a/libaideal.so")[:5] == b"\x7fELF\x02"
    assert z.read("lib/armeabi-v7a/libaideal.so")[:5] == b"\x7fELF\x01"
    assert z.read("lib/x86_64/libaideal.so")[:5] == b"\x7fELF\x02"
    assert int.from_bytes(z.read("assets/lessons.bin")[:4],"big")==8
    assert "assets/llama-license.txt" in z.namelist()
    lab = z.read("assets/atlas.html")
    assert lab == atlas().encode()
    html = z.read("assets/app.html")

with TemporaryDirectory() as temp, sync_playwright() as pw:
    document = Path(temp) / "app.html"
    document.write_bytes(html)
    browser = pw.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
    page = browser.new_page(viewport={"width": 360, "height": 740}, is_mobile=True, has_touch=True)
    page.set_default_timeout(4000)
    errors, requests = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("request", lambda r: requests.append(r.url) if r.url.startswith("http") else None)
    page.goto(document.as_uri())

    def screen(view):
        page.tap(f'[data-view="{view}"]')
        assert page.locator(f'[data-view="{view}"][aria-pressed=true]').count() == 1
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), view

    for width, height in [(320,640), (360,740), (412,915), (740,360)]:
        page.set_viewport_size(dict(width=width, height=height))
        screen("ask")
        page.tap("#access .quick button:first-child")
        assert "5 of 14" in page.inner_text("#reachAnswer")
        page.fill("#reachQuestion", "How many false alarms?")
        page.tap("#questionForm button")
        assert "81 false alarms" in page.inner_text("#reachAnswer")
        page.tap("#setup summary")
        page.select_option("#plan", index=3)
        assert page.locator("#reachAnswer").is_hidden()
        page.select_option("#reachBudget", ".1")
        assert "17 of 64" in page.inner_text("#reachBars")
        page.evaluate("""() => {
          for(let i=0;i<9;i++) for(let j=0;j<3;j++) for(let k=0;k<3;k++){
            ['plan','reachRise','reachBudget'].forEach((id,n)=>{
              document.getElementById(id).selectedIndex=[i,j,k][n];
            });
            document.getElementById('plan').dispatchEvent(new Event('change',{bubbles:true}));
            document.querySelector('#access .quick button').click();
            if (document.getElementById('reachAnswer').hidden || document.documentElement.scrollWidth > innerWidth ||
                /undefined|NaN/.test(document.body.innerText)) throw Error('Comparison '+[i,j,k]);
          }
        }""")
        assert page.evaluate("window.appBack()")
        screen("villages")
        page.fill("#seed", "42")
        page.dispatch_event("#seed", "input")
        assert "1606" in page.inner_text("#results")
        page.tap("#sharing")
        assert "803 fewer" in page.inner_text("#villageAnswer")
        page.tap("#controls button")
        assert page.input_value("#seed") == "43"
        assert page.locator("#villageAnswer").is_hidden()
        page.tap("#forecast")
        assert "predicted" in page.inner_text("#villageAnswer")
        assert page.evaluate("window.appBack()")
        assert page.locator("#access").is_visible()
        screen("places")
        assert page.locator("#country option").count() == 217
        page.select_option("#country", "ISR")
        assert page.locator("#charts article").count() == 4
        screen("hunger")
        page.tap("#replay")
        assert page.locator("#comparison tr").count() == 6
        page.tap("#test")
        assert page.locator("#performance article").count() == 4
        page.tap("#warnings")
        page.tap("#openAccess")
        assert "29 of 64" in page.inner_text("#reachBars")
        assert not errors and not requests, (errors, requests)
        print(width, height, "passed")
    document = Path(temp) / "atlas.html"
    document.write_bytes(lab)
    for width, height in [(320,640),(360,740),(412,915),(740,360)]:
        page.set_viewport_size(dict(width=width,height=height))
        page.goto(document.as_uri())
        assert page.locator("#country option").count()==218
        assert "92.28%" in page.inner_text("main")
        page.select_option("#country","ASM")
        page.select_option("#metric","0")
        assert "No data" in page.inner_text("main .accent")
        page.select_option("#country","ISR")
        page.select_option("#start","2025")
        assert "later end year" in page.inner_text("main")
        page.select_option("#start","2010")
        for lang in ("en","he"):
            if lang=="he":page.tap("#lang")
            for i in range(4):
                page.locator("nav button").nth(i).tap()
                assert page.evaluate("document.documentElement.scrollWidth<=innerWidth"),(lang,width,i)
                if i==0:
                    page.tap("main summary")
                    assert "-0.13" in page.inner_text("main")
                if i==1:
                    assert page.locator("#food option").count()==399
                    page.fill("#portion","-5")
                    assert "5000" in page.inner_text("main")
                    page.fill("#portion","250")
                    assert "× 250" in page.inner_text("main")
                    assert page.locator("#month option").count()==24
                    page.select_option("#month","2024-01")
                    assert "7.83 kg" in page.inner_text("main")
                if i==2:
                    assert "9.136" in page.inner_text("main")
                    page.select_option("#bonus","1")
                    assert "50%" in page.inner_text("main")
                if i==3:
                    assert page.locator("main details").count()==12
                    page.locator("main summary").first.tap()
                    assert "5%" in page.inner_text("main")
        assert not errors and not requests,(errors,requests)
        print(width,height,"evidence lab passed")
    browser.close()
