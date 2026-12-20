"""Isolate the cost of the Coalclay tiles and badge at the actual Return camera."""
from argparse import ArgumentParser
import hashlib
import json
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

import quillfire_edges as edge
from quillfire_views import LOAD, OPEN, SHAPES, WORLD, write
from quillfire_cost import VANTAGES
from wellmark_timings import TIME, paired

ROOT=Path(__file__).resolve().parents[2]
ARCHIVE=ROOT/'game/verification/arda-worlds/quillfire'
SOURCES='game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/gyumri/'
CASES={'plain':(0,0),'wall':(1,0),'badge':(0,1),'both':(1,1),'repeat':(0,0)}


def read(path):
    return json.loads(path.read_bytes())


def old_sources():
    prior=read(ARCHIVE/'release.json')['previousCommit']
    return {name:subprocess.check_output(['git','show',prior+':'+SOURCES+name],cwd=ROOT)
            for name in ('rekindle.js','drying-yard.js')}


def inspect(origin,scratch):
    edge.ROOT=scratch/'photos'
    edge.WORK=scratch/'edges'
    edge.capture('after',origin)
    # Compare serialized data so tuple coordinates and JSON arrays agree.
    info=read(edge.WORK/'after.json')
    expected=read(ARCHIVE/'edges/comparison.json')
    assert info['revision']==expected['after']
    assert info['geometry']==expected['geometry']['after']
    assert info['projection']==expected['returnGrid']['after']
    for mode,rows in info['modes'].items():
        assert len(rows)==50
        controls=expected['measurements'][mode]
        for r in rows:
            assert min(r['hits'])>0
            if 'box' in r:
                name=f"{r['id']}-{r['zoom']}x-{mode}.webp"
                record=expected['pairs'][name]['after']
                assert r['hits']==record['pixels'] and r['box']==record['box']
                assert info['files'][name]==record['sha256'],name
            else:
                match,=[v for v in controls if all(v[k]==r[k] for k in ('id','zoom','detail','yawMrad'))]
                assert match['after']==r['hits']
    assert len(info['files'])==20
    return dict(revision=info['revision'],geometry=info['geometry'],shots=info['files'],
                outputs=sum(len(x) for x in info['modes'].values()))


def load_case(browser,origin,scenario,sources,control):
    wall,badge=CASES[scenario]
    page=browser.new_page()
    print(scenario,flush=True)
    page.on("pageerror",lambda exc:print(str(exc)[:190],flush=True))
    def override(name):
        text=sources[name].decode()
        # The tile palette is registered by the badge module. Keep the
        # same palette even when the geometry uses the older three shafts.
        if name=="rekindle.js":
            text='import {glazes} from "./quillfire.js";\n'+text.replace('rekindlePaint={','rekindlePaint={...glazes,')
        return lambda route:route.fulfill(body=text,content_type="text/javascript")
    for name,use_current in [('drying-yard.js',wall),('rekindle.js',badge)]:
        if not use_current:
            page.route('**/'+name+'*',override(name))
    page.goto(origin.rstrip('/')+'/health')
    page.evaluate(OPEN)
    load=LOAD.replace('view.art.skyline','view.art?.skyline').replace('640px;height:360px','800px;height:450px')
    assert page.evaluate(load,WORLD)==control['editions']['after']['mapRevision']
    snapshot=page.evaluate(SHAPES)
    assert snapshot['found'].get('quillfire-inlays')==control['changed']['quillfire-inlays'][wall]
    assert snapshot['found']['rekindle-firebox']==control['changed']['rekindle-firebox'][badge]
    if wall:
        assert snapshot['bays']==control['bays']
    return page,snapshot['found']


def compare(browser,origin,sources,reverse):
    names=list(CASES)
    control=read(ARCHIVE/'views/comparison.json')
    pages={}
    for name in (names[::-1] if reverse else names):
        page,meshes=load_case(browser,origin,name,sources,control)
        static={k:v for k,v in meshes.items() if k not in control['changed']}
        if not pages:
            expected=static
        assert expected==static
        pages[name]=page
    rows=[]
    for tier in (1,.5,0):
        for zoom in (1,2):
            args=dict(pose=VANTAGES['return'],zoom=zoom,tier=tier,swing=False)
            for p in pages.values():
                p.evaluate(TIME,dict(args,first=-4,count=4))
            # Rotate through all five slots in each condition. Reverse both
            # the page creation and the per-block draw order on the next pass.
            for block in range(5):
                order=names[block:]+names[:block]
                if reverse:
                    order=order[::-1]
                row=dict(tier=tier,zoom=zoom,reverse=reverse,order=order,first=block*6)
                for name in order:
                    row[name]=pages[name].evaluate(TIME,dict(args,first=row['first'],count=6))
                rows.append(row)
    return rows


def run(origin,work,out):
    sources=old_sources()
    info=inspect(origin,work)
    samples=[]
    with sync_playwright() as pw:
        for reverse in (False,True):
            with pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
                version=browser.version
                samples.extend(compare(browser,origin,sources,reverse))
                print('measured',len(samples),'blocks',flush=True)
    summary={}
    for left,right in [('plain','repeat'),('plain','wall'),('plain','badge'),('plain','both'),
                       ('wall','both'),('badge','both')]:
        def pairs(group):
            return paired([dict(before=s[left],after=s[right]) for s in group])
        key=left+'-'+right
        summary[key]=dict(total=pairs(samples),orders=[pairs([s for s in samples if s['reverse']==r]) for r in (False,True)])
        print(key,summary[key]['total']['pairedBlockMedianDelta'],flush=True)
    write(out,dict(browser=version,pose=VANTAGES['return'],size=[800,450],control=info,
                   oldFiles={k:hashlib.sha256(v).hexdigest() for k,v in sources.items()},
                   cases=CASES,summary=summary,samples=samples))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('origin')
    parser.add_argument('work',type=Path)
    parser.add_argument('out',type=Path)
    a=parser.parse_args()
    run(a.origin,a.work,a.out)
