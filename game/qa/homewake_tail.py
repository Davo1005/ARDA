"""Verify the Salt frame timings with no game, browser or GPU required."""
import argparse
import gzip
import json
import math
import statistics
from pathlib import Path


ARCHIVE = Path(__file__).resolve().parents[1]/'verification/arda-worlds'
PAIRS = {
    'forward': ('Frond', 'Drawell'),
    'frond': ('Frond', 'Frond'),
    'reverse': ('Drawell', 'Frond'),
    'drawell': ('Drawell', 'Drawell'),
}


def read(path):
    return json.loads(path.read_bytes())


def pack(raw, output):
    output.mkdir(parents=True,exist_ok=True)
    for name in PAIRS:
        rows = [read(raw/name/f'paired-high-{i}.json') for i in range(1,7)]
        compressed = gzip.compress(json.dumps(rows,separators=(',',':')).encode(),mtime=0)
        (output/f'{name}.json.gz').write_bytes(compressed)
        data = read(raw/f'{name}.json')
        (output/f'{name}.json').write_bytes((json.dumps(data,indent=2)+'\n').encode())


def stats(values):
    ordered = sorted(values)
    assert all(math.isfinite(n) for n in ordered)

    def percentile(p):
        x = (len(ordered)-1)*p
        lo = math.floor(x)
        return round(ordered[lo]+(ordered[math.ceil(x)]-ordered[lo])*(x-lo),2)

    return dict(p50=percentile(.50),p95=percentile(.95))


def verify(path, name):
    original = read(ARCHIVE/'drawell/checks/replay.json')
    builds = dict(zip(('Frond','Drawell'),[original['editions'][k] for k in ('before','after')]))
    captures = json.loads(gzip.decompress((path/f'{name}.json.gz').read_bytes()))
    report = read(path/f'{name}.json')
    assert len(captures)==6 and report['pairedBlockFrames']==12
    assert report['tape']==original['tape'] and report['tape']['frames']==106
    assert report['layoutMatches']
    scene = report['beforeAfterPixels']['high']
    assert scene['pixelsCompared']==16*800*450 and scene['actorIdsMatchEveryFrame']
    for field in ('actorDepthMaskMismatch','actorUncoveredMaskMismatch','staticAlphaMismatch',
                  'worldMaxChannelDelta','staticMaxChannelDelta'):
        assert scene[field]==0,(name,field)
    pair = scene['pairedFrameMs']
    clocks = [row['now'] for row in captures[0]['frames']]
    assert len(set(clocks))==106 and clocks==sorted(clocks)
    controls = report['loadControl']['rounds']['high']
    assert len(controls)==6
    for run,control in zip(captures,controls,strict=True):
        assert clocks==[row['now'] for row in run['frames']]
        assert len(run['control'])==control['samples']==10
        assert stats(row['gpuMs'] for row in run['control'])==control['gpuMs']
    columns = []
    medians = []
    for role,edition in zip(('before','after'),PAIRS[name],strict=True):
        candidate = report['editions'][role]
        reference = builds[edition]
        for field in ('dllSha256','mapRevision','layoutSha256','rendererSha256','materialTilesSha256'):
            assert candidate[field]==reference[field],(role,field)
        tier = candidate['tiers']['high']
        for field in ('actorIdsEveryFrameSha256','sampleIndices','framesPerRound'):
            assert tier[field]==reference['tiers']['high'][field],field
        # The first second warms both renderers, and stays in the capture for audit.
        rows = [[frame[role] for frame in sample['frames'] if frame['now']>=clocks[0]+1000]
                for sample in captures]
        assert all(len(row)==94 for row in rows)
        assert [stats(row) for row in rows]==tier['rounds']
        assert stats(t for row in rows for t in row)==tier['frameMs']
        middle = [statistics.median(values) for values in zip(*rows,strict=True)]
        assert stats(middle)==pair[role]
        medians.append(middle)
        columns.append(dict(build=edition,matched=pair[role],all=tier['frameMs'],
                            staticGpu=tier['passes']['static']['gpuMs']))
    delta = [b-a for a,b in zip(*medians,strict=True)]
    assert stats(delta)==pair['afterMinusBefore']
    assert sum(t<0 for t in delta)==pair['fasterFrames']
    return dict(columns=columns,medianDelta=pair['afterMinusBefore']['p50'],
                deltaP95=round(pair['after']['p95']-pair['before']['p95'],2))


def chart(path):
    series = {}
    for name,names in PAIRS.items():
        data = json.loads(gzip.decompress((path/f'{name}.json.gz').read_bytes()))
        t0 = data[0]['frames'][0]['now']
        times = [round(row['now']-t0,3) for row in data[0]['frames'] if row['now']>=t0+1000]
        rows = [[[round(frame[role],4) for frame in run['frames'] if frame['now']>=t0+1000]
                 for role in ('before','after')] for run in data]
        assert len(times)==94 and all(len(seq)==94 for run in rows for seq in run)
        series[name]=dict(names=names,time=times,rows=rows)
    return 'const captures='+json.dumps(series,separators=(',',':'))+';\n'


def viewer(path, output):
    from playwright.sync_api import sync_playwright
    output.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as pw,pw.chromium.launch(channel="chrome",args=['--disable-gpu']) as browser:
        for w in (320,1120):
            page=browser.new_page(viewport=dict(width=w,height=850))
            errors=[]
            page.on("pageerror",lambda err:errors.append(str(err)))
            page.on("request",lambda req:errors.append(req.url) if not req.url.startswith("file:") else None)
            page.set_default_timeout(3000)
            page.goto((path/'index.html').resolve().as_uri())
            page.screenshot(path=output/f'timings-{w}.png',full_page=True)
            count=page.evaluate("""()=>{
             for(const jump of document.querySelectorAll('#jumps button')){
               jump.click();
               if(!document.getElementById('current').textContent.startsWith('Կադր '+jump.textContent))throw Error('Jump');
             }
             let count=0;
             for(const b of document.querySelectorAll('#pairs button')){
               b.click();
               for(const option of document.querySelectorAll('#run option')){
                 const select=document.getElementById('run');
                 select.value=option.value;select.dispatchEvent(new Event('change'));
                 const slider=document.getElementById('seek');
                 for(const t of [0,15,47,93]){
                   slider.value=t;slider.dispatchEvent(new Event('input'));
                   if(!document.getElementById('current').textContent.startsWith('Կադր '+(t+12)))throw Error('Frame index');
                   for(const [k,id] of ['left','right'].entries()){
                     const sample=captures[b.value];
                     const data=sample.rows.map(row=>row[k][t]).sort((a,b)=>a-b);
                     const exp=option.value==='-1'?(data[2]+data[3])/2:sample.rows[Number(option.value)][k][t];
                     if(!document.getElementById(id).textContent.includes(fmt(exp)))throw Error('Frame value');
                   }
                   if(document.documentElement.scrollWidth>innerWidth)throw Error('Layout overflow');
                   count++;
                 }
               }
             }
             return count;
            }""")
            assert count==112 and not errors,(w,count,errors)
            print(w,count,errors)
            page.close()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--pack',type=Path,metavar='WORK')
    parser.add_argument('--viewer',type=Path)
    options=parser.parse_args()
    if options.pack:
        pack(options.pack,options.output)
    rows={k:verify(options.output,k) for k in PAIRS}
    js = options.output/'samples.js'
    if options.pack:
        js.write_bytes(chart(options.output).encode())
    assert js.read_text()==chart(options.output)
    print(json.dumps(rows,indent=2))
    if options.viewer:
        viewer(options.output,options.viewer)
