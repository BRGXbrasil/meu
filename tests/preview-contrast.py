"""Small-label contrast regression checks against the rendered preview."""
from playwright.sync_api import sync_playwright

def luminance(rgb):
    channels = [v / 255 for v in rgb]
    linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in channels]
    return sum(a*b for a,b in zip(linear,[.2126,.7152,.0722]))

def contrast(a,b):
    light,dark=sorted([luminance(a),luminance(b)],reverse=True)
    return (light+.05)/(dark+.05)

with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page()
    page.goto('http://127.0.0.1:3000/standalone/BRGX%20Rotina.html?preview=apple')
    colors=page.evaluate('''() => {
      const selectors=['.filt-pill.active','.day-chip.active .d','.mood-pill.active','.detox-fase.ativa'];
      // Exercise each existing selected state without changing saved app data.
      return selectors.map(sel=>{
        const wrapper=document.createElement('div');
        const classes=sel.split(' ')[0].slice(1).split('.');
        wrapper.classList.add(...classes);
        let text=wrapper;
        if(sel.includes(' .d')){text=document.createElement('span');text.className='d';wrapper.append(text);}
        document.body.append(wrapper);
        const result=[getComputedStyle(text).color,getComputedStyle(wrapper).backgroundColor];wrapper.remove();return [sel,...result];
      }).concat(['good','danger','accent2'].map(name=>{
        const e=document.createElement('span');e.style.color='var(--'+name+')';document.body.append(e);
        const color=getComputedStyle(e).color;e.remove();return [name,color,'rgb(255, 255, 255)'];
      }));
    }''')
    import re
    failures=[]
    for name,fg,bg in colors:
        ratio=contrast([int(v) for v in re.findall(r'\d+',fg)[:3]],[int(v) for v in re.findall(r'\d+',bg)[:3]])
        print(name,round(ratio,2),flush=True)
        if ratio<4.5: failures.append(name)
    assert not failures, 'Small text below 4.5:1: '+str(failures)
    b.close()
