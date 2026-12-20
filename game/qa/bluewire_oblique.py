"""Recheck Rosevault's 120 off-axis hits and measure first exposure by stance."""
import argparse
import gzip
import hashlib
import json
import math
from pathlib import Path
import subprocess

from playwright.sync_api import sync_playwright

import brassline_edges as b
import nutfall_edges as n
import shutterfin_edges as s

GATES=('north/12/cyan','fired/7/amber')
STEPS=list(range(-8,25))
BASE=b.ARCHIVE/'nutfall/edges/traces.json.gz'


def runs(package,work):
    data=b.native(package,work)
    old=json.loads(gzip.decompress(BASE.read_bytes()))
    assert data['radius']==.45 and data['offsets']==old['offsets']
    # This room fixture also fires unrelated counter shots in another map.
    # Compare every Rosevault outcome directly with the earlier room trace.
    prior={k:v for k,v in old['sweeps'].items() if not k.startswith('counter/')}
    assert prior=={k:v for k,v in data['sweeps'].items() if not k.startswith('counter/')}
    assert sum(map(len,prior.values()))==14388
    cases={k:dict(b.fixtures()[k],steps=STEPS) for k in GATES}
    b.write(work/'ticks.json',cases)
    subprocess.run(['dotnet',str(work/'room/BotNavigationChecks.dll'),str(package),
                    str(work/'ticks.json'),str(work/'fine.json')],check=True)
    fine=b.read(work/'fine.json')
    assert len(fine['sweeps'])==8*len(STEPS)
    assert data['maps'][b.ROSE]==fine['maps'][b.ROSE]
    for k,r in fine['rows'].items():
        if k in data['rows']:
            assert data['rows'][k]==r
    return data,fine


def replay(data,fine,origin,package,work):
    rows={k:r for k,r in s.split(data,b.ROSE)['rows'].items() if not r['step']}
    assert len(rows)==120
    for key,r in fine['rows'].items():
        if key.endswith('/8') or not r['step']:
            continue
        rows[key]=r
    # Add the eight centre-line controls separately.
    for k,r in fine['rows'].items():
        if k.endswith('/0/8'):
            rows[k]=r
    assert len(rows)==120+len(STEPS)*8
    probe=dict(data,rows=rows)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        n.limits(browser,data,origin,package,work)
        for part in ('full','body'):
            out=b.capture(browser,probe,origin,b.ROSE,part)
            b.write(work/(part+'.json'),out)
            print(part,len(out),flush=True)
    return rows


def analyse(data,fine,rows,work,output):
    old=json.loads(gzip.decompress(BASE.read_bytes()))['poses']
    limits=b.read(work/'limits.json')
    captures={k:b.read(work/(k+'.json')) for k in ('full','body')}
    angles={k:r for k,r in rows.items() if not r['step'] and not k.endswith('/8')}
    assert all(r['target']==r['recipient'] for r in angles.values())
    for part,observed in captures.items():
        for k in angles:
            assert old[k]['after'][part]['visible']==observed[k]['visible'],(k,part)
    blind=[k for k in angles if not any(captures['body'][k]['visible'])]
    assert len(blind)==24 and all(k.startswith(GATES) for k in blind)
    assert all(all(captures['body'][k]['visible']) for k in angles if k not in blind)
    assert all(not any(captures['full'][k]['visible']) for k in blind)
    def reading(k):
        r=rows[k]
        full=captures['full'][k]
        return dict(room=r,equipped=full,body=captures['body'][k])
    for k in blind:
        r=angles[k]
        full=captures['full'][k]
        assert not r['stopped']
        for field in ('shotMesh','cameraMesh'):
            assert full[field] is None or full[field]['d']>=r['entry']
    progress={}
    for site in GATES:
        for stance in ('SS','SC','CS','CC'):
            prefix=site+'/'+stance
            samples=[]
            idx=b.fixtures()[site]['indices'][1]
            for t in STEPS:
                key=f'{prefix}/{t}/{idx}'
                pose=fine['rows'][key]
                assert not pose['wallContacts']
                path=pose['source']
                start=fine['rows'][prefix+'/0/8']['source']
                samples.append(dict(t=t,mm=round(math.dist(path,start)*1000,3),
                    body=captures['body'][key]['visible'],full=captures['full'][key]['visible'],
                    shot=not pose['stopped'],centre=not fine['rows'][f'{prefix}/{t}/8']['stopped']))
            def first(test):
                return next((s['t'] for s in samples if s['t']>=0 and test(s)),None)
            progress[prefix]=dict(headingIndex=idx,steps=samples,
                eye=first(lambda a:all(a['body'])),centre=first(lambda a:a['centre']),
                grounded=first(lambda a:min(a['body'])>=10))
    output.mkdir(exist_ok=True,parents=True)
    raw=dict(angles={k:reading(k) for k in rows},sweeps=fine['sweeps'],offsets=fine['offsets'])
    path=output/'observations.json.gz'
    path.write_bytes(gzip.compress(json.dumps(raw,separators=(',',':')).encode(),mtime=0))
    b.write(output/'comparison.json',dict(revision=data['maps'][b.ROSE],assembly=data['server'],
        priorSha256=hashlib.sha256(BASE.read_bytes()).hexdigest(),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        stationary=len(angles),hidden=blind,corner=limits,progress=progress))
    print([(k,s['eye'],s['grounded'],s['centre']) for k,s in progress.items()],flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package',type=Path)
    parser.add_argument('url')
    parser.add_argument('work',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    package=args.package.resolve()
    work=args.work.resolve()
    data,fine=runs(package,work)
    rows=replay(data,fine,args.url,package,work)
    analyse(data,fine,rows,work,args.out)
