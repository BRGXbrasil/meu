"""Browser checks; run a static server on port 3000, then python tests/apple-preview.py."""
import json
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import quote
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT.parent / 'artifacts'
ARTIFACTS.mkdir(exist_ok=True)
PAGES = ['index.html'] + [str(p.relative_to(ROOT)) for p in sorted((ROOT / 'standalone').glob('*.html'))]
BASE = 'http://127.0.0.1:3000/'

# The existing document and scripts must be byte-identical except for the new head loader.
if baseline := os.environ.get('MEU_BASE_REF'):
    for path in PAGES:
        original = subprocess.check_output(['git', 'show', baseline + ':' + path], cwd=ROOT)
        prefix = '../' if path.startswith('standalone/') else ''
        added = f'<script src="{prefix}assets/brgx-apple-preview.js"></script>\n'.encode()
        current = (ROOT / path).read_bytes().replace(added, b'', 1)
        if path == 'standalone/BRGX Dashboard.html':
            current = current.replace(b"t.href + (document.documentElement.dataset.preview === 'apple' ? '?preview=apple' : '')", b't.href')
        assert current == original, path
    print('PASS: original content, scripts, and styles preserved in all 12 HTML files', flush=True)

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    context = browser.new_context(service_workers='block')
    # Deterministic date and random discovery, isolated from the user's browser data.
    context.add_init_script("""Math.random = () => 0.25;
      {const OriginalDate=Date; window.Date=class extends OriginalDate {
        constructor(...a){super(...(a.length?a:['2026-12-01T12:00:00Z']));}
        static now(){return new OriginalDate('2026-12-01T12:00:00Z').getTime();}
      };}""")
    # Visual checks do not invoke remote AI/audio services or depend on PDF CDN availability.
    context.route(re.compile(r'^https?://(?!127\.0\.0\.1:3000/)'), lambda route: route.abort())
    page = context.new_page()
    page.set_default_timeout(10000)
    page.set_default_navigation_timeout(30000)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    results = []
    for path in PAGES:
        url = BASE + quote(path)
        page.goto(url, wait_until='domcontentloaded')
        page.wait_for_timeout(1000)
        default_text = page.locator('body').text_content()
        categories = page.evaluate("Object.fromEntries(['ritual','mente','corpo','criacao','trabalho','transporte','regeneracao','vinculo','expressao','financas','sono','folga'].map(k=>[k,getComputedStyle(document.documentElement).getPropertyValue('--'+k)]))")
        storage = page.evaluate('JSON.stringify(localStorage)')
        assert page.locator('html').get_attribute('data-preview') is None
        assert page.locator('link[href*="apple-preview.css"]').count() == 0
        page.goto(url + '?preview=apple', wait_until='domcontentloaded')
        page.wait_for_timeout(1000)
        assert page.locator('html').get_attribute('data-preview') == 'apple', path
        # Width-dependent line wrapping can insert line breaks, so compare words.
        assert page.locator('body').text_content().split() == default_text.split(), 'text changed: ' + path
        assert page.evaluate('JSON.stringify(localStorage)') == storage, 'storage changed: ' + path
        assert page.evaluate("Object.fromEntries(Object.keys(" + json.dumps(categories) + ").map(k=>[k,getComputedStyle(document.documentElement).getPropertyValue('--'+k)]))") == categories
        for width in [390, 768, 1440]:
            page.set_viewport_size({'width':width, 'height':1000})
            page.wait_for_timeout(50)
            overflow = page.evaluate('document.documentElement.scrollWidth > innerWidth')
            offenders = page.evaluate("Array.from(document.querySelectorAll('body *')).filter(e=>e.getBoundingClientRect().right>innerWidth+1 && getComputedStyle(e).position!=='fixed').slice(0,8).map(e=>e.className)") if overflow else []
            results.append({'page':path, 'width':width, 'overflow':overflow, 'offenders':offenders})
            if width == 390 and path == 'standalone/BRGX Caixa.html':
                assert page.locator('.wallet-hero .val').evaluate_all('els=>els.every(e=>e.getBoundingClientRect().height<35)'), 'currency amounts must fit on one line'
            if width == 390 and path in ['index.html','standalone/BRGX Rotina.html','standalone/BRGX Caixa.html']:
                page.screenshot(path=str(ARTIFACTS / (Path(path).stem + '-mobile.png')), full_page=True)
        if path == 'index.html':
            page.screenshot(path=str(ARTIFACTS/'MEU-desktop.png'), full_page=True)
        print('CHECKED:', path, flush=True)

    page.goto(BASE + '?preview=apple', wait_until='domcontentloaded')
    page.locator('.mod3').filter(has_text='Rotina').click()
    assert 'preview=apple' in page.url
    page.locator('.brgx-back').click()
    assert 'preview=apple' in page.url
    page.locator('[data-tab="mais"]').click()
    assert page.locator('#sheet-mais').is_visible()
    page.locator('[data-tab="dashboard"]').click()
    assert page.locator('.screen.active').is_visible()

    page.evaluate("""() => {
      const links = [
        ['query','standalone/BRGX Metas.html?sort=date#trail',false],
        ['external','https://example.com/standalone/BRGX Metas.html',false],
        ['classic','brgx.html',false],['hash','#section',false],
        ['download','standalone/BRGX Metas.html',true]
      ];
      for(const [id,href,download] of links){const a=document.createElement('a');a.id=id;a.href=href;if(download)a.download='file';document.body.append(a);}
    }""")
    page.wait_for_timeout(1000)
    assert page.locator('#query').get_attribute('href').endswith('?sort=date&preview=apple#trail')
    for name in ['external','classic','hash','download']:
        assert 'preview=apple' not in page.locator('#'+name).get_attribute('href')
    page.locator('#query').evaluate("a=>a.href='standalone/BRGX Caixa.html?cycle=2#details'")
    page.wait_for_timeout(50)
    assert page.locator('#query').get_attribute('href').endswith('?cycle=2&preview=apple#details')

    page.goto(BASE + 'standalone/BRGX%20Dashboard.html?preview=apple', wait_until='domcontentloaded')
    page.locator('#bento .tile').first.click()
    page.wait_for_url('**/BRGX%20Caixa.html*')
    assert 'preview=apple' in page.url, 'Dashboard tile must preserve preview'

    page.goto(BASE + 'standalone/BRGX%20Metas.html?preview=apple', wait_until='domcontentloaded')
    page.locator('#goalTitle').fill('Meta de teste da prévia')
    page.locator('#goalDeadline').fill('Q4 2026')
    page.locator('#addForm button').click()
    card = page.locator('.trail-card').filter(has_text='Meta de teste da prévia')
    assert card.is_visible()
    card.locator('[data-act="del"]').click()
    assert page.get_by_role('alertdialog').is_visible()
    page.locator('[data-act="cancel"]').click()
    assert card.is_visible()
    page.wait_for_timeout(200)
    card.locator('[data-act="del"]').click()
    page.locator('[data-act="confirm"]').click()
    assert card.count() == 0

    page.goto(BASE + 'standalone/BRGX%20Rotina.html?preview=apple', wait_until='domcontentloaded')
    tabs = page.locator('.view-tabs button')
    for i in range(tabs.count()):
        tabs.nth(i).click()
        assert 'active' in tabs.nth(i).get_attribute('class')
    page.emulate_media(reduced_motion='reduce')
    assert page.locator('.view-tabs button').first.evaluate('e=>getComputedStyle(e).transitionDuration') == '0s'
    page.keyboard.press('Tab')
    assert page.evaluate('document.activeElement !== document.body')

    page.goto(BASE + 'standalone/BRGX%20Biblioteca.html?preview=apple', wait_until='domcontentloaded')
    page.set_viewport_size({'width':390,'height':1000})
    page.locator('#bookTitulo').fill('Livro de teste')
    page.locator('#bookAutor').fill('Autor de teste')
    page.locator('#bookSubmitBtn').click()
    page.locator('#shelf .spine').first.click()
    assert page.locator('#reader').is_visible()
    assert page.locator('#readerTitle').inner_text() == 'Livro de teste — Autor de teste'
    assert not page.evaluate('document.documentElement.scrollWidth > innerWidth'), 'open reader overflows mobile'
    page.locator('#readerStatus').select_option('lendo')
    page.locator('#fecharReader').click()
    assert not page.locator('#reader').is_visible()

    # Simulate the same files beneath a deployment prefix, such as GitHub Pages /meu/.
    context.route(BASE + 'nested/**', lambda route: route.fulfill(response=route.fetch(url=route.request.url.replace('/nested/','/',1))))
    page.goto(BASE + 'nested/index.html?preview=apple', wait_until='domcontentloaded')
    href = page.locator('.mod3').filter(has_text='Rotina').get_attribute('href')
    assert href.startswith('/nested/standalone/') and href.endswith('?preview=apple')
    page.locator('.mod3').filter(has_text='Rotina').click()
    assert '/nested/standalone/' in page.url and 'preview=apple' in page.url
    page.locator('.brgx-back').click()
    assert '/nested/index.html?preview=apple' in page.url

    (ARTIFACTS/'viewport-results.json').write_text(json.dumps(results, indent=2))
    bad = [r for r in results if r['overflow']]
    print('VIEWPORT ISSUES:', json.dumps(bad), flush=True)
    print('PAGE ERRORS:', json.dumps(errors), flush=True)
    assert not bad, 'horizontal overflow'
    assert not errors, 'browser errors'
    print('PASS: 36 viewports; content/data/category parity; navigation; dynamic links; tabs; form and confirmation; reduced motion', flush=True)
    context.close()
    browser.close()
