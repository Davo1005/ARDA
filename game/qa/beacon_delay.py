"""Reproduce the 8v8 handback with real Chrome returns and a controlled completion time."""
import argparse
import asyncio
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic
from traceback import walk_tb

QA=Path(__file__).resolve().parent
PROOF=QA.parent/'verification/arda-worlds'
NAMES=('crossing_wss','handback_browser','handback_wss')


def timeout(error):
    assert str(error)=='Timed out waiting for a common snapshot'
    trace=[(f,l) for f,l in walk_tb(error.__traceback__) if f.f_code.co_name in ('exercise','common')]
    frame,=[f for f,_ in trace if f.f_code.co_name=='common']
    local=frame.f_locals
    state=local['state']
    hist=Counter()
    for p in state['players']:
        m=p['longAmmo']
        hist[p['pulseSequence'],m['loaded'],m['reserve'],m['reloading'],
             p['weaponReady'],m['reloadCompletedSequence']]+=1
    assert hist==Counter({(27,9,0,False,True,3):16}) and local['loaded']==12
    assert state['phase']=='playing' and state['activeCount']==16 and not state['heldCount']
    return dict(lines={f.f_code.co_name:l for f,l in trace},volley=local['volley'],loaded=local['loaded'],
                index=local['peers'].index(local['peer']),phase=state['phase'],activeCount=state['activeCount'],
                heldCount=state['heldCount'],serverMs=state['inputTimeMs'],error=str(error),
                histogramFields=['shots','loaded','reserve','reloading','ready','completedReloads','seats'],
                histogram=[list(k)+[n] for k,n in hist.items()])


def compare(source,original,scratch):
    record=json.loads((PROOF/'anchor/internal-server.json').read_bytes())
    assert record==json.loads((source/'verification.json').read_bytes()) and record['internalOnly']
    data=dict(commit=record['commit'],sha256=record['sha256'],diagnostic=True,loopbackOnly=True)
    sys.path.insert(0,str(QA))
    folder=QA
    if original:
        # Only the three previously verified drivers are needed from the old tree.
        folder=scratch
        pins=json.loads((PROOF/'beacon/original.json').read_bytes())['archivedScripts']
        for name in NAMES:
            body=subprocess.check_output(['git','show',record['commit']+':game/qa/'+name+'.py'],cwd=QA)
            assert sha256(body).hexdigest()==pins[name]
            (folder/(name+'.py')).write_bytes(body)
        sys.path.insert(0,str(folder))
    data['archivedScripts' if original else 'currentScripts']={
        name:sha256((folder/(name+'.py')).read_bytes()).hexdigest() for name in NAMES}
    import handback_wss
    import handback_browser
    assert all(Path(sys.modules[n].__file__).parent==folder for n in NAMES)
    # The scratch modules have no sibling release receipts.
    handback_wss.w.ROOT=PROOF
    probe=handback_browser.probe

    async def delayed(*args):
        start=monotonic()
        row=await probe(*args)
        elapsed=monotonic()-start
        delay=max(0,18-elapsed)
        data.update(chrome=row,actualChromeMs=round(elapsed*1000),completionDelayMs=round(delay*1000))
        await asyncio.sleep(delay)
        return row

    handback_browser.probe=delayed
    try:
        trial=handback_wss.run(source,'anchor',browser=True)
    except AssertionError as error:
        if not original:
            raise
        data.update(timeout(error))
    else:
        assert not original and not trial['exhaust']
        assert [(r['loaded'],r['reserve']) for r in trial['timeline'] if r['volley']==27]==[(3,6),(9,0)]
        data['run']=trial
    finally:
        handback_browser.probe=probe
    return data


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--original',action='store_true',help='Require the historical timeout and inspect its counters')
    args=parser.parse_args()
    if not __debug__ or args.out.exists():
        parser.error('Use assertions and a fresh output file.')
    with TemporaryDirectory() as tmp:
        result=compare(args.source.resolve(),args.original,Path(tmp).resolve())
    args.out.parent.mkdir(exist_ok=True,parents=True)
    with args.out.open('x',encoding='utf8',newline='\n') as out:
        json.dump(result,out,indent=2)
        out.write('\n')
    print('Verified',result.get('histogram') or 'the partial third reload')
