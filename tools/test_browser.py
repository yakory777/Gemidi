#!/usr/bin/env python3
"""Optional UI/audio smoke test. Requires Playwright and a Chromium installation."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    executable=os.environ.get('CHROMIUM_PATH')
    options={'headless':True,'args':['--no-sandbox','--autoplay-policy=no-user-gesture-required']}
    if executable: options['executable_path']=executable
    browser=p.chromium.launch(**options)
    page=browser.new_page(viewport={'width':1440,'height':1100})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto((ROOT/'demo/index.html').as_uri())
    assert page.locator('#gate').is_disabled()
    page.click('#start')
    page.wait_for_function('nodes !== null && ctx.state === "running"')
    page.wait_for_timeout(100)
    assert page.evaluate('nodes.env.gain.value')==0
    page.locator('#gate').focus()
    page.keyboard.down('Space')
    page.wait_for_timeout(350)
    peak=page.evaluate('''() => {
      const b=new Float32Array(nodes.analyser.fftSize);
      nodes.analyser.getFloatTimeDomainData(b);
      return Math.max(...b.map(Math.abs));
    }''')
    assert peak>.005,peak
    page.screenshot(path=str(ROOT/'docs/assets/simulator-desktop.png'),full_page=True)
    page.keyboard.up('Space')
    page.wait_for_timeout(650)
    assert page.evaluate('held') is False
    assert page.evaluate('nodes.env.gain.value')<.0001
    page.click('#mute')
    page.wait_for_function('ctx === null')
    assert page.locator('#gate').is_disabled()
    page.click('#start')
    page.wait_for_function('nodes !== null && ctx.state === "running"')
    page.click('#mute')
    page.wait_for_function('ctx === null')
    page.set_viewport_size({'width':390,'height':844})
    assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
    assert not errors,errors
    browser.close()
print('PASS: browser start, silence, audible gate, release, mute, restart, mobile layout, no JS errors')
