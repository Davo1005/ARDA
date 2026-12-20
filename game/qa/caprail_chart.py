"""Build Caprail’s local chart data from the six verified movement tapes."""
import argparse
import json

from caprail_views import BLOCKS, OUT, STAGES, TRACES, VIEWS, ENGINES, clearance, traces


def payload(raw=None):
    readings = json.loads((OUT/'comparison.json').read_bytes())
    cases, paths = {}, {}
    for tag,r in readings['rows'].items():
        seat,variant,wall,tick = VIEWS[tag]
        boxes = [r[s][e]['boundsLTRB'] for s in STAGES for e in ENGINES]
        x = (min(b[0] for b in boxes)+max(b[2] for b in boxes))/2
        y = min(300,max(b[3] for b in boxes)-46)
        focus = [round((3*c-size/2)*50/size,4) for c,size in [(x,640),(y,360)]]
        cases[tag] = dict(wall=wall,axis=list(BLOCKS).index(wall)+2,tick=tick,
                          near=[r[s]['nearestTick'] for s in STAGES],
                          minima=[round(r[s]['nearestMm'],3) for s in STAGES],
                          gaps=[round(r[s]['clearanceMm'],3) for s in STAGES],
                          files={e:[r[s][e]['file'] for s in STAGES] for e in ENGINES},focus=focus)
        key = seat+'-'+str(variant)
        if key not in paths:
            contacts = [t for subject,ms,_,t in VIEWS.values() if (subject,ms)==(seat,variant)]
            nearest = [item[s]['nearestTick'] for item in readings['rows'].values()
                       if item['seat']==seat and item['variant']==variant for s in STAGES]
            start,stop = min(min(contacts)-7,min(nearest)),max(max(contacts)+7,max(nearest))
            play = paths[key] = dict(start=start,startTime=[],durations=[],arrival=[])
            for side in STAGES:
                tracks,meta = traces(side,variant,raw)
                assert meta==readings['editions'][side]['tapes'][str(variant)]
                frames = tracks[seat]['frames']
                play['arrival'].append(frames[-1]['ms']+frames[-1]['dt'])
                path = play[side] = []
                for i,f in enumerate(frames[start:stop+1]):
                    if side=='before':
                        play['startTime'].append(f['ms'])
                        play['durations'].append(f['dt'])
                    assert (play['startTime'][i],play['durations'][i])==(f['ms'],f['dt'])
                    assert 20.25 < f['x'] < 24 and 14.10 < f['z'] < 18.0, (key,f['tick'])
                    path.append([round(f['x'],6),round(f['z'],6),
                                 *[round(clearance(f,b),3) for b in BLOCKS.values()]])
                assert len(path)==stop-start+1
        point = cases[tag]
        play = paths[key]
        for i,side in enumerate(STAGES):
            assert play[side][point['near'][i]-play['start']][point['axis']]==point['minima'][i]
        assert point['gaps']==[play[s][tick-play['start']][point['axis']] for s in STAGES]
    data = dict(cases=cases,paths=paths)
    return ('const passage = '+json.dumps(data,separators=(',',':'))+';\n').encode()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',action='store_true')
    target = OUT.parent/'passage.js'
    args = parser.parse_args()
    data = payload(None if args.verify else TRACES)
    if args.verify:
        assert target.read_bytes()==data
    else:
        target.write_bytes(data)
    print('Verified six movement pairs and fourteen viewpoints.')
