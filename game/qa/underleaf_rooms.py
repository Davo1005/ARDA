"""Compare signed Rain Gardens movement, damage and 20 Hz rival presentation."""
import argparse
import gzip
import hashlib
import itertools
import json
import math
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT/'game/verification/arda-worlds/sunshower/native'
PAIRS = ('a7>c6', 'c6>a7')
MODELS = ('wayfinder', 'fitter')
STANCES = ('SS','SC','CS','CC')
WALKS = ('both','solo','opposed')
STEPS = ('forward','back')
AIMS = ('101','mirror')


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix=='.gz' else raw)


def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def play(phase, publication, work):
    out = work/phase
    out.mkdir(parents=True,exist_ok=True)
    for i,(project,script,dest) in enumerate((
        ('sunshower_route/Sunshower.csproj','sunshower_route/poses.mjs',out/'original'),
        ('underleaf_rooms.csproj','underleaf_rooms.mjs',out)
    )):
        binary = work/f'bin{i}-{phase}'
        subprocess.run(['dotnet','build',str(HERE/project),'-c','Release',
                        '--artifacts-path',str(work/f'obj{i}-{phase}'),'-o',str(binary),
                        f'-p:GameDir={publication}','-v:q'],cwd=ROOT,check=True)
        subprocess.run(['dotnet',str(binary/'BotNavigationChecks.dll'),str(publication),str(dest)],
                       cwd=ROOT,check=True)
        subprocess.run(['node',str(HERE/script),str(publication),str(dest)],cwd=ROOT,check=True)
    controls(out)


def omit(data,*keys):
    return {k:v for k,v in data.items() if k not in keys}


def controls(out):
    """The world and server IDs can advance independently of the native measurements."""
    old = out/'original'
    native, poses = read(old/'native.json'), read(old/'poses.json')
    prior = read(PRIOR/'native.json')
    check(omit(native,'mapRevision','serverSha256')==omit(prior,'mapRevision','serverSha256'),
          'Sunshower inputs, static results, movement or damage changed')
    check(omit(poses,'revision')==omit(read(PRIOR/'poses.json.gz'),'revision'),
          'Sunshower animation history or presentation changed')
    expected=read(PRIOR/'summary.json')
    summary=read(old/'summary.json')
    check(all(summary[k]==expected[k] for k in ('selected','first','trials','staticAt','staticHits',
                                                'motionHits','staticShots','motionFrames','accepted')),
          'Sunshower shot summary changed')
    current=read(out/'native.json')
    check((native['mapRevision'],native['serverSha256'])==(current['mapRevision'],current['serverSha256']),
          'Original and additional tests used different publications')
    return {k:summary[k] for k in ('staticShots','staticHits','motionFrames','motionHits','accepted','selected')}


def inspect(native, feed):
    check(native['mapRevision']==feed['revision'] and native['key']=='rain-gardens', 'Wrong feed')
    check(native['accepted']==len(feed['poses'])==len(feed['labels'])==4416,'Incomplete test')
    check(len(native['tracks'])==96 and native['tickRate']==60,'Incorrect schedule')
    check((native['west'],native['north'])==(-17.75,13.497),'Corner moved')
    windows={}
    total=0
    for pair,model,stance,mode,step in itertools.product(PAIRS,MODELS,STANCES,WALKS,STEPS):
        actor,peer=pair.split('>')
        track='/'.join((pair,model,stance,mode,step))
        rows=native['tracks'][track]
        check([r['tick'] for r in rows]==list(range(-6,23)),track)
        sign=1 if step=='forward' else -1
        other=sign if mode=='both' else 0 if mode=='solo' else -sign
        for row in rows:
            t=row['tick']
            for key,direction in (('source',sign),('target',other)):
                p=row[key]
                home=native['home'][model][p['id']]
                dx,dz=p['x']-home['x'],p['z']-home['z']
                expected=direction*((t-11)*.05 if t>=0 else -.7+(t+6)**2/240)
                check(p['grounded'] and p['wallContactSequence']==0 and p['activeSlot']==19 and
                      abs(dx-expected*native['crossX'])<1e-8 and abs(dz-expected*native['crossZ'])<1e-8,
                      'Unexpected position or contact at '+track)
        for aim in AIMS:
            name=track+'/'+aim
            hits=[]
            for row in rows[6:]:
                tick=row['tick']
                key=name+'/'+str(tick)
                shot=row['shots'][aim]
                label=feed['labels'][key]
                pose=feed['poses'][key]
                source=pose['camera']
                crew={p['id']:p for p in pose['actors']}
                check(len(crew)==15 and set(crew)==set(native['home'][model])-{actor},'Roster at '+key)
                check(source==dict(row['source'],yaw=shot['yaw']) and pose['target']==peer,
                      'Camera at '+key)
                for member,p in crew.items():
                    if member==peer:
                        check(all(p[k]==v for k,v in row['target'].items()),'Rival pose at '+key)
                    else:
                        check(p==native['home'][model][member],'Moved bystander at '+key)
                visual=pose['presented']
                lag=other*min(150,112.5+12.5*tick)
                check(label['lagMm']==lag and visual['id']==peer and
                      all(abs(1000*(crew[peer][d]-visual[d])-lag*native['cross'+d.upper()])<1e-6
                          for d in ('x','z')),'20 Hz drift at '+key)
                check(pose['timeMs']==4500+(tick-11)*1000/60,'Animation clock at '+key)
                gap=1000*(source['z']+(native['west']-source['x'])/math.tan(shot['yaw'])-native['north'])
                check(abs(gap-shot['gapMm'])<=1e-6 and label['gapMm']==shot['gapMm'] and
                      shot['pulse']==label['pulse']==(gap>0)==(shot['contactDistance'] is None) and
                      shot['victim']==label['victim']==(peer if gap>0 else None),
                      'Native damage and corner disagree at '+key)
                if shot['pulse']:
                    hits.append(tick)
            check(not hits or hits==list(range(hits[0],hits[-1]+1)), 'Split contact at '+name)
            bounds=[hits[0],hits[-1]] if hits else []
            total+=len(hits)
            group='/'.join((pair,mode,step,aim))
            check(windows.setdefault(group,bounds)==bounds,'Model or stance changed contact at '+name)
    for pair,mode,aim in itertools.product(PAIRS,WALKS,AIMS):
        forward=windows['/'.join((pair,mode,'forward',aim))]
        reverse=windows['/'.join((pair,mode,'back',aim))]
        check(reverse==[22-t for t in reversed(forward)],'Non-reciprocal step')
    check(total==1072 and windows['a7>c6/both/forward/101']==[11,22] and
          windows['c6>a7/both/forward/101']==[19,22] and windows['c6>a7/both/forward/mirror']==[13,22],
          'Reference windows changed')
    return dict(accepted=native['accepted'],hits=total,tracks=len(native['tracks']),
                shotSeries=len(windows)*8,windows=windows)


def seal(work,destination):
    destination.mkdir(exist_ok=True,parents=True)
    signatures=[]
    for phase in ('before','after'):
        data=work/phase
        control=controls(data)
        native,feed=read(data/'native.json'),read(data/'poses.json')
        result=inspect(native,feed)
        if phase=='before':
            previous=native,feed
        else:
            check(omit(native,'mapRevision','serverSha256')==omit(previous[0],'mapRevision','serverSha256'),
                  'Candidate motion or native damage differs')
            check(omit(feed,'revision')==omit(previous[1],'revision'),'Candidate client samples differ')
        signatures.append(dict(phase=phase,revision=native['mapRevision'],serverSha256=native['serverSha256'],
                               posesSha256=hash_file(data/'poses.json'),nativeSha256=hash_file(data/'native.json')))
    for key in ('poses','native'):
        path=destination/(key+'.json.gz')
        path.write_bytes(gzip.compress((work/'after'/(key+'.json')).read_bytes(),compresslevel=9,mtime=0))
    summary=dict(publications=signatures,original=control,additional=result,
                 totalAccepted=control['accepted']+result['accepted'],
                 totalHits=control['motionHits']+control['staticHits']+result['hits'])
    (destination/'comparison.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf8')
    verify(destination)


def verify(out):
    report=read(out/'comparison.json')
    data={}
    for key in ('poses','native'):
        raw=gzip.decompress((out/(key+'.json.gz')).read_bytes())
        check(hashlib.sha256(raw).hexdigest()==report['publications'][1][key+'Sha256'],'Bad '+key+' hash')
        data[key]=json.loads(raw)
    check(inspect(data['native'],data['poses'])==report['additional'],'Different shot windows')
    historical=read(PRIOR/'summary.json')
    check(all(historical[k]==v for k,v in report['original'].items()),'Reference controls')
    check(report['totalAccepted']==12456 and report['totalHits']==3784,'Unexpected totals')
    print('Verified 8,040 original and 4,416 new room probes, 96 walks, two models and four stance pairs.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase',choices=('before','after','seal','verify'))
    parser.add_argument('source',type=Path)
    parser.add_argument('output',nargs='?',type=Path)
    args=parser.parse_args()
    if args.phase=='verify':
        verify(args.source)
    elif args.output is None:
        parser.error('Expected publication and workspace or workspace and archive directory')
    elif args.phase=='seal':
        seal(args.source,args.output)
    else:
        play(args.phase,args.source.resolve(),args.output.resolve())
