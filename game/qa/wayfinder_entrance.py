"""Measure entrance controls after returning home. Try a CSS change inside the test page only."""
from argparse import ArgumentParser
from pathlib import Path
from playwright.sync_api import sync_playwright
from wayfinder_cover import Route, SECTORS, write, digest

WEB=Path(__file__).resolve().parents[1]/'work/full-game/PrismYard.Server/wwwroot'


def preview():
    css=(WEB/'yard.css').read_text(encoding='utf8')
    rule=css[css.index('/* Keep the controls beside'):].split('@media (pointer: coarse) and (orientation: portrait)')[0]
    rule=rule.replace(':has(#inspect-district:not([hidden])):has(#inspect-reverse[hidden])','[data-entrance]')
    return rule+"""
    @media (pointer:coarse) and (orientation:landscape) and (min-width:560px) and (min-height:310px) and (max-height:440px) {
      #inspect-panel[open][data-entrance]:not(.expanded-view):has(#station-walk[hidden]):has(#field-journal[hidden]) {
        width:100%; max-width:100%; height:100dvh; max-height:100dvh;
        padding:5px; margin:0;
        & .inspect-toolbar button {
          min-width:44px; min-height:44px; max-width:none; padding:2px;
          font-size:12px; line-height:1.12; white-space:normal; overflow-wrap:anywhere;
        }
        & .story-actions { grid-column:span 4; gap:3px; }
        & .story-actions button { flex:1; }
        & .story-actions:has(button:not([hidden]) ~ button:not([hidden])) { grid-column:1 / -1; }
        & #journal-toggle { flex-direction:column; gap:0; justify-content:center; }
        & #inspect-touch { margin-top:3px; }
        & #inspect-hint { margin-top:2px; line-height:1.2; }
      }
    }"""


def capture(browser,url,folder,key):
    t=Route(browser,url,key,folder,'webgl')
    first=t.record('arrival',568)
    t.press('frontline','frontline','frontline','frontline')
    before=t.record('return')
    assert first['pose']==before['pose'] and first['controls']==before['controls']
    def picture(stage):
        if key in ('harbor','montreal','opal-viaduct'):
            path=folder/(t.key+'-'+stage+'.jpg')
            t.page.screenshot(path=path,quality=88)
            return {path.name:digest(path)}
        return {}
    photos=picture('live')
    t.page.add_style_tag(content=preview())
    trial=t.record('trial')
    assert trial['pose']==before['pose'] and trial['controls']==before['controls']
    photos.update(picture('trial'))
    t.finish()
    return dict(name=SECTORS[key]['name'],revision=t.revision,photos=photos,states=t.rows)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url',default='http://127.0.0.1:5081')
    parser.add_argument('--folder',type=Path,default=Path('.local-check/wayfinder-entrance'))
    args=parser.parse_args()
    args.folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        rows={key:capture(browser,args.url,args.folder,key) for key in SECTORS}
    write(args.folder/'survey.json',rows)
    for state in ['arrival','return','trial']:
        views=[r['states'][state] for r in rows.values()]
        print(state,len(views),'hints',sum(r['hint'] for r in views),'overflow',sum(any(r['overflow']) for r in views))
        print({k:sum(bool(r[k]) for r in views) for k in ('cut','missed','small','clipped','overlap')})


if __name__=='__main__':
    main()
