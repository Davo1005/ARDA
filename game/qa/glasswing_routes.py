"""Glasswing. Verify both directions of the Cerulean Lift enclosure."""
from collections import Counter
from pathlib import Path
import json
import math
import subprocess
import sys

import filigree_routes as g
import keelson_glass as k
from filigree_routes import (
    w, n, b, f, QA, ARCH, WICK, check, read, save, pack, gz, receipt, file_hash
)

WORK = QA.parents[1]/'.local-check/glasswing-routes'
SEALED = WORK/'sealed'
TAGS = {'before':'Keelson','after':'Glasswing'}
HERE = ARCH/'glasswing/routes'
PREV = ARCH/'filigree/routes'
for runner in (g,w,n,b,f):
    runner.WORK,runner.SEALED,runner.TAGS = WORK,SEALED,TAGS
EXTRA = [(7,2,123,132),(6,1,329,349)]


def ranges():
    windows = {}
    for label,tick,*_ in gz(PREV/'lines.json.gz')['contacts78']:
        pair = tuple(int(x[1:]) for x in label.split()[0].split('/'))
        windows.setdefault(pair,set()).add(tick)
    for c,a,i,j in EXTRA:
        windows[c,a].update(range(i,j+1))
    for (c,a),ticks in sorted(windows.items()):
        first = last = None
        for tick in sorted(ticks):
            if last is not None and tick!=last+1:
                yield c,a,first,last
                first = None
            if first is None:
                first = tick
            last = tick
        yield c,a,first,last


def wide(pub,phase):
    ranges_before = g.RANGES
    try:
        g.RANGES = list(ranges())
        g.study(pub,phase)
        (WORK/f'{phase}-post.json').replace(WORK/f'{phase}-glass.json')
    finally:
        g.RANGES = ranges_before
    g.study(pub,phase)
    source = read(k.HERE/'glass.json')
    lines = gz(PREV/'lines.json.gz')
    segments = [pair for _,pair,_ in w.segments(lines,f.baseline())]
    native = k.capture(pub,segments)
    check(source['records']['results']==native['results'], 'native first block changed')
    save(WORK/f'{phase}-first.json',native)


def capture(pub,phase):
    w.native(pub,phase)
    wide(pub,phase)


def inspect_scene(pub,phase):
    focused = read(SEALED/(phase+'-cerulean-contact.json'))
    older = [r for name in ('direct','supplement','post') for r in read(WORK/f'{phase}-{name}.json')['attacks']]
    glass = read(WORK/f'{phase}-glass.json')['attacks']
    save(WORK/f'{phase}-aim.json',g.success(focused,older)+list(g.hits(glass)))
    base = (WORK/'fanlight.mjs').read_text(encoding='utf8')
    helpers = (QA/'northreed_routes.mjs').read_text(encoding='utf8')
    helpers = helpers[:helpers.index('const tests={},bands={},rows=[];')]
    helpers = helpers.replace('slice(0,286)','slice(0,304)')
    helpers = helpers.replace("assert.equal(mesh.faces.length,phase==='after'?292:286);",'')
    runner = WORK/'glasswing.mjs'
    continuation = (QA/'glasswing_routes.mjs').read_text(encoding='utf8')
    packed = base[base.index('function model('):base.index('// Ignore appearance-only')].replace(
        'function model(', 'function packedModel(').replace('mesh.vertices.map(','mesh.vertices.map(p=>p.map(Math.fround)).map(')
    runner.write_text(base[:base.index('console.log(JSON.stringify(result));')]+packed+helpers+continuation,
                      encoding='utf8')
    path = WORK/f'{phase}-inspect.json'
    path.write_bytes(subprocess.check_output(['node',runner,pub,WORK,phase]))
    print(phase,read(path)['counts'])


def rooms(rows,records,lines,results):
    # Every enclosure crossing, its other mark assignment and two explicit
    # windows near the new trims. Every state is fired in both room modes.
    pairs = {(r['label'],r['tick']):r for r in rows}
    expected = {(f'C{c}/A{a} '+mark,tick) for c,a,i,j in ranges()
                for tick in range(i,j+1) for mark in ('AB','BA')}
    check(len(rows)==len(pairs)==2510 and pairs.keys()==expected, 'expanded room coverage')
    tracks = {r['name']:r['samples'] for r in records['cerulean-tracks.json.gz']['paths']}
    keys = [tuple(line[:2]) for line in lines['contacts78']]
    first = dict(zip(keys,results,strict=True))
    check(len(first)==2376 and first.keys()<=pairs.keys(), 'unplayed crossing')
    clear = []
    for (label,tick),r in pairs.items():
        seats,marks = label.split()
        for seat,m,team in zip(seats.lower().split('/'),marks,('cyan','amber'),strict=True):
            path = tracks[seat+'-'+m][tick]
            check(path[0]==tick and [r[team][s] for s in ('x','y','z','yaw')]==path[1:4]+[path[19]],
                  'different player pose')
        opened = r['cyanToAmber']['pulseReaches']
        if opened:
            clear.append((label,tick))
        stop = first.get((label,tick))
        for idx,ray in enumerate((r['cyanToAmber'],r['amberToCyan'])):
            check(ray['pulseReaches']==opened, 'unequal aim')
            if stop:
                check(not opened and not ray['torsoSight'], 'open shot through enclosure')
                for cast in ('centreHit','pulseHit'):
                    check(ray[cast]['faces'][0]['index']==stop[idx], 'first blocker changed')
        for room in (r['duel'],r['occupied']):
            check(room['acceptedShots']==2, 'shot refused')
            for side,other in (('cyan','amber'),('amber','cyan')):
                check(room[side+'Recipient']==(r[other]['id'] if opened else None), 'recipient changed')
    stats = n.extra_pulses(rows,[])
    check(stats==dict(attempts=10040,intended=324,intercepted=0,missed=9716), 'wide room outcomes')
    blocks = Counter(tuple(v) for v in first.values())
    check(blocks=={(78,78):2230,(78,91):146}, 'first blocks')
    return dict(states=len(rows),**stats,first78Both=blocks[78,78],first91FromAmber=blocks[78,91],
                successful=b.frames(sorted(clear)))


def study_box(raw,shots,box):
    hits = {}
    for key,(p,q),blank in raw:
        entry = b.clip(p,q,box)
        back = b.clip(q,p,box)
        check(bool(entry)==bool(back), 'one-way clip')
        if not entry:
            continue
        check(all(math.dist(a,z)<1e-10 for a,z in zip(entry,reversed(back))), 'reverse points')
        spare = [1000*sorted(min(t-a,d-t) for t,(a,d) in zip(v,box,strict=True))[1] for v in entry]
        hits[key] = (entry,spare,blank)
    check(not any(b.clip(p,q,box) or b.clip(q,p,box) for p,q in shots), 'pulse through trim')
    return hits


def compare_shape(raw,shots,pair):
    source,packed = pair
    check(w.packed(source)==packed, 'packed coordinates')
    a,z = [study_box(raw,shots,box) for box in pair]
    check(a.keys()==z.keys(), 'precision-dependent marker')
    def margin(rows):
        return [min(((r[1][side],*key) for key,r in rows.items()),default=None) for side in (0,1)]
    def serial(rows):
        return [list(item) if item else None for item in margin(rows)]
    marks = sorted(k for k,(_,_,blank) in a.items() if blank)
    prior = sorted(a.keys()-set(marks))
    return dict(boxes=pair,new=len(marks),alreadyMarked=len(prior),added=b.frames(marks),
                repeat=b.frames(prior),minSourceMm=serial(a),minPackedMm=serial(z)),a,z


def trials(raw,shots):
    profiles = dict(south=(6.713,1.891,-20.31,.014,.168,.006),
                    northB=(6.700,1.504,-19.89,.014,.580,.006),
                    northC=(6.702,1.364,-19.89,.008,.300,.006),
                    northD=(6.700,1.504,-19.89,.010,.580,.006))
    for width in range(8,25,2):
        profiles['south'+str(width)] = (6.713,1.891,-20.31,width/1000,.168,.006)
    profiles.pop('south')
    out = {}
    for key,values in profiles.items():
        box = [[p-d/2,p+d/2] for p,d in zip(values[:3],values[3:],strict=True)]
        out[key] = compare_shape(raw,shots,[box,w.packed(box)])[0]
    return out


def precision(lines,tests,raw,shots):
    old = gz(PREV/'precision.json.gz')['after']
    stats,templates,markers = {},{},set()
    for name,pair in tests['bands'].items():
        if name in old['bands']:
            check(old['bands'][name]==pair, 'earlier tie moved')
            continue
        measures,a,z = compare_shape(raw,shots,pair)
        stats[name] = measures
        templates[name] = dict(source=a,packed=z)
        markers.update(key for key,(_,_,blank) in a.items() if blank)
    witness = set()
    for row in tests['rows']:
        name = row['name']
        if name in old['bands']:
            continue
        key = row['label'],row['t']
        witness.add((name,key))
        for kind in ('source','packed'):
            endpoints,spare,_ = templates[name][kind][key]
            for hit,point,gap in zip(row[kind],endpoints,spare,strict=True):
                check(math.dist(hit['at'],point)<1e-10 and abs(hit['spareMm']-gap)<1e-7,
                      'triangle and interval disagree')
    check(witness=={(name,key) for name,values in templates.items() for key in values['source']},
          'triangle count')
    check([r for r in tests['rows'] if r['name'] in old['bands']]==old['rows'], 'old tie contacts')
    check(len(old['rows'])==364 and len(witness)+364==len(tests['rows']), 'duplicate hit')
    check(len(lines['contacts78'])==len(tests['casts'])==2376, 'crossing count')
    for row,(label,tick,forward,reverse) in zip(lines['contacts78'],tests['casts'],strict=True):
        check([label,tick]==row[:2] and [r[0] if r else None for r in row[4:]]==forward[:2],
              'forward face mismatch')
        check(forward[1]==forward[2] and reverse[1]==reverse[2], 'packed first face mismatch')
        check([x is None for x in forward]==[x is None for x in reverse], 'reverse mismatch')
    expected = dict(segments=118043,clear=94668,box=2376,marked=2376-lines['remaining'],
                    unmarked=lines['remaining'],clearHits=0,damageTests=4092)
    check(tests['counts']==expected, 'visibility and damage counts')
    return stats,markers


SOURCES = ('lines','parcel','direct','inspect','supplement','post','first','glass')


def prior_rooms():
    return dict(direct=gz(ARCH/'bluewire/routes/direct.json.gz'),
                supplement=gz(ARCH/'northreed/routes/supplement.json.gz'),
                post=gz(PREV/'post.json.gz'))


def validate_stamps(editions,records,lines,tests,older,glass,first,parcel):
    prior = read(PREV/'comparison.json')
    for phase,tag in TAGS.items():
        edition = editions[phase]
        check(edition['release']==tag and edition['torso']==prior['editions']['after']['torso'],
              'torso positions')
        expected = {name:receipt(f.stamped(record,name,edition)) for name,record in records.items()}
        stamp = dict(server=edition['serverSha256'],mapRevision=edition['mapRevision'])
        for key,attacks in {**older,'glass':glass}.items():
            expected[key] = receipt(dict(stamp,attacks=attacks))
        expected.update(lines=receipt(lines[phase]),inspect=receipt(tests[phase]),
                        parcel=receipt(dict(stamp,visits=parcel)),
                        first=receipt(dict(revision=stamp['mapRevision'],assembly=stamp['server'],
                                           results=first)))
        check(edition['hashes'].keys()==expected.keys(), 'missing evidence')
        for key,value in expected.items():
            check(value==edition['hashes'][key],tag+' changed '+key)


def compare(dest,editions):
    records = f.baseline()
    prior = read(PREV/'comparison.json')
    older = prior_rooms()
    glass = gz(dest/'glass.json.gz')
    base = read(k.HERE/'glass.json')
    first = base['records']['results']
    parcel = gz(ARCH/'fanlight/routes/after-parcel.json.gz')['visits']
    tests = gz(dest/'precision.json.gz')
    before = gz(PREV/'lines.json.gz')
    after = gz(dest/'lines.json.gz')
    lines = dict(before=before,after=after)
    validate_stamps(editions,records,lines,tests,older,glass,first,parcel)
    check(edition_id(editions['before'])==[base['records']['assembly'],base['records']['revision']],
          'prior server identity')
    check(edition_id(editions['after'])!=edition_id(editions['before']), 'same build')
    check(f.routes(dict(visits=parcel))==prior['delivery'],'delivery route')
    check(before['directed']==after['directed']==prior['pulses'] and
          not after['directed']['blockedByMesh'] and f.w.intercepts(WICK)==prior['intercepts'],
          'previous recipients')
    check(before['story']==after['story'], 'tour changed')
    check(tests['before']['priorHash']==tests['after']['priorHash'], 'first 304 faces changed')
    check(before['frame']['faces']==304 and before['frame']['triangles']==592, 'source frame')
    raw = list(w.segments(before,records))
    shots = g.success(records['cerulean-contact.json'],sum(older.values(),[]))+list(g.hits(glass))
    check(len(shots)==4092, 'damaging shots')
    coverage = {}
    for phase,doc in lines.items():
        reference = gz(ARCH/'fanlight/routes/before-lines.json.gz')
        coverage[phase],_ = f.validate_lines(reference,doc)
        stats,marked = precision(doc,tests[phase],raw,shots)
        if phase=='before':
            check(not stats and not marked and coverage[phase]==prior['frame']['after'], 'Filigree geometry')
    check(after['frame']==dict(before['frame'],faces=304+6*len(stats),triangles=592+12*len(stats)),
          'additional geometry')
    changed,overlap = [],[]
    for a,z in zip(before['contacts78'],after['contacts78'],strict=True):
        check(a[:5]==z[:5], 'shaft or enclosure changed')
        if a[5]!=z[5]:
            check(z[5] and z[5][0]>=304, 'old marker removed')
            (overlap if a[4] or a[5] else changed).append(tuple(a[:2]))
    check(set(changed)==marked and len(changed)==1158-coverage['after']['missed'], 'new coverage')
    first_by_key = {tuple(row[:2]):q for row,q in zip(before['contacts78'],first,strict=True)}
    for a,z in zip(tests['before']['casts'],tests['after']['casts'],strict=True):
        check(a[:2]==z[:2], 'reordered ray')
        for x,y in zip(a[2:],z[2:],strict=True):
            check(x[0]==y[0] and (x[1]==y[1] or y[1]>=304), 'old shaft or frame moved')
    controls = [v for group in tests['after']['bands'].values() for v in group]
    check(n.extra_pulses(older['direct'],controls)==prior['extraShots'], 'direct shots')
    for key in ('supplement','post'):
        values = n.extra_pulses(older[key],controls)
        check(all(prior[key][k]==v for k,v in values.items()), 'nearby shots')
    check(prior['supplement']['intended']+prior['post']['intended']==224, 'nearby damage')
    wider = rooms(glass,records,before,first)
    lookup = {(r['label'],r['tick']):r for r in glass}
    frame = {tuple(row[:2]):row[5] for row in after['contacts78']}
    windows = {}
    for c,a,start,end in EXTRA:
        for mark in ('AB','BA'):
            label = f'C{c}/A{a} '+mark
            windows[label] = [dict(tick=t,first=first_by_key.get((label,t)),frame=frame.get((label,t)),
                                   hit=lookup[label,t]['cyanToAmber']['pulseReaches'])
                              for t in range(start,end+1)]
    gauges = trials(raw,shots)
    chosen = gauges['south16']
    check(set(stats)=={'upright304'} and stats['upright304']['boxes'][1]==chosen['boxes'][1],
          'selected mesh width')
    check(len(marked)==8 and len(overlap)==2 and b.frames(sorted(changed))==chosen['added']
          and b.frames(sorted(overlap))==chosen['repeat'], 'unexpected marker coverage')
    check(all(first_by_key[key]==[78,78] for key in marked), 'earlier obstruction')
    retained = {k:prior[k] for k in ('routes','patrols','guideSteps','delivery','arrivals','positions',
                                     'roomShots','pulses','intercepts','extraShots','supplement','post')}
    return dict(editions=editions,coverage=coverage,glass=wider,markers=stats,windows=windows,
                added=b.frames(sorted(changed)),overlap=b.frames(sorted(overlap)),
                firstLampBoth=sum(first_by_key[key]==[78,78] for key in changed),
                shotsTested=len(shots),**retained),gauges


def edition_id(edition):
    return [edition['serverSha256'],edition['mapRevision']]


def seal(dest):
    dest.mkdir(exist_ok=True,parents=True)
    editions,tests = {},{}
    for phase in TAGS:
        raw = read(SEALED/(phase+'-cerulean.json'))
        stamp = {k:raw[k] for k in ('release','mapRevision','serverSha256')}
        hashes = {}
        for key in f.baseline():
            get = gz if key.endswith('.gz') else read
            hashes[key] = receipt(get(SEALED/(phase+'-'+key)))
        for key in SOURCES:
            data = read(WORK/f'{phase}-{key}.json')
            hashes[key] = receipt(data)
            if key=='inspect':
                tests[phase] = data
            if phase=='after' and key in ('lines','glass'):
                pack(dest/f'{key}.json.gz',data if key=='lines' else data['attacks'])
        editions[phase] = dict(stamp,hashes=hashes,torso=file_hash(WORK/(phase+'-torso.json')))
    pack(dest/'precision.json.gz',tests)
    report,gauges = compare(dest,editions)
    save(dest/'comparison.json',report)
    save(dest/'gauges.json',gauges)
    verify(dest)


def verify(dest):
    report = read(dest/'comparison.json')
    check(compare(dest,report['editions'])==(report,read(dest/'gauges.json')), 'archive drift')
    print(report['coverage'])
    print('Added',report['added'],'overlap',report['overlap'])
    print('Damage records',report['shotsTested'],'new room attempts',report['glass']['attempts'])


if __name__=='__main__':
    op = sys.argv[1]
    arg = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else HERE
    if op in TAGS:
        capture(arg,op)
        inspect_scene(arg,op)
    elif op=='verify':
        verify(arg)
    elif op=='seal':
        seal(arg)
    else:
        raise ValueError(op)
