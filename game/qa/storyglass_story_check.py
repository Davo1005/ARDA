"""Archive and verify Storyglass public controls and both 1× photo lists."""
import argparse
import gzip
import json
import math
from collections import Counter
from pathlib import Path

from storyglass_story import LAYOUTS, ROOT, SCRATCH, SECTORS, STAGES, digest, run_world, slug
from storyglass_story_album import NAMES, gallery, pictures
from storyglass_story_keys import KEYS
from storyglass_story_patch import PROBES
from wayfinder_cover_check import fits, match, metrics
from waystitch_story import read, write

HEADINGS={'salt-archive':math.pi/2,'reedline-conservatory':math.atan2(-10,-4)}
CONTROL_FIELDS=('branches','title','controls','entrance','clue','help','journal','returnLabel',
                'size','renderer','focus')


def compare(a,b):
    """A lens preset can change eye height or crouch while retaining the same spot."""
    p,q=a['pose'],b['pose']
    assert a['clue']==b['clue'] and a['branches']==b['branches']
    assert p['x']==q['x'] and p['z']==q['z'] and abs(p['yaw']-q['yaw'])<1e-10
    if p['zoom']==q['zoom']:
        match(a,b)


def check_run(data,layout,after):
    rows=data['rows']
    touch=LAYOUTS[layout][1]
    assert rows['saved']['pose']==dict(rows['entry']['pose'],yaw=0)
    assert rows['entry']['branches']
    if data['world']=='opal-viaduct':
        assert rows['entry']['branches']==dict(story='Find the kite',thread='Fly signal',hall='Light span')
    for step,x in rows.items():
        assert x['size']==([568,320] if touch else [1120,720])
        assert x['renderer']==LAYOUTS[layout][0] and not x['journal'] and not x['keyboard']
        if step.endswith('-back'):
            match(rows['saved'],x)
            assert x['entrance'] and x['controls']==rows['entry']['controls']
        if not x['entrance']:
            assert x['clue'] and x['readable']
        if after or not touch or x['entrance']:
            fits(x,touch)
            assert {'inspect-magnify','inspect-expand','inspect-postcard','inspect-frontline'}<=set(x['controls'])
            if touch:
                assert {'ArrowUp','ArrowDown','ArrowLeft','ArrowRight','inspect-pace'}<=set(x['controls'])
    choices=0
    for branch in rows['entry']['branches']:
        for n in (1,2):
            tag=f'{branch}-{n}'
            x,y=rows[tag],rows[tag+'-two']
            assert not x['entrance'] and not x['pose']['zoom'] and y['pose']['zoom']
            compare(x,y)
        first=rows[branch+'-1']
        for button in first['branches']:
            if button=='story':
                result=rows[branch+'-2']
                home=rows[branch+'-back']
            else:
                key=branch+'-'+button
                match(first,rows[key+'-start'])
                result=rows[key+'-result']
                home=rows[key+'-back']
            assert first['clue']!=result['clue'] and home['branches']==rows['entry']['branches']
            choices+=1
    return choices


def keyboard(rows,reference):
    assert rows['north']['pose']==dict(rows['entry']['pose'],yaw=0)
    for n,target in enumerate(('thread-2','thread-story-other-result','thread-story-third-result'),1):
        group={k.split('-',1)[1]:x for k,x in rows.items() if k.startswith(str(n)+'-')}
        assert all(x['focus']=='inspect-view' and x['renderer']=='canvas' for x in group.values())
        original=group['opening']
        assert '1–3' in original['clue'] and group['full']['frame'][0]>original['frame'][0]
        match(original,group['full'])
        match(original,group['reset'])
        match(original,group['normal'])
        assert group['zoom']['pose']['zoom']!=original['pose']['zoom']
        compare(group['full'],group['zoom'])
        compare(group['choice'],reference[target])
        match(group['return'],rows['north'])
        for label in ('opening','normal','choice','return'):
            fits(group[label],False)


def extras(data,after):
    for key,info in pictures(data['touch']):
        index=info.get('choiceIndex')
        if index is None:
            continue
        branch=info['branch']
        main=data['touch'][key]['rows']
        first=main[branch+'-1']
        button=list(first['branches'])[index]
        rows=data['alternate'][key]['rows']
        tag=branch+'-2-alt'+str(index)
        match(first,rows[tag+'-opening'])
        compare(main[branch+'-'+button+'-result'],rows[tag])
        match(main['saved'],rows[tag+'-back'])
        if after:
            for suffix in ('-opening','','-back'):
                fits(rows[tag+suffix])
    for key,raw in data['keys'].items():
        keyboard(raw['rows'],data['desktop'][key]['rows'])


def stage_checks(data,after):
    scores={}
    for layout in LAYOUTS:
        primary=set()
        count=Counter()
        for key,raw in data[layout].items():
            count['choices']+=check_run(raw,layout,after)
            count.update(raw['rows']['entry']['branches'].keys())
            for step,row in raw['rows'].items():
                match(row,data['touch'][key]['rows'][step])
                assert row['branches']==data['touch'][key]['rows'][step]['branches']
                if step.endswith(('-1','-2')):
                    primary.add((key,step))
        assert count==dict(choices=66,story=24,thread=10,hall=1) and len(primary)==70
        scores[layout]={}
        for label,tags in (('one',('-1','-2')),('two',('-two',)),('alternate',('-result',)),('home',('-back',))):
            frames=[r for run in data[layout].values() for k,r in run['rows'].items() if k.endswith(tags)]
            scores[layout][label]=metrics(frames)
    extras(data,after)
    scores['alternatePhotos']=metrics([r for run in data['alternate'].values() for r in run['rows'].values()
                                       if 'photo' in r])
    scores['digitKeys']=3*len(data['keys'])
    return scores


def patch(data):
    proof=data['proof']
    assert proof['client.js'][0]==proof['client.js'][1]
    assert proof['assets/lobby-look/landmark-poses.js'][0]==proof['assets/lobby-look/landmark-poses.js'][1]
    assert proof['yard.css'][0]!=proof['yard.css'][1]
    changes='\n'.join(proof['changes'])
    assert ':has(#field-journal:not([hidden]))' in changes and '#field-journal:has(#journal-latest' in changes
    count=0
    for key in PROBES:
        base=data['after']['touch'][key]
        repeat=data['recheck'][key]
        assert base['revision']==repeat['revision'] and base['rows'].keys()==repeat['rows'].keys()
        for step,row in repeat['rows'].items():
            # Live animation phases differ. Compare the public scene and every layout measurement.
            assert dict(row,photo=None)==dict(base['rows'][step],photo=None)
            count+=1
    assert count==42
    return count


def verify_report(data,out,source=None):
    scores={side:stage_checks(data[side],side=='after') for side in STAGES}
    for layout,records in data['before'].items():
        for key,raw in records.items():
            after=data['after'][layout][key]
            assert raw['world']==after['world']==NAMES[key]
            assert raw['revision']==after['revision'] and raw['rows'].keys()==after['rows'].keys()
            for label,x in raw['rows'].items():
                y=after['rows'][label]
                if label=='entry' and key in HEADINGS:
                    assert abs(y['pose']['yaw']-HEADINGS[key])<1e-10
                    assert dict(x['pose'],yaw=y['pose']['yaw'])==y['pose']
                else:
                    match(x,y)
                for field in CONTROL_FIELDS:
                    assert x[field]==y[field],(layout,key,label,field,x[field],y[field])
    photos=gallery(data,out,source)
    return dict(scores=scores,photos=photos,observations=digest(out/'observations.json.gz'),
                releaseChecks=patch(data))


def archive(folder,out):
    out.mkdir(exist_ok=True,parents=True)
    data={}
    for side in STAGES:
        data[side]={}
        for layout in (*LAYOUTS,'keys','alternate'):
            names=NAMES
            if layout=='keys':
                names=[slug(SECTORS[k]['name']) for k in KEYS]
            elif layout=='alternate':
                names={k for k,r in pictures(data[side]['touch']) if 'choiceIndex' in r}
            data[side][layout]={key:read(folder/side/layout/(key+'.json')) for key in sorted(names)}
    data['proof']=read(folder/'proof.json')
    data['recheck']={k:read(folder/'recheck'/'after'/'touch'/(k+'.json')) for k in PROBES}
    raw=json.dumps(data,ensure_ascii=False,separators=(',',':')).encode()
    (out/'observations.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    write(out/'report.json',verify_report(data,out,folder))


def verify(out=ROOT):
    data=json.loads(gzip.decompress((out/'observations.json.gz').read_bytes()))
    report=verify_report(data,out)
    assert report==read(out/'report.json')
    print('Verified',len(report['photos']),'photo pairs and',report['releaseChecks'],'release states')
    for side in STAGES:
        print(side,report['scores'][side]['touch']['one'],report['scores'][side]['alternatePhotos'])
    return report


def live(url,folder,layout='touch'):
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        run=run_world(browser,url,folder,'opal-viaduct',layout)
    assert check_run(run,layout,True)==6
    return dict(layout=layout,revision=run['revision'],choices=6,
                frames=[x['frame'] for k,x in run['rows'].items() if k.endswith(('-1','-2'))])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('archive','verify'),nargs='?',default='verify')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--out',type=Path,default=ROOT)
    args=parser.parse_args()
    if args.action=='archive':
        archive(args.folder,args.out)
    verify(args.out)
