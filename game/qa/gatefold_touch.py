"""Inspect the actual lobby entry, journal and route return for every sector."""
from argparse import ArgumentParser
from pathlib import Path
from wayfinder_posts import (Journal,SECTORS,SIZES,STAGES,PRIORITY,EXAMPLES,
                             manifest,probe,rotate,same_camera,slug,sync_playwright,write)

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/gatefold/touch'
SCRATCH=Path('.local-check/gatefold-touch')
WIDE=(568,320)
PORTS=[WIDE,(320,568),*SIZES[2:],(512,320)]
BOXES="""([top,right,bottom,left])=>{
    const by=id=>document.getElementById(id),panel=by('inspect-panel');
    const boxes=[...panel.querySelectorAll('button,select')].filter(b=>b.offsetWidth&&!b.closest('#journal-places,#journal-pins'));
    const box=b=>b.getBoundingClientRect(), key=b=>b.id||b.dataset.key, cut=b=>{
        const r=box(b);
        return Math.min(r.left-left,r.top-top,innerWidth-right-r.right,innerHeight-bottom-r.bottom)<-.5;
    };
    const overlaps=[];
    boxes.forEach((b,i)=>{
        const r=box(b);
        for(const other of boxes.slice(i+1)){
            const s=box(other),w=Math.min(r.right,s.right)-Math.max(r.left,s.left),
                  h=Math.min(r.bottom,s.bottom)-Math.max(r.top,s.top);
            if(w>.5&&h>.5) overlaps.push([key(b),key(other),w,h]);
        }
    });
    const visible=e=>{
        const range=document.createRange();range.selectNodeContents(e);
        const lines=[...range.getClientRects()];
        return lines.length>0&&lines.every(r=>r.top>=top-.5&&r.left>=left-.5&&r.bottom<=innerHeight-bottom+.5&&
            r.right<=innerWidth-right+.5&&e.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)));
    };
    const sign=by('inspect-brief'),name=sign.querySelector('strong'),words=sign.querySelector('span'),
          art=sign.querySelector('svg'),bounds=box(art);
    const crew=bounds.width?{name:name.textContent,words:words.textContent,
         art:[...art.querySelectorAll('path')].map(p=>p.getAttribute('d')),
         visible:visible(name)&&visible(words)&&!cut(art)&&art.contains(document.elementFromPoint(
            bounds.x+bounds.width/2,bounds.y+bounds.height/2))}:null;
    return {overlaps,unsafe:[...boxes,by('inspect-view')].filter(cut).map(key),crew,
        titleVisible:crew?crew.visible:visible(by('inspect-title')),safeHint:visible(by('inspect-hint'))};
}"""


def inspect(t,label,photo=None,insets=(0,0,0,0)):
    item=probe(t,label,photo)
    item.update(t.page.evaluate(BOXES,list(insets)))
    t.rows[-1].update(item)
    return item


def run(browser,url,key,folder,mode):
    t=Journal(browser,url,key,folder,mode,size=WIDE)
    base=slug(t.name)
    start=None
    for journal in (False,True):
        state='open' if journal else 'closed'
        if journal:
            t.tap('journal-toggle')
        for size in PORTS:
            rotate(t,size)
            shot=base+'.jpg' if not journal and size==WIDE else None
            if base in EXAMPLES and (journal and size==WIDE or size[0]==320):
                shot=f'{base}-{state}-{size[0]}.jpg'
            item=inspect(t,state,shot)
            if start is None:
                start=item
            assert bool(item['filter'])==journal
            assert same_camera(start['pose'],item['pose'])
        rotate(t,WIDE)
        t.settle()
    t.tap('journal-toggle')
    t.tap('inspect-magnify')
    zoom=inspect(t,'zoom')
    assert same_camera(zoom['pose'],dict(start['pose'],zoom=True))
    t.tap('inspect-magnify')
    for step in ('near','crossing','far','return'):
        t.tap('inspect-frontline')
        view=inspect(t,step)
    assert same_camera(view['pose'],start['pose'])
    data=t.finish()
    write(folder/(base+'.json'),data)
    print(base,start['frame'],start['overflow'],start['tapMiss'],start['overlaps'],flush=True)


def args_for(description):
    p=ArgumentParser(description=description)
    p.add_argument('side',choices=STAGES)
    p.add_argument('--url')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    p.add_argument('--sectors',nargs='+',choices=SECTORS)
    p.add_argument('--mode',choices=('webgl','canvas'),default='webgl')
    p.add_argument('--batch',type=int,choices=(0,1,2))
    p.add_argument('--resume',action='store_true')
    args=p.parse_args()
    args.url=args.url or ('http://127.0.0.1:5081' if args.side=='before' else 'http://127.0.0.1:7310')
    return args


if __name__=='__main__':
    args=args_for(__doc__)
    folder=args.folder/args.side/args.mode
    folder.mkdir(exist_ok=True,parents=True)
    keys=args.sectors or [*PRIORITY,*(k for k in SECTORS if k not in PRIORITY)]
    if args.batch is not None:
        keys=keys[args.batch::3]
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in keys:
            if args.resume and (folder/(slug(SECTORS[key]['name'])+'.json')).exists():
                continue
            run(browser,args.url,key,folder,args.mode)
