"""Check text and tick separation on wrapped touch labels and desktop controls."""
from argparse import ArgumentParser
from base64 import b64decode, b64encode
from io import BytesIO
from pathlib import Path

from PIL import Image
from echofoil_story import DEFAULT, Entrance, SCRATCH, dimensions, order, press, write

CASES={'070-0-2':'Pump','074-1-1':'Lock','078-2-2':'Bleed','071-0-0':'Retry','063-0-0':'Replay',
       '026-1-0':'Check loop','079-1-0':'Watch again','079-1-1':'Watch again','080-0-1':'Watch again',
       '080-1-1':'Watch again','091-1-0':'Check drum','100-1-0':'Right sheet','102-1-1':'Right sheet',
       '110-1-0':'Read seals'}


def measure(row):
    normal,hidden=[Image.open(BytesIO(b64decode(row[key]))).convert('RGB') for key in ('normal','hidden')]
    assert normal.size==hidden.size
    letters=[]
    tick=[]
    for y in range(2,normal.height-2):
        for x in range(2,normal.width-2):
            with_mark=normal.getpixel((x,y))
            plain=hidden.getpixel((x,y))
            if max(plain)>=128:
                letters.append((x,y))
            if max(abs(a-b) for a,b in zip(with_mark,plain))>=64:
                tick.append((x,y))
    assert len(letters)>20 and 5<len(tick)<65
    return dict(ink=len(tick),text=len(letters),space=min(y for x,y in tick)-max(y for x,y in letters)-1,
        distanceSquared=min((x-u)**2+(y-v)**2 for x,y in tick for u,v in letters))


def run(url,folder,css=None):
    from playwright.sync_api import sync_playwright
    folder.mkdir(exist_ok=True,parents=True)
    result={}
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for world,jobs in order().items():
            subset=[j for j in jobs if j['id'] in CASES]
            if not subset:
                continue
            touch=world not in ('cloudbell-conservatory','saffron-tideworks')
            t=Entrance(browser,url,world,folder,'webgl' if touch else 'canvas',touch)
            p=t.page
            if css:
                p.add_style_tag(content=css)
            p.set_viewport_size(dimensions(touch))
            press(p,touch,'inspect-heading')
            for j in subset:
                p.set_viewport_size(dimensions(touch))
                tag=j['id']
                press(p,touch,'inspect-'+j['branch'])
                for text in j['labels'][1:]:
                    control=p.locator('.story-actions').get_by_role('button',name=text,exact=True)
                    if touch:
                        control.tap()
                    else:
                        control.press('Enter')
                if touch:
                    p.set_viewport_size(dict(width=480,height=320))
                    # The browser's native tap overlay can fade between the two captures.
                    p.wait_for_timeout(420)
                button=p.locator('.story-actions').get_by_role('button',name=CASES[tag],exact=True)
                step=button.get_attribute('data-tried')
                assert step
                # Keep foreground colour, font and width identical. Hide only the tick in this page.
                row=result[tag]=dict(label=CASES[tag],step=step,revision=t.revision,width=p.viewport_size['width'])
                row['normal']=b64encode(button.screenshot()).decode()
                mask=p.add_style_tag(content='.story-actions button[data-tried]::after{visibility:hidden!important}')
                row['hidden']=b64encode(button.screenshot()).decode()
                mask.evaluate('el=>el.remove()')
                row['pixels']=measure(row)
                print(tag,CASES[tag],row['pixels'],flush=True)
                press(p,touch,'inspect-frontline')
            t.finish()
    write(folder/'clearance.json',result)
    return result


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url',default=DEFAULT['after'])
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--css')
    args=parser.parse_args()
    run(args.url,args.folder,args.css)
