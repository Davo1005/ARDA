"""Pair live Frostwheel guide, station return, workshop aisle and room controls."""
import argparse
import gzip
import json
from pathlib import Path
import sys

import goldspoke_nav as gold
from goldspoke_nav import QA, read, require, fingerprint, run, save

PRIOR=gold.ARCHIVE.parents[1]/'spokeguard/routes'


def previous(label):
    body=json.loads(gzip.decompress((PRIOR/(label+'.json.gz')).read_bytes()))
    require(fingerprint(body)==read(PRIOR/'comparison.json')['evidence'][label],'Prior evidence '+label)
    return body


def compare(data):
    ref=read(PRIOR/'comparison.json')
    native=data['native']
    start,end=native['publications']
    require(start==ref['publications'][1] and start['mapRevision']!=end['mapRevision'],'Publication pair')
    require(dict(previous('native'),publications=[start,end])==native,'Race or return change')
    require(data['shared']==previous('shared'),'Changed native seat or return')
    require(data['aisle']==previous('aisle'),'Changed aisle')
    require(data['files']['before']==previous('files')['after'],'Baseline package')
    require(data['files']['after']['server']==end['serverSha256'] and
            data['files']['after']['common']==data['files']['before']['common'],'Walk inputs')
    turns={}
    for device in ('keyboard','touch'):
        guide=data['guide-'+device]
        gold.verify_stops(guide)
        require(dict(previous('guide-'+device),feet=guide['feet'])==guide,'Guide logic')
        path=data[device]
        require(path['revision']==end['mapRevision'] and path['device']==device,'Wrong tour')
        turns[device]=gold.verify_path(path)
    require(len(data['surfaces'])==2,'Two separate fixtures')
    for i,tag in enumerate(('stand','bench')):
        b=data['aisle'][tag]
        f=data['surfaces'][i]
        (x0,x1),(y0,y1),(z0,z1)=f['bounds']
        require(f['id']==b['id'] and f['excessMetres']<1e-12 and
                0<=y0<=y1<=b['h'] and x0>=b['x']-b['w']/2-1e-12 and x1<=b['x']+b['w']/2+1e-12
                and z0>=b['z']-b['d']/2-1e-12 and z1<=b['z']+b['d']/2+1e-12,'Relief crosses '+tag)
        require((f['faces'],f['vertices'])==((98,176),(102,180))[i],'Plate coverage')
    return dict(publications=native['publications'],circuits=ref['circuits'],extended=turns,
                aisle=dict(ref['aisle'],surfaces=data['surfaces']),
                evidence={k:fingerprint(v) for k,v in data.items()})


def seal(work,pubs,dest):
    gold.source_receipts(work,pubs)
    source=work/'native/sealed'
    shared={}
    for name in ('seats','returns'):
        a,b=[gold.plain(read(source/(phase+'-frostwheel-'+name+'.json'))) for phase in gold.PHASES]
        require(a==b,name)
        shared[name]=fingerprint(a)
    for phase,pub in zip(gold.PHASES,pubs):
        run('node',QA/'spokeguard_nav.mjs',pub,work/(phase+'.json'))
    require((work/'before.json').read_bytes()==(work/'after.json').read_bytes(),'Different aisle traces')
    run('node',QA/'ferrule_nav.mjs',pubs[1],work/'after.json',work/'surfaces.json')
    save(work/'shared.json',shared)
    files={k:work/(k+'.json') for k in ('keyboard','touch','surfaces','files','shared')}
    files.update({'guide-keyboard':work/'walk/walk.json','guide-touch':work/'walk/portrait/walk.json',
                  'native':source/'comparison.json','aisle':work/'after.json'})
    raw={k:v.read_bytes() for k,v in files.items()}
    report=compare({k:json.loads(v) for k,v in raw.items()})
    dest.mkdir(exist_ok=True,parents=True)
    for k,v in raw.items():
        (dest/(k+'.json.gz')).write_bytes(gzip.compress(v,mtime=0))
    save(dest/'comparison.json',report)


def verify(dest):
    report=read(dest/'comparison.json')
    data={k:json.loads(gzip.decompress((dest/(k+'.json.gz')).read_bytes())) for k in report['evidence']}
    require(compare(data)==report,'Saved comparison')
    print(report['circuits'],report['extended'],report['aisle']['ticks'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['capture','seal','verify'])
    parser.add_argument('path',type=Path)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--origin',default='http://127.0.0.1:7052')
    parser.add_argument('--publications',nargs=2,type=Path,
                        default=[Path('.local-check/spokeguard-tools'),Path('.local-check/ferrule-rack')])
    args=parser.parse_args()
    if args.mode=='capture':
        for phase,pub,name in zip(gold.PHASES,args.publications,('Spokeguard','Ferrule')):
            run(sys.executable,'-B',QA/'ParallaxArrivals/run.py',phase,pub,args.path/'native',name,'--world','frostwheel')
        run(sys.executable,'-B',QA/'station_walk_check.py',args.origin,'--channel','chrome',
            '--evidence',args.path/'walk','--world','montreal')
        for phone in (False,True):
            gold.field(args.origin,args.path,phone)
    elif args.mode=='seal':
        target=args.out or args.path/'report'
        seal(args.path,args.publications,target)
        verify(target)
    else:
        verify(args.path)
