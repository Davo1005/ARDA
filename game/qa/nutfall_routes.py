"""Nutfall route replay and isolated market geometry controls."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
import brassline_routes as station
from goldspoke_nav import require, save, read, run, QA

legacy=station.previous
WORK=legacy.ROOT/'.local-check/nutfall-nav'
station.WORK=legacy.WORK=WORK
ARCHIVE=legacy.ROOT/'game/verification/arda-worlds'


def coil(phase,game):
    d=WORK/phase
    spec=(QA/'goldfold_checks.csproj').read_text().replace('goldfold_checks.cs','nutfall_routes.cs')
    spec=spec.replace('<Compile Include="','<Compile Include="'+QA.as_posix()+'/')
    (d/'coil.csproj').write_text(spec)
    run('dotnet','build',d/'coil.csproj','-c','Release','--artifacts-path',d/'coil-obj',
        '-o',d/'coil-bin','-p:Publication='+str(game),'-v:q')
    original=station.uncompress(ARCHIVE/'shutterfin/routes','rooms')
    (d/'source.json').write_bytes(original)
    run('dotnet',d/'coil-bin/BotNavigationChecks.dll',game,d/'source.json',d/'coil.json')


def summary(variants):
    controls=variants['base']
    old=json.loads(station.uncompress(ARCHIVE/'shutterfin/routes','rooms'))
    require(len(old['tests'])==10 and len(old['offsets'])==109,'Shutterfin controls')
    metrics={}
    for name,trial in variants.items():
        paths=trial['paths']
        require(paths.keys()==controls['paths'].keys() and len(paths)==48,'assigned goals')
        require(all(row['plans']==1 and row['wallContactSequence']==0 and row['arrived'] and
                    row['error']<.5 for row in paths.values()),'assigned arrival')
        offsets={k:row['ticks']-controls['paths'][k]['ticks'] for k,row in paths.items()}
        entry={k:row['entered']-controls['paths'][k]['entered']
               for k,row in paths.items() if not k.endswith('door')}
        require(len(entry)==32 and all(paths[k]['entered']>0 for k in entry),'deck entries')
        rows=trial['rows']
        require(rows.keys()==old['tests'].keys(),'spawn controls')
        static=opening=returns=inserted=movingHits=0
        windows={}
        for pair,row in rows.items():
            sequence=row['sequence']
            edge=row['edge']
            require(edge['yaw']==old['tests'][pair]['edge/0']['yaw'] and
                    edge['radius']==.45 and abs(edge['side'])<=edge['radius'] and
                    not row['centre']['clear'],'initial witness')
            require((edge['firstSolid']['distance']>edge['entry'])==edge['clear'],'entry vs solid')
            require([q['ms'] for q in sequence[:5]]==[0,299,300,599,600] and
                    [q['accepted'] for q in sequence[:5]]==[True,False,True,False,True],'pulse timing')
            landed=row['edge']['clear']
            require((sequence[0]['armor']==0)==landed and
                    sequence[4]['spawn']==row['initial']+int(landed),'damage and return')
            opening+=int(landed)
            if 'handoff/0' in old['tests'][pair]:
                require(len(sequence)==6 and sequence[-1]['accepted'] and sequence[-1]['ms']==600 and
                        sequence[-1]['spawn']==row['initial']+1 and row['insertedRespawn']!=landed,
                        'controlled second shooter')
                returns+=int(sequence[-1]['armor']==0)
                inserted+=int(row['insertedRespawn'])
            require(len(row['angular'])==12,'stance and model count')
            if name=='base':
                for treatment,hits in row['angular'].items():
                    require(old['staticRows'][pair+'/'+treatment].count('*')==hits,'original aim ledger')
            static+=sum(row['angular'].values())
            moves=row['sweep']
            require([m['ms'] for m in moves]==list(range(0,601,50)),'both move')
            if pair.endswith('/c8'):
                require(moves[7]['contacts']==0 and moves[8]['contacts']==1 and
                        abs(moves[8]['target'][2]+22.275)<1e-7,'C8 collision')
            for step,m in enumerate(moves):
                require(m['damaged'] in (None,pair.split('/')[1]) and
                        (m['damaged'] is not None)==(m['selectable']>0) and
                        m['selectable']<=m['clear'],'room prediction')
                if step:
                    movingHits+=int(m['damaged']==pair.split('/')[1])
            windows[pair]=next((v['ms'] for v in moves if v['selectable']),None)
        metrics[name]=dict(hits=static,firstArmorLoss=opening,returnArmorLoss=returns,forcedReturns=inserted,
                           firstSampledMs=windows,bothForwardHits=movingHits,
                           changedRoutes=sum(x!=0 for x in offsets.values()),
                           changedDeckEntries=sum(x!=0 for x in entry.values()),
                           goalDelta=[min(offsets.values()),max(offsets.values())],
                           firstDeckDelta=[min(entry.values()),max(entry.values())])
    require([metrics[k]['hits'] for k in ['base','height','pocket','all','wide']]==
            [2157,2109,1505,0,0],'swept damage')
    require(metrics['base']['bothForwardHits']==100 and metrics['wide']['bothForwardHits']==0 and
            metrics['base']['returnArmorLoss']==4 and metrics['base']['firstArmorLoss']==10 and
            all(x is None for x in metrics['wide']['firstSampledMs'].values()),'spawn and movement')
    return metrics


def compact(data):
    return json.dumps(data,separators=(',',':')).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def seal(dest):
    cache=WORK/'checked'
    legacy.seal(cache)
    report=read(cache/'comparison.json')
    require(read(WORK/'before/bands.json')==read(WORK/'after/bands.json'),'stripe tolerance')
    manual=dict(line=read(WORK/'after/bands.json'),inlay=read(WORK/'after/inlay.json'),path=station.PATH,keys={})
    report['coilPackages']={}
    for phase in legacy.PHASES:
        d=WORK/phase
        body=read(d/'maneuver-native.json')
        require(all(body[k]==report['packages'][phase][k] for k in ('mapRevision','server')),'build mismatch')
        manual['keys'][phase]=digest(compact(body))
        manual['native']=body
        manual[phase]=[read(d/f'walk-{p}-{c}.json') for p in (0,1) for c in (0,1)]
        raw=(d/'coil.json').read_bytes()
        data=json.loads(raw)
        report['coilPackages'][phase]=dict(server=data['server'],mapRevision=data['mapRevision'],sha256=digest(raw))
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'bird.json.gz').write_bytes((cache/'bird.json.gz').read_bytes())
    (dest/'manual.json.gz').write_bytes(gzip.compress(compact(manual),mtime=0))
    (dest/'coil.json.gz').write_bytes(gzip.compress(raw,mtime=0))
    report['manual']=station.analyze(dest,report['packages'])
    report['coil']=summary(data['variants'])
    save(dest/'comparison.json',report)
    verify(dest)


def verify(dest):
    report=read(dest/'comparison.json')
    packages=report['packages']
    old=ARCHIVE/'claywing/routes'
    stationRaw=station.uncompress(old,'station')
    stamp=json.loads(stationRaw)
    for field in ('server','mapRevision'):
        stationRaw=stationRaw.replace(stamp[field].encode(),packages['after'][field].encode(),1)
    inputs=dict(station=stationRaw,camera=station.uncompress(old,'camera'),bird=station.uncompress(dest,'bird'))
    require(legacy.analyze(inputs,packages)==report['matched'],'station checks')
    require(station.analyze(dest,packages)==report['manual'],'manual and bot controls')
    raw=station.uncompress(dest,'coil')
    data=json.loads(raw)
    for phase,meta in report['coilPackages'].items():
        check=raw.replace(data['server'].encode(),meta['server'].encode(),1)
        require(meta['server']==packages[phase]['server'] and meta['mapRevision']==data['mapRevision'] and
                digest(check)==meta['sha256'],'unchanged market and recommendations')
    require(summary(data['variants'])==report['coil'],'cover and live controls')
    print('PASS',report['matched']['walk'],report['manual']['native'],report['coil']['wide'])


if __name__=='__main__':
    op=sys.argv[1]
    if op in legacy.PHASES:
        pub=Path(sys.argv[2]).resolve()
        legacy.capture(op,pub,sys.argv[3])
        station.cabinet(op,pub)
        station.manual(op,sys.argv[3])
        print('Browser passes complete',flush=True)
        coil(op,pub)
    elif op=='coil':
        coil(sys.argv[2],Path(sys.argv[3]).resolve())
    elif op=='seal':
        seal(Path(sys.argv[2]))
    elif op=='verify':
        verify(Path(sys.argv[2]))
    else:
        raise ValueError(op)
