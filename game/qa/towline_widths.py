"""Check first story choices while resizing compact touch screens."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/towline'
SIZES=((360,640),(390,844),(420,740),(421,740),(320,568))
READ="""async()=>{
    await document.fonts.ready;
    await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));
    const get=id=>document.getElementById(id), panel=get('inspect-panel');
    const active=[...panel.querySelectorAll('button,select')].filter(el=>el.offsetWidth);
    const problems=active.filter(el=>{
        const {left,top,width,height}=el.getBoundingClientRect();
        const hit=document.elementFromPoint(left+width/2,top+height/2);
        return width<43.98||height<43.98||!el.contains(hit)||
            el.scrollWidth>el.clientWidth+1||el.scrollHeight>el.clientHeight+1;
    }).map(el=>el.id||el.dataset.key);
    const v=get('inspect-view'), hint=get('inspect-hint').getBoundingClientRect();
    return {frame:[v.clientWidth,v.clientHeight],
        problems,overflow:[panel.scrollWidth-panel.clientWidth,panel.scrollHeight-panel.clientHeight],
        hint:hint.height>0 && hint.bottom<=innerHeight,
        choices:active.filter(el=>el.closest('.story-actions')).map(el=>el.innerText),
        pose:scenicFrame.pose.map(v=>+v.toFixed(9)),clue:get('inspect-arrival-text').innerText};
}"""


def visit(browser,url,key):
    from world_scenic_check import observe
    page=browser.new_page(viewport=dict(width=360,height=640),is_mobile=True,
                          has_touch=True,reduced_motion='reduce')
    page.set_default_timeout(13000)
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(url.rstrip('/')+'/?world='+key,wait_until='domcontentloaded')
    tap=lambda button:page.locator('#'+button).tap()
    tap('arda-intro-skip')
    observe(page)
    tap('inspect-lobby')
    page.wait_for_function("()=>window.scenicFrame?.pose && !document.querySelector('#inspect-story').hidden")
    start=page.evaluate('scenicFrame.pose.map(v=>+v.toFixed(9))')
    tap('inspect-story')
    frames=[]
    # A resize can change the final floating point bit of the same yaw.
    for w,h in SIZES:
        page.set_viewport_size(dict(width=w,height=h))
        record=page.evaluate(READ)
        if not frames:
            story={k:record[k] for k in ('clue','pose','choices')}
        for field,value in story.items():
            assert record[field]==value,(key,w,field,record[field],value)
            record.pop(field)
        frames.append(record)
    tap('inspect-story')
    following=page.evaluate(READ)
    assert (following['clue'],following['choices'])!=(story['clue'],story['choices']),key
    tap('inspect-frontline')
    restored=page.evaluate(READ)
    assert restored['pose']==start and not errors
    page.close()
    return dict(**story,frames=frames,next=following['clue'],returnPose=start)


def capture(url,output):
    from playwright.sync_api import sync_playwright
    sectors=json.loads((ROOT/'atlas.json').read_bytes())['sectors']
    output.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in sectors:
            row=visit(browser,url,key)
            print(key,[(f['frame'][1],f['problems']) for f in row['frames']],flush=True)
            (output/(key+'.json')).write_bytes(json.dumps(row,ensure_ascii=False).encode())


def compare(base):
    sectors=json.loads((ROOT/'atlas.json').read_bytes())['sectors']
    rows=[]
    for key in sectors:
        old,new=[json.loads((base/side/(key+'.json')).read_bytes()) for side in ('before','after')]
        a,b=old.pop('frames'),new.pop('frames')
        assert old==new and len(a)==len(b)==len(SIZES)
        assert a[3]==b[3]
        common=sha256(json.dumps(old,sort_keys=True).encode()).hexdigest()
        rows.append(dict(sector=sectors[key]['name'],matchedStory=common,
                         before=a,after=b))
    return rows


def verify(rows):
    assert len(rows)==24 and len({row['matchedStory'] for row in rows})==24
    for i,size in enumerate(SIZES):
        pairs=[(r['before'][i],r['after'][i]) for r in rows]
        changes=[b['frame'][1]-a['frame'][1] for a,b in pairs]
        print(size,min(changes),max(changes),sum(x>0 for x in changes))
        for a,b in pairs:
            assert not b['problems'] and b['overflow']==[0,0] and b['hint'],(size,b)
            if size[0]==421:
                assert a==b


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('before','after','compare','verify'))
    parser.add_argument('--url')
    parser.add_argument('--scratch',type=Path,default=Path('.local-check/towline-widths'))
    args=parser.parse_args()
    path=ROOT/'widths.json'
    if args.action in ('before','after'):
        capture(args.url,args.scratch/args.action)
    elif args.action=='compare':
        rows=compare(args.scratch)
        verify(rows)
        path.write_bytes((json.dumps(rows,ensure_ascii=False,indent=2)+'\n').encode())
    else:
        verify(json.loads(path.read_bytes()))
