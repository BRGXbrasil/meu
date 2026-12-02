from playwright.sync_api import sync_playwright
from pathlib import Path
import subprocess,re
root=Path(__file__).resolve().parents[1]
html=(root/'standalone/BRGX Oracle.html').read_text()
for i,script in enumerate(re.findall(r'<script>(.*?)</script>',html,re.S)):
 p=Path('/tmp/oracle-inline.js');p.write_text(script);subprocess.run(['node','--check',str(p)],check=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto('http://127.0.0.1:3000/standalone/BRGX%20Oracle.html')
 page.locator('#genBtn').click();assert page.locator('#readingBox .reading-hero').is_visible()
 assert 'Ciclos pessoais' in page.locator('#readingBox').inner_text()
 page.locator('#oracleNote').fill('Quero experimentar um próximo passo pequeno.');page.locator('#oracleSaveNote').click()
 page.locator('#modeSintese').click();page.locator('#genBtn').click()
 assert 'confirmação independente' in page.locator('#readingBox').inner_text()
 page.locator('#modeLeitura').click();assert page.locator('#oracleNote').input_value().startswith('Quero experimentar')
 before=page.evaluate("localStorage.getItem('oracle-readings-v2')")
 page.evaluate("() => { window.originalConsult=MestreConsult.consult;MestreConsult.consult=async x=>{const r=await window.originalConsult(x);return new Promise(resolve=>window.releaseConsult=()=>resolve(r));}; }")
 page.locator('#modeSintese').click();page.locator('#genBtn').click();page.wait_for_function('!!window.releaseConsult')
 page.locator('#modeLeitura').click();page.evaluate('window.releaseConsult()');page.wait_for_timeout(100)
 assert page.evaluate("localStorage.getItem('oracle-readings-v2')")==before
 page.evaluate('() => { MestreConsult.consult=window.originalConsult; }')
 page.locator('#history [data-id]').first.click();page.locator('[data-act="confirm"]').click();page.wait_for_timeout(200)
 page.reload();assert page.locator('#history .history-row').count()==1
 page.locator('summary').filter(has_text='Perfil natal').click()
 for key,value in [('oracleBirth','1989-03-30'),('oracleTime','12:00'),('oracleOffset','-3'),('oracleLat','-22.9'),('oracleLon','-43.1')]:page.locator('#'+key).fill(value)
 page.locator('#oracleProfile button').click();assert 'Tipo' in page.locator('#oracleCycles').inner_text()
 assert page.evaluate('window.BRGX_ORACLE_CONTEXT()') is None
 page.locator('#oracleConsent').check();assert page.evaluate('window.BRGX_ORACLE_CONTEXT().memorial.ancora')
 for width in [390,768,1440]:
  page.set_viewport_size({'width':width,'height':900});assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
 assert not errors,errors
 page.screenshot(path='/workspace/artifacts/oracle-integrated.png',full_page=True)
 print('PASS: geração, ciclos, modos independentes, reflexão persistente, exclusão persistente, mapa natal/HD, consentimento e 3 larguras')
 b.close()
