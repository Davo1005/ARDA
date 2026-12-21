"""Synthetic diagnostic only. Block one Chrome main thread after a real Reload."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
from unittest.mock import patch

import gauntlet_https as https
from anchor_transitions import verify_stall


class ObservedStall(Exception):
    """Stop before navigating. This diagnostic cannot generate a passing match."""


def diagnose(source, checkpoint):
    original=https.interrupt
    observed={}

    def stalled(actor,observer,team,before,pulses,timing):
        # Schedule the task after the trusted keydown, allowing the actual game
        # handler to send Reload. Do not touch game input or WSS delivery.
        actor.evaluate("""()=>{
          addEventListener('keydown',function probe(e){
            if(e.code!=='KeyR'||!e.isTrusted)return;
            removeEventListener('keydown',probe,true);
            setTimeout(()=>{
              const start=performance.now();
              while(performance.now()-start<580){}
              qa.blockMs=Math.round(performance.now()-start);
            },0);
          },true);
        }""")
        try:
            original(actor,observer,team,before,pulses,timing)
        except AssertionError:
            # Only a lost stance during an active reload is the target failure.
            if not any(q['reloading'] and not q['crouching'] and not q['errors'] for q in timing.values()):
                raise
        # Sometimes the first live check precedes delivery of the neutral
        # state. Keep that distinction instead of claiming a missed assertion.
        actor.wait_for_function('qa.blockMs && !qa.mine.crouching && qa.mine.longAmmo.reloading')
        observer.wait_for_function('!qa.peer.crouching && qa.peer.longAmmo.reloading')
        observed.update(team=team,blockMs=actor.evaluate('qa.blockMs'),atLiveCheck=timing,
                        actor=actor.evaluate('qa.read()'),observer=observer.evaluate('qa.read()'))
        raise ObservedStall

    diagnostics=[]
    # This process runs only one synthetic trial on a temporary loopback
    # server, using the same archive receipt, TLS pin, logins and room setup.
    with patch.object(https,'interrupt',stalled):
        try:
            https.run(source,checkpoint,diagnostics)
        except ObservedStall:
            pass
        else:
            raise AssertionError('Synthetic diagnostic did not run')
    receipt=json.loads((source/'verification.json').read_bytes())
    report=dict(synthetic=True,releaseEvidence=False,commit=receipt['commit'],sha256=receipt['sha256'],
                loopbackOnly=True,requestedBlockMs=580,**observed)
    verify_stall(report)
    return report


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--checkpoint',default='anchor')
    args=parser.parse_args()
    https.w.package.require(__debug__ and not args.out.exists(),'Use assertions and a fresh output file')
    try:
        result=diagnose(args.source.resolve(),args.checkpoint)
    except Exception as error:
        # Never print browser exceptions containing account details.
        import traceback
        frames=traceback.extract_tb(error.__traceback__)
        lines=[f.lineno for f in frames if Path(f.filename).parent==Path(__file__).parent]
        raise RuntimeError(f'Synthetic diagnostic failed at {lines} ({type(error).__name__})') from None
    raw=json.dumps(result,indent=2)+'\n'
    assert not re.search(r'https?://|@|returnProof|resumeProof|profileId|127[.]0[.]0[.]1|password|localhost',raw,re.I)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    with args.out.open('x',encoding='utf8',newline='\n') as report:
        report.write(raw)
    print('Synthetic only. Both peers observed loss of crouch during reload.')
