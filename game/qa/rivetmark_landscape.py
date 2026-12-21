"""In-page study of the touch layout at ordinary outpost signs."""
from pathlib import Path
from hashlib import sha256
from argparse import ArgumentParser
import json

import rivetmark_layout as outpost

ROOT=outpost.ROOT.parent/'landscape'
SIZES=((844,390),(915,412),(740,360),(320,568))
CSS="""@media (pointer: coarse) and (orientation: landscape) and (min-width: 700px) and (max-height: 440px) {
  #inspect-panel[open].expanded-view:has(#inspect-platform:not([hidden])) #inspect-postcard {
    min-height: 44px;
  }
  #inspect-panel[open]:not(.expanded-view):has(#inspect-platform:not([hidden])) {
    padding: 7px;
    & .inspect-toolbar { gap: 4px 6px; margin-bottom: 5px; justify-content: flex-start; }
    & .inspect-toolbar button { min-width: 44px; min-height: 44px; padding-inline: 8px; }
    & .inspect-destination { flex: 1 0 100%; flex-wrap: nowrap; gap: 8px; }
    & #inspect-title { font-size: 18px; line-height: 1.15; flex: 0 1 25%; }
    & #inspect-arrival { flex: 1; max-width: none; }
    & #inspect-touch, & #inspect-hint { margin-top: 4px; }
    &:has(#field-journal:not([hidden])):not(:has(#journal-status:not(:empty),#postcard-status:not(:empty))) {
      display: grid; grid-template-columns: 45% 1fr; column-gap: 8px;
      grid-template-rows: auto minmax(64px,1fr) auto auto;
      & .inspect-toolbar, & #inspect-touch, & #inspect-hint { grid-column: 1/-1; }
      & #field-journal { margin: 0; max-height: none; min-width: 0; padding: 6px; }
      & #journal-filter, & #field-journal button { min-height: 44px; min-width: 44px; }
      & #journal-status:empty, & #postcard-status:empty { display: none; }
      & .inspection-frame { grid-area: 2 / 2; height: 100%; }
    }
  }
}"""
READ="""()=>{
 const get=id=>document.querySelector('#'+id),panel=get('inspect-panel'),journal=get('field-journal');
 const rect=el=>{let b=el.getBoundingClientRect(); return [b.x,b.y,b.width,b.height,innerWidth-b.right,innerHeight-b.bottom]};
 const controls=[...panel.querySelectorAll('button,select')].filter(e=>e.getClientRects().length&&!journal.contains(e));
 const clue=get('inspect-arrival-text');
 return {clue:rect(clue),size:parseFloat(getComputedStyle(clue).fontSize),text:clue.innerText,
         controls:Object.fromEntries(controls.map(b=>[b.id||b.dataset.key,rect(b)])),
         journal:journal.hidden?null:rect(journal),inside:journal.hidden?null:journal.scrollHeight-journal.clientHeight,
         across:journal.hidden?null:journal.scrollWidth-journal.clientWidth};
}"""


def scroll_test(page):
    # Test the inner list independently of the outer dialog. Use the
    # actual select control, then restore All places before continuing.
    touch=page.context.new_cdp_session(page)
    rect=page.locator('#field-journal').bounding_box()
    x=rect['x']+rect['width']*.6
    y=rect['y']+rect['height']-10
    for i in range(7):
        phase='touchStart'if i==0 else 'touchMove'
        touch.send('Input.dispatchTouchEvent',dict(type=phase,touchPoints=[dict(x=x,y=y-i*10)]))
        page.wait_for_timeout(30)
    page.wait_for_timeout(200)
    touch.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
    page.wait_for_timeout(100)
    moved=page.evaluate("""()=>{
      const list=document.querySelector('#field-journal'),root=document.querySelector('#inspect-panel');
      const result={journal:list.scrollTop,panel:root.scrollTop};
      list.scrollTop=0;
      return result;
    }""")
    records=[]
    for value in ('all','walks','landmarks','all'):
        page.locator('#journal-filter').select_option(value)
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        records.append(page.evaluate("""()=>{
            const list=document.querySelector('#field-journal'),root=document.querySelector('#inspect-panel');
            const outer=root.scrollTop;
            const targets=[...list.querySelectorAll('button,select,input')].filter(el=>el.getClientRects().length);
            const target=Math.min(...targets.map(el=>{
              const rect=el.getBoundingClientRect();return Math.min(rect.width,rect.height)
            }));
            list.scrollTop=0;
            const start=list.scrollTop;
            list.scrollTop=list.scrollHeight;
            const end=list.scrollTop;
            list.scrollTop=0;
            return {filter:document.querySelector('#journal-filter').value,
                count:targets.length,target,start,end,restored:list.scrollTop,outer,
                outerAfter:root.scrollTop,overflow:root.scrollHeight-root.clientHeight,
                widthOverflow:list.scrollWidth-list.clientWidth,range:list.scrollHeight-list.clientHeight};
        }"""))
    return dict(swipe=moved,checks=records)


def capture(browser,url,size,folder,trial):
    page,press,data=outpost.setup(browser,url,outpost.WORLD,(min(844,size[0]),size[1]))
    page.set_viewport_size(dict(width=size[0],height=size[1]))
    data['size']=size
    assert page.evaluate("matchMedia('(pointer: coarse)').matches")
    if trial:
        page.add_style_tag(content=CSS)
    for i in range(3):
        press('inspect-frontline')
    for name,action in [('crew','crew'),('zoom','magnify'),('expand','expand'),('restore','expand'),
                        ('normal','magnify'),('journal','journal-toggle'),('back','journal-toggle'),
                        ('lamp','platform'),('lampJournal','journal-toggle'),('lampBack','journal-toggle'),
                        ('return','platform')]:
        press(action if action=='journal-toggle'else 'inspect-'+action)
        row=outpost.sample(page,data,name)
        row.update(page.evaluate(READ))
        if trial and name=='journal' and size[0]!=320:
            row['scrollTest']=scroll_test(page)
        if name in ('crew','journal','lamp') and size[0]!=320:
            key='trial'if trial else 'before'
            row['photo']=f'{key}-{size[0]}-{name}.jpg'
            row['sha256']=sha256(page.screenshot(path=folder/row['photo'],quality=92)).hexdigest()
    assert not data['errors']
    page.close()
    return data


def collect(url,folder,stages=('before','trial'),sizes=SIZES):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as b:
        for size in sizes:
            for key in stages:
                result=capture(b,url,size,folder,key=='trial')
                outpost.write(folder/f'{key}-{size[0]}.json',result)
                print(size,key,[(r['step'],r['overflow'],r['canvas'][3])for r in result['rows'] if r['step'] in ('crew','journal','lamp','lampJournal')],flush=True)


def postcards(url,folder):
    from playwright.sync_api import sync_playwright
    from place_postcard_check import install_postcard_observer,download
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        for w,h in SIZES[:-1]:
            for stage in ('before','trial'):
                prefix=folder/f'{stage}-{w}-card'
                page,press,data=outpost.setup(browser,url,outpost.WORLD,(min(844,w),h))
                page.set_viewport_size(dict(width=w,height=h))
                if stage=='trial':
                    page.add_style_tag(content=CSS)
                install_postcard_observer(page)
                for action in ('frontline','frontline','frontline','crew','magnify','expand'):
                    press('inspect-'+action)
                state=outpost.sample(page,data,'expand')
                assert state['expanded'] and state['pose']['zoom']
                card=download(page,outpost.WORLD,'Reed cuttings',prefix.with_suffix('.png'),
                              trigger=lambda:press('inspect-postcard'))
                assert card['frame']==state['pixels']
                assert not data['errors']
                page.close()
                outpost.write(prefix.with_suffix('.json'),card)
                print(w,stage,card['frame'],flush=True)


STEPS=('crew','zoom','expand','restore','normal','journal','back','lamp','lampJournal','lampBack','return')


def compare(before,trial):
    a,b=(outpost.by_step(run)for run in (before,trial))
    assert list(a)==list(b)==list(STEPS)
    assert before['size']==trial['size']
    assert before['style']==trial['style'] and before['revision']==trial['revision']
    w,h=before['size']
    for step in STEPS:
        s,t=a[step],b[step]
        assert outpost.same_pose(s,t)
        assert s['text']==t['text'] and s['size']==t['size']==14
        assert s['expanded']==t['expanded']==(step=='expand')
        assert s['pose']['zoom']==(step in ('zoom','expand','restore'))
        assert s['controls'].keys()==t['controls'].keys()
        assert t['horizontal']==0 and t['overflow']==0
        if w==320:
            for field in ('controls','clue','canvas','journal','overflow','hint'):
                assert s[field]==t[field]
            continue
        assert min(t['canvas'])>=0 and t['canvas'][3]>=64
        if step!='expand':
            assert min(t['clue'])>=0 and min(t['hint'])>=0
        for name,rect in t['controls'].items():
            assert min(rect)>=0 and min(rect[2:4])>=44,(w,step,name,rect)
        if step in ('journal','lampJournal'):
            assert t['across']==0 and t['inside']>0 and min(t['journal'])>=0
            assert t['journal'][0]+t['journal'][2]<=t['canvas'][0]
            assert abs(t['journal'][1]-t['canvas'][1])<.01
        if step=='journal':
            swipe=t['scrollTest']['swipe']
            assert swipe['panel']==0 and swipe['journal']>0
            tests=t['scrollTest']['checks']
            assert [r['filter']for r in tests]==['all','walks','landmarks','all']
            for r in tests:
                assert r['start']==r['restored']==r['outer']==r['outerAfter']==0
                assert r['overflow']==r['widthOverflow']==0
                assert r['range']>0 and abs(r['end']-r['range'])<=1
                assert r['target']>=44,(w,r)
    for row in (a,b):
        for start,end in (('crew','normal'),('zoom','restore'),('normal','back'),('lamp','lampBack'),('crew','return')):
            assert outpost.same_pose(row[start],row[end])
            assert row[start]['canvas'][2:4]==row[end]['canvas'][2:4]
    return dict(size=before['size'],visits=len(a),
                crew=[a['crew']['overflow'],b['crew']['overflow']],
                lamp=[a['lamp']['overflow'],b['lamp']['overflow']],
                journal=[a['journal']['overflow'],b['journal']['overflow']],
                lampJournal=[a['lampJournal']['overflow'],b['lampJournal']['overflow']],
                height=b['crew']['canvas'][3],journalHeight=b['journal']['canvas'][3],
                postcardHeight=[a['expand']['controls']['inspect-postcard'][3],b['expand']['controls']['inspect-postcard'][3]])


def verify():
    from PIL import Image
    report=outpost.read(ROOT/'report.json')
    assert report['css']==CSS and report['digest']==sha256(CSS.encode()).hexdigest()
    pictures=set()
    for pair,size in zip(report['pairs'],SIZES,strict=True):
        assert pair['result']==compare(pair['before'],pair['trial'])
        assert tuple(pair['result']['size'])==size
        if size[0]!=320:
            before,after=pair['postcards']
            assert before==after and after['caption']=='Reed cuttings' and after['exactFrame']
            assert after['frame']==pair['trial']['rows'][2]['pixels']
            path=ROOT/after['file']
            assert sha256(path.read_bytes()).hexdigest()==after['sha256']
            with Image.open(path)as im:
                assert im.format=='PNG' and im.width==after['frame'][0] and im.height>after['frame'][1]
                im.verify()
        for stage in ('before','trial'):
            for row in pair[stage]['rows']:
                if 'photo' in row:
                    path=ROOT/row['photo']
                    assert sha256(path.read_bytes()).hexdigest()==row['sha256']
                    with Image.open(path)as image:
                        assert image.size==size
                        image.verify()
                    pictures.add(row['photo'])
    assert len(pictures)==18
    print('Verified 44 layout pairs, 18 photos and 6 matching expanded postcard downloads.')


def seal(folder):
    pairs=[]
    ROOT.mkdir(exist_ok=True,parents=True)
    for w,h in SIZES:
        old,trial=[outpost.read(folder/f'{key}-{w}.json')for key in ('before','trial')]
        result=compare(old,trial)
        cards=[]
        if w!=320:
            dest=f'expanded-{w}.png'
            for key in ('before','trial'):
                card=outpost.read(folder/f'{key}-{w}-card.json')
                raw=(folder/card['file']).read_bytes()
                assert sha256(raw).hexdigest()==card['sha256']
                if cards:
                    assert (ROOT/dest).read_bytes()==raw
                else:
                    (ROOT/dest).write_bytes(raw)
                cards.append(dict(card,file=dest))
        pairs.append(dict(result=result,before=old,trial=trial,postcards=cards))
        for row in old['rows']+trial['rows']:
            if 'photo' in row:
                (ROOT/row['photo']).write_bytes((folder/row['photo']).read_bytes())
    outpost.write(ROOT/'report.json',dict(css=CSS,digest=sha256(CSS.encode()).hexdigest(),pairs=pairs))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify'))
    parser.add_argument('--url')
    parser.add_argument('--scratch',type=Path)
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    if args.action=='capture':
        collect(args.url,args.scratch)
        postcards(args.url,args.scratch)
    elif args.action=='seal':
        seal(args.scratch)
        verify()
    else:
        verify()
