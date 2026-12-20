"""Inspect a 100 ms advance warning paired with the Quilltip clearance release."""
from pathlib import Path
import json
import sys

import quilltip_salt as q


def analyze(samples):
    assert set(samples)==set(q.PRIOR+q.NEW)
    summary={order:{} for order in q.ORDERS}
    for tag,trial in samples.items():
        base=q.bench.load(q.HERE/(tag+'.json.gz'))
        assert base['mapRevision']==trial['mapRevision']
        for i,name in enumerate(q.ORDERS):
            active=[]
            plans=walls=changes=starts=skips=0
            for row,ref in zip(trial['rows'][i::2],base['rows'][i::2],strict=True):
                assert q.ident(row)==q.ident(ref) and row["order"]==ref["order"] and row["holder"]==ref["holder"]
                r,=row['results']
                first,_,prior,_=ref['results']
                plans+=any(r[k]!=first[k] for k in ('plans','allyPlans','bookings'))
                walls+=any(r[k]!=first[k] for k in ('hits','allyHits'))
                changes+=r['thirds']!=first['thirds']
                old=prior['follower']['brake']
                t=r['follower']['brake']
                if tag=='idle':
                    assert not t or t>414
                if not t:
                    skips+=int(bool(old))
                    continue
                starts+=int(not old)
                minimum=min([r['minGap']]+[w['min'] for w in r['samples']['windows']])
                active.append(dict(start=row['order']['startMs'],burst=row['order']['burstMs'],
                             target=row['target'],change=row['change'],second=row['second'],
                             old=old,step=t,resume=r['follower']['resume'],minimum=minimum,
                             finishMs=r['finish']/3,oldMs=prior['finish']/3))
            misses=[a for a in active if a['minimum']<.9]
            delta=[a['finishMs']-a['oldMs'] for a in active if a['oldMs'] and a['finishMs']]
            result=dict(active=len(active),starts=starts,skips=skips,misses=len(misses),
                         plans=plans,wallChanges=walls,leaderChanges=changes,latestMs=max(delta,default=None),
                         worst=min(active,key=lambda x:x['minimum'],default=None))
            if tag=='stress':
                result['example']=next(a for a in active if (a['target'],a['change'],a['second'])==(333,100,1))
                result['residuals']=misses
            summary[name][tag]=result
    return summary


if __name__=='__main__':
    assert __debug__
    archive=q.HERE/'start.json.gz'
    details=q.HERE/'start.json'
    if sys.argv[1]=='seal':
        root=Path(sys.argv[2])/'ahead'
        samples={k:q.bench.load(root/(k+'.json')) for k in q.PRIOR+q.NEW}
        report=analyze(samples)
        q.zipped(archive,samples)
        details.write_bytes((json.dumps(report,indent=2)+'\n').encode())
    elif sys.argv[1]=='verify':
        if not __debug__:
            raise SystemExit('Enable assertions.')
        assert analyze(q.bench.load(archive))==q.bench.load(details)
        print('Verified advance warning against the clearance release.')
    else:
        raise SystemExit('Use seal WORK or verify.')
