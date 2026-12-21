"""Try the six Opal Viaduct story views in an isolated, disposable page."""
from argparse import ArgumentParser
from pathlib import Path
from playwright.sync_api import sync_playwright
from gatefold_story import Entrance, write, digest


def layout():
    selector='#inspect-panel[open]:not(.expanded-view):not([data-entrance]):has(#inspect-district[hidden]):has(#station-walk[hidden]):has(#field-journal[hidden]):has(.story-actions button:not([hidden]))'
    web=Path(__file__).resolve().parents[1]/'work/full-game/PrismYard.Server/wwwroot'
    css=(web/'yard.css').read_text(encoding='utf8')
    start=css.index('/* Keep controls beside')
    end=css.index('@media (pointer: coarse) and (orientation: portrait)',start)
    grid=css[start:end]
    original=next(line for line in grid.splitlines() if '#inspect-panel[open]' in line)
    grid=grid.replace("#inspect-frontline,#inspect-district) { grid-column: span 4;",
                      "#inspect-frontline,#inspect-district) { grid-column: span 6;")
    return grid.replace(original,'  '+selector+' {')+selector+""" {
      margin:0; padding:5px; width:100%; max-width:100%; height:100dvh; max-height:100dvh;
      & .inspect-toolbar button { min-height:44px; min-width:44px; max-width:none; padding:2px;
        font-size:12px; line-height:1.1; white-space:normal; overflow-wrap:anywhere; }
      & .story-actions { grid-column:1 / -1; gap:3px; }
      & .story-actions button { flex:1; }
      & #journal-toggle { flex-direction:column; justify-content:center; gap:0; }
      & #inspect-touch { margin-top:3px; }
      & #inspect-hint { margin-top:2px; line-height:1.2; }
    }"""


def same(a,b):
    assert dict(a,yaw=b['yaw'])==b and abs(a['yaw']-b['yaw'])<1e-10,(a,b)


def trial(browser,url,folder):
    t=Entrance(browser,url,'opal-viaduct',folder,'webgl',True)
    start=t.snap('entry',(568,320))
    t.press('heading','magnify')
    t.snap('saved')
    photos={}
    for name in start['branches']:
        for step in ('first','next'):
            t.press(name if step=='first' else 'story')
            for state in ('live','trial'):
                if state=='trial':
                    style=t.page.add_style_tag(content=layout())
                label='-'.join((name,step,state))
                row=t.snap(label)
                if step=='first':
                    file=folder/(label+'.jpg')
                    t.page.screenshot(path=file,quality=86)
                    photos[file.name]=digest(file)
                print(label,row['overflow'],row['missed'],row['clipped'],row['small'],row['overlap'],row['hint'])
                if state=='trial':
                    style.evaluate('e=>e.remove()')
                    before=t.rows[name+'-'+step+'-live']
                    same(row['pose'],before['pose'])
                    assert row['clue']==before['clue'] and row['hint'] and row['readable']
                    assert not any(row['overflow']) and not any(row[k] for k in ('missed','clipped','small','overlap'))
        t.press('frontline')
        same(t.snap(name+'-return')['pose'],t.rows['saved']['pose'])
    t.finish()
    write(folder/'opal.json',dict(rows=t.rows,photos=photos))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    parser.add_argument('--folder',type=Path,default=Path('.local-check/gatefold-opal'))
    args=parser.parse_args()
    args.folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        trial(browser,args.url,args.folder)
