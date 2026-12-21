"""Supplement the two primary inset runs with Frostwheel's long Market wheel clue."""
from pathlib import Path
import gzip
import json
from argparse import ArgumentParser
from ripcord_layout import ROOT,PORTRAIT,setup,STYLES,write,read,fit,same_pose

CSS="""@media (pointer:coarse) and (orientation:portrait) and (max-width:360px) and (max-height:650px){
 #inspect-panel[open]:has(#inspect-platform:not([hidden])):has(#field-journal:not([hidden])){
   & #inspect-arrival { padding-left:4px; gap:4px }
   & #inspect-arrival-text { line-height:1.16 }
   & #inspect-hint { margin-top:0; line-height:1.16 }
   & #field-journal { margin-bottom:0 }
 }
}"""


def run(url,dest,trial):
    import ripcord_layout as layout
    from playwright.sync_api import sync_playwright
    def start(*args):
        page,press,data=setup(*args)
        if trial:
            page.add_style_tag(content=CSS)
        return page,press,data
    layout.setup=start
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for size in PORTRAIT:
            data=layout.pocket(browser,url,dest,'montreal',size)
            print(size,max(v['overflow']for v in data['rows']))
            write(dest/f'montreal-{size[0]}.json',data)


def check(data):
    for width,height in PORTRAIT:
        a,b,c=[data[tag][str(width)]for tag in ('before','after','trial')]
        assert a['style']==STYLES['before'] and b['style']==c['style']==STYLES['after']
        assert a['revision']==b['revision']==c['revision']
        for x,y,z in zip(a['rows'],b['rows'],c['rows'],strict=True):
            assert x['step']==y['step']==z['step'] and x['text']==y['text']==z['text']
            assert same_pose(x,y) and same_pose(y,z)
            assert x['buttons']==y['buttons']==z['buttons']
            assert y['controlInset']>=0 and y['allMin']>=44 and not y['clipped']
            fit(z,True)
    for tag,sizes in data.items():
        rows=[r for d in sizes.values()for r in d['rows']]
        assert len(rows)==68
        print(tag,[(r['step'],r['overflow'])for r in rows if r['overflow']])


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('action',help='verify, seal, or recording URL')
    parser.add_argument('folder',type=Path,nargs='?')
    parser.add_argument('--trial',action='store_true')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    path=ROOT/'market.json.gz'
    if args.action=='seal':
        data={tag:{str(w):read(args.folder/tag/f'montreal-{w}.json')for w,h in PORTRAIT}
              for tag in ('before','after','trial')}
        check(data)
        path.write_bytes(gzip.compress(json.dumps(data,sort_keys=True).encode(),mtime=0))
    elif args.action=='verify':
        check(json.loads(gzip.decompress(path.read_bytes())))
    else:
        args.folder.mkdir(parents=True,exist_ok=True)
        run(args.action,args.folder,args.trial)
