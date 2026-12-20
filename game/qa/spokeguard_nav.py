"""Replay the Goldspoke controls and compare passage along the two workshop fixtures."""
import argparse
import gzip
import json
from pathlib import Path
import sys

import goldspoke_nav as gold
from goldspoke_nav import read, require, fingerprint, run, save, QA


def original(label):
    body=json.loads(gzip.decompress((gold.ARCHIVE/(label+'.json.gz')).read_bytes()))
    require(fingerprint(body)==read(gold.ARCHIVE/'comparison.json')['ledgers'][label],'Goldspoke '+label)
    return body


def capture(work,publications,origin):
    for phase,pub,name in zip(gold.PHASES,publications,('Goldspoke','Spokeguard')):
        run(sys.executable,'-B',QA/'ParallaxArrivals/run.py',phase,pub,work/'native',name,'--world','frostwheel')
    run(sys.executable,'-B',QA/'station_walk_check.py',origin,'--channel','chrome',
        '--evidence',work/'walk','--world','montreal')
    for phone in (False,True):
        gold.field(origin,work,phone)


def compare(data):
    native=data['native']
    before,after=native['publications']
    prior=original('native')
    require(before==prior['publications'][1] and before['mapRevision']!=after['mapRevision'],'Paired release')
    require(dict(prior,publications=native['publications'])==native,'Native history')
    for p,phase in zip((before,after),gold.PHASES):
        assets=data['files'][phase]
        require(assets['server']==p['serverSha256'] and assets['common']==original('files')['after']['common'],
                'Changed route or layout')
    turns={}
    for device in ('keyboard','touch'):
        driver=data['guide-'+device]
        gold.verify_stops(driver)
        old=original('after-guide-'+device)
        require(dict(old,feet=driver['feet'])==driver,'Guide controls '+device)
        path=data[device]
        require(path['revision']==after['mapRevision'] and path['device']==device,'Wrong live map')
        turns[device]=gold.verify_path(path)
    aisle=data['aisle']
    require(aisle['low']==22 and aisle['high']==23.51 and aisle['radius']==.45,'Aisle limits')
    rows=aisle['rows']
    require(len(rows)==len({(r['hz'],r['pace'],r['reverse'],r['x']) for r in rows})==96,'Missing aisle runs')
    require(all(r['blocked']==(r['x']<22 or r['x']>23.51) for r in rows),'Aisle changed')
    require(sum(r['blocked'] for r in rows)==24,'Missing negative controls')
    shapes=data['surfaces']
    for key,shape in zip(('stand','bench'),shapes):
        block=aisle[key]
        (x0,x1),(y0,y1),(z0,z1)=shape['bounds']
        require(shape['id']==block['id'] and block['x']-block['w']/2<=x0<=x1<=block['x']+block['w']/2
                and 0<=y0<=y1<=block['h'] and block['z']-block['d']/2<=z0<=z1<=block['z']+block['d']/2,
                'Fixture clearance')
    trips=original('returns')['trips']
    seats=original('seats')['doorReturns']
    require(data['shared']['returns']==fingerprint(gold.plain(original('returns'))) and
            data['shared']['seats']==fingerprint(gold.plain(original('seats'))),'Movement history')
    return dict(publications=native['publications'],extended=turns,aisle=dict(
        clear=72,blocked=24,ticks=sum(r['ticks'] for r in rows),surfaces=shapes),
        circuits=dict(playerTicks=sum(t['totalTicks'] for t in trips),trips=len(trips),
            routes=sum(len(t['routes']) for t in trips),doorReturns=sum(len(s['doors']) for s in seats),
            coverReturns=sum(len(s['shelterReturns']) for s in seats),patrol=native['patrolLegs'],
            positions=native['samples'],assignments=native['arrivalFirsts']['races']),
        evidence={k:fingerprint(v) for k,v in data.items()})


def seal(work,publications,dest):
    gold.source_receipts(work,publications)
    for phase,pub in zip(gold.PHASES,publications):
        extra=[work/'surfaces.json'] if phase=='after' else []
        run('node',QA/'spokeguard_nav.mjs',pub,work/(phase+'.json'),*extra)
    require((work/'before.json').read_bytes()==(work/'after.json').read_bytes(),'Different aisle traces')
    source=work/'native/sealed'
    shared={}
    for key in ('seats','returns'):
        old,new=[gold.plain(read(source/(p+'-frostwheel-'+key+'.json'))) for p in gold.PHASES]
        require(old==new,key+' changed')
        shared[key]=fingerprint(old)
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
    verify(dest)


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
    parser.add_argument('--origin',default='http://127.0.0.1:7042')
    parser.add_argument('--publications',nargs=2,type=Path,
                        default=[Path('.local-check/goldspoke-loft'),Path('.local-check/spokeguard-tools')])
    args=parser.parse_args()
    if args.mode=='capture':
        capture(args.path,args.publications,args.origin)
    elif args.mode=='seal':
        seal(args.path,args.publications,args.out or args.path/'report')
    else:
        verify(args.path)
