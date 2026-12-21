"""Compare the offline touch replay to the archived South entrance samples."""
from pathlib import Path
import gzip
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/presswell/ink'


def samples():
    records=json.loads(gzip.decompress((ROOT/'samples.json.gz').read_bytes()))
    cases={}
    for side in ('before','after'):
        for device in records[side]:
            for row in device['trials']:
                if row['face']!='South':
                    continue
                mode='full' if row['expanded'] else 'tray'
                key=f"{device['size'][0]}-{mode}-{row['zoom']}"
                taps=[t for t in row['taps'] if t['slot']==1]
                view=taps[0]['view']
                x,y=view['wells'][1]
                assert len(taps)==3 and all(t['view']['wells']==view['wells'] for t in taps)
                cases.setdefault(key,{})[side]=dict(
                    x=round(x,3),y=round(y,3),w=view['width'],h=view['height'],pitch=round(view['pitch'],3),
                    inks={str(t['dx']):t['ink'] for t in taps})
    assert len(cases)==16
    return cases


TEST="""async () => {
    const totals={before:0,after:0};
    for(const [key,trial] of Object.entries(shots)){
        key.split('-').forEach((entry,i)=>{menus[i].value=entry});
        menus[0].dispatchEvent(new Event('change'));
        for(const button of buttons){
            button.click();
            const cards=document.querySelectorAll('article');
            for (const [i,side] of ['before','after'].entries()){
                const card=cards[i],v=trial[side],img=card.querySelector('img');
                await img.decode();
                if(img.naturalWidth!==v.w||img.naturalHeight!==v.h||
                   !img.src.endsWith(side+'-'+key+'.jpg'))throw Error(key);
                const box=img.getBoundingClientRect(),pin=card.querySelector('i').getBoundingClientRect();
                const x=(pin.x+pin.width/2-box.x)*v.w/box.width;
                const y=(pin.y+pin.height/2-box.y)*v.h/box.height;
                if(Math.abs(x-v.x-Number(button.value))>.1||Math.abs(y-v.y)>.1)throw Error('Pin '+key);
                const result=card.querySelector('output').textContent;
                if(result!==names[v.inks[button.value]])throw Error('Ink '+key);
                if(result==='Կարմիր')totals[side]++;
            }
            if(document.documentElement.scrollWidth>innerWidth)throw Error('Overflow '+key);
        }
    }
    return totals;
}"""


if __name__=='__main__':
    expected=samples()
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for width in (320,568,1120):
            page=browser.new_page(viewport=dict(width=width,height=800))
            page.goto((ROOT/'taps.html').as_uri())
            assert page.evaluate('shots')==expected
            totals=page.evaluate(TEST)
            assert totals==dict(before=36,after=48)
            print(width,totals)
            page.close()
