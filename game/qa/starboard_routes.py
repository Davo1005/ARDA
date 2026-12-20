"""Starboard. Test the Spindle Quay market windbreak and the two quay returns."""
import json
import subprocess
import sys
from pathlib import Path

import tideguard_routes as tg
from tideguard_routes import sail, BASE, QA, ARCH, FIELDS, GUARD, check, gz, pack, file_hash, receipt, save, read

WORK = QA.parents[1]/'.local-check/starboard-routes'
TIDE = ARCH/'tideguard/routes'
DEST = ARCH/'starboard/routes'
tg.WORK = sail.WORK = WORK
PHASES = {'before':'Filigree','after':'Starboard'}
TRIALS = [[740,h] for h in (600,620,640,650,651,652,660,680,690,691,692,693,694,695,700,720,740,750)]
TRIALS += [[lo,1440-lo] for lo in (800,840,880,900,940,980)]
CHOSEN = [740,695]

def native(pub,phase):
    sail.native(pub,phase)
    sail.east(pub,phase)
    data = {k:read(WORK/f'{phase}-{k}.json') for k in FIELDS}
    revision = data['local'].pop('mapRevision')
    server = data['local'].pop('server')
    check(revision==data['return'].pop('revision') and
          server==data['return'].pop('serverSha256')==data['east'].pop('assembly'), 'build receipts')
    stamps = dict(revision=revision,server=server)
    save(WORK/f'{phase}-build.json',dict(stamp=stamps,receipts={k:receipt(v) for k,v in data.items()}))
    check(all(data[k]==gz(BASE/(k+'.json.gz')) for k in FIELDS if k!='east'), 'Sailcloth regression')
    print(phase,stamps,flush=True)
    tg.fine(pub,phase)
    tg.props(pub,phase)
    measure(pub,phase,TRIALS if phase=='before' else [])


def measure(pub,phase,sizes):
    lib = (QA/'CeruleanArrivals/lantern.mjs').read_text(encoding='utf8')
    script = lib[:lib.index('const folder=')].replace('lisbon','cape-town')
    mesh = (QA/'sailcloth_routes.mjs').read_text(encoding='utf8')
    script += mesh[:mesh.index('console.log(')].replace(
        '"quay-sailmakers"]','"quay-sailmakers","quay-tide-guards","quay-tide-gauge"]').replace(
        'hit:triangle(a,b,c)','xyz:[a,b,c],hit:triangle(a,b,c)').replace(
        'hit:triangle(p[0],p[j-1],p[j])','xyz:[p[0],p[j-1],p[j]],hit:triangle(p[0],p[j-1],p[j])')
    dest = WORK/'sweep.mjs'
    dest.write_text(script+(QA/'starboard_routes.mjs').read_text(encoding='utf8'),encoding='utf8')
    out = json.loads(subprocess.check_output(['node',dest,pub,WORK/(phase+'-local.json'),
                     WORK/(phase+'-rays.json'),WORK/(phase+'-fine.json'),json.dumps(sizes)]))
    save(WORK/(phase+'-sweep.json'),out)
    print(phase,out['market']['height'],out['focused'],out['others'],out['failures'][:6])
    return out


def check_trials(study):
    prior,current = study['before'],study['after']
    check(prior['quay']==current['quay'] and not current['trials'], 'quay geometry change')
    for survey in study.values():
        check(survey['count']==1360+2368+216 and not survey['failures'], 'packed scene')
        check((survey['focused'],survey['others'])==(29680,93360), 'market separation')
        market = survey['market']
        for mode in ('source','packed'):
            check(not any(market[mode].values()), 'changed market contact')
            offsets = market[mode+'Offsets']
            check(offsets==[dict(a=a,b=b,grid=29608,missed=0,blocked=0)
                            for a in (0,.03,.04) for b in (0,.03,.04)], 'offset tests')
    passing = []
    for dimensions,row in zip(TRIALS,prior['trials'],strict=True):
        base,height = dimensions
        check((row['base'],row['height'])==(base,height), 'trial dimensions')
        check(row['overhangMm']==(10.8 if base==980 else 0), 'paint extent')
        check(row['source']==row['packed'], 'trial packing')
        low = base+height<=1391
        room = 18 if low else 16 if base+height<=1400 else 8 if base+height<=1420 else 2 if base+height<=1431 else 0
        check(row['source']==dict(gridMiss=7010 if low else 0,openHit=0,signedMiss=74 if low else 0,
                                  roomMiss=room,clearHit=0,other=0), 'trial crossings')
        if base==740 and not room:
            passing.append(height)
        if dimensions==[740,750] or dimensions==CHOSEN:
            actual = prior['market'] if dimensions==[740,750] else current['market']
            check(all(v==actual[k] for k,v in row.items()), 'isolated mesh differs from release')
    check(min(passing)==692 and CHOSEN in TRIALS, 'first passing height')
    return min(passing)


def heights(detail):
    # Measure the most demanding standing shot on the collision boundary
    # and the inside sheet. Coordinates follow the slope of the market ramp.
    ways = [v['shot'] for v in detail['cases'] if v['shot']['roomTest'] and
            v['shot']['name']=='market-rail' and not v['shot']['low'] and
            not v['shot']['otherLow'] and v['shot']['cModel']==v['shot']['aModel']=='wayfinder']
    check(len(ways)==2, 'both high casts')
    result = []
    for r in ways:
        a,b = r['start'],r['end']
        def crossing(z):
            t = (z-a[2])/(b[2]-a[2])
            u = -14.2-a[0]-t*(b[0]-a[0])
            check(0<t<1 and 0<u<1.6, 'outside market span')
            mm = 1000*(a[1]+t*(b[1]-a[1])-u/3)-CHOSEN[0]
            return dict(z=z,u=u,aboveBaseMm=mm,spareMm=CHOSEN[1]-mm)
        result.append(dict(reverse=r['reverse'],outer=crossing(-7.920),skin=crossing(-7.919)))
    check(all(691<r['outer']['aboveBaseMm']<r['skin']['aboveBaseMm']<692 for r in result),
          'upper boundary')
    return result


def approaches(data):
    visits = data['visits']
    check(len(visits)==32 and all(q['plans']==1 and not q['contacts'] and not q['touches']
          for q in visits), 'current visitor controls')
    prior = gz(BASE/'east.json.gz')['visits']
    for a,b in zip(prior,visits,strict=True):
        check(all(a[k]==b[k] for k in ('target','team','slot','world')), 'visitor identity')
        check((a==b)==(b['target']=='harbour-sail-repair-loft'), 'post-Caprail navigation')
    return dict(visits=32,contacts=0,plansPerVisit=1,historicalTouches=sum(a['contacts'] for a in prior))


def report(dest,builds,native_hashes,fine_sha):
    historical = read(TIDE/'comparison.json')
    old = gz(TIDE/'geometry.json.gz')
    prior = gz(TIDE/'extra.json.gz')
    new = gz(dest/'geometry.json.gz')
    detail = gz(dest/'extra.json.gz')
    study = read(dest/'sweep.json')
    visitors = gz(dest/'east.json.gz')
    check(set(builds)==set(PHASES.values()) and
          builds['Filigree']['revision']!=builds['Starboard']['revision'], 'publication revisions')
    ledgers = {k:gz(BASE/(k+'.json.gz')) for k in FIELDS if k!='east'}
    ledgers['east'] = visitors
    check(native_hashes=={k:receipt(v) for k,v in ledgers.items()}, 'route ledger hashes')
    check(fine_sha==historical['fullFineSha'], 'full precision grid and room shots')
    check(detail=={k:prior[k] for k in ('runs','cases')}, 'fine contacts or sight')
    fine = tg.recount(dict(prior,**detail),new)
    original = tg.audit_signed(new)
    check(original==historical['original'] and fine==historical['fine'], 'coverage change')
    check(old['cameras']==new['cameras'] and old['patch']==new['patch'], 'patch view')
    for a,b in zip(old['meshes'],new['meshes'],strict=True):
        check(a['id']==b['id'] and a['faces']==b['faces'] and
              (a!=b)==(a['id']==GUARD), 'unexpected mesh change')
    changed = []
    rays = ledgers['rays']['rays']
    for i,(r,a,b) in enumerate(zip(rays,old['lines'],new['lines'],strict=True)):
        if a!=b:
            check(r['faces']==[79] and set(a)==set(b)=={GUARD}, 'nonmarket intersection')
            changed.append(i)
    accepted = [r for r in rays if r['roomTest']]
    check(len(accepted)==72 and sum(bool(r['recipient']) for r in accepted)==24, 'original recipient')
    room = [r for r in detail['cases'] if r['shot']['roomTest']]
    check(len(room)==216 and all(not r['shot']['recipient'] for r in room), 'blocked rooms')
    return dict(builds=builds,native=native_hashes,fullFineSha=fine_sha,geometrySha=receipt(new),
                extraSha=receipt(detail),sweepSha=receipt(study),original=original,fine=fine,
                controls=dict(accepted=len(accepted)+len(room),hits=24,printedBearings=len(new['cameras'])),
                firstPassingMm=check_trials(study),chosenMm=CHOSEN,wayfinder=heights(detail),
                changedMarketEntries=len(changed),approaches=approaches(visitors))


def seal(dest):
    dest.mkdir(parents=True,exist_ok=True)
    stamps = {k:read(WORK/f'{k}-build.json') for k in PHASES}
    check(stamps['before']['receipts']==stamps['after']['receipts'], 'changed routes or shots')
    builds = {tag:stamps[k]['stamp'] for k,tag in PHASES.items()}
    before = read(WORK/'before-props.json')
    after = read(WORK/'after-props.json')
    check(before.pop('added')==after['added'], 'fine triangle classification')
    check(before==gz(TIDE/'geometry.json.gz'), 'Tideguard geometry')
    fine_sha = file_hash(WORK/'before-fine.json')
    check(fine_sha==file_hash(WORK/'after-fine.json'), 'fine shot equality')
    fine = tg.intervals(read(WORK/'after-fine.json'),after.pop('added'),after['guard']['westEnds'][0])
    save(dest/'sweep.json',{k:read(WORK/f'{k}-sweep.json') for k in PHASES})
    pack(dest/'extra.json.gz',fine)
    pack(dest/'geometry.json.gz',after)
    pack(dest/'east.json.gz',dict(visits=read(WORK/'after-east.json')['visits']))
    data = report(dest,builds,stamps['before']['receipts'],fine_sha)
    save(dest/'comparison.json',data)
    verify(dest)


def verify(dest):
    data = read(dest/'comparison.json')
    check(report(dest,data['builds'],data['native'],data['fullFineSha'])==data, 'archive mismatch')
    print('Verified',data['fine'],data['approaches'],data['controls'])

if __name__=='__main__':
    op = sys.argv[1]
    folder = Path(sys.argv[2]).resolve() if len(sys.argv)>2 else DEST
    if op in PHASES:
        native(folder,op)
    elif op=='seal':
        seal(folder)
    elif op=='verify':
        verify(folder)
    else:
        raise ValueError(op)
