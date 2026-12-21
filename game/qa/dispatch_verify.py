"""Offline checks for the Dispatchcheck internal rehearsal. No deployment or live mail."""
from argparse import ArgumentParser
from email.utils import parsedate_to_datetime
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dispatch_stage import check_inputs, check_output, PRIOR
from relaybench_release import routes
from verify_web_package import DLL, hashes

QA = Path(__file__).resolve().parent
ROOT = QA.parent/'verification/arda-worlds/dispatchcheck'
PACK = ROOT/'package'
SOURCE = QA.parent/'work/full-game/PrismYard.Server/wwwroot'


def read(path):
    return json.loads(path.read_bytes())


def sha(file):
    return sha256(file.read_bytes()).hexdigest()


def check_dates(path, trial):
    with ZipFile(path) as archive:
        index=json.loads(archive.read('PrismYard.Server.staticwebassets.endpoints.json'))
    assert index['ManifestType']=='Publish'
    assert len(index['Endpoints'])==trial['endpointDates']
    assert parsedate_to_datetime(trial['stamp']).utcoffset().total_seconds()==0
    for row in index['Endpoints']:
        dates=[h['Value'] for h in row['ResponseHeaders'] if h['Name'].lower()=='last-modified']
        assert dates==[trial['stamp']]


def check_zip(zip_path, record):
    assert zip_path.stat().st_size==record['bytes'] and sha(zip_path)==record['sha256']
    with ZipFile(zip_path) as archive:
        assert len(archive.namelist())==len(set(archive.namelist()))==record['files']
        files={name:sha256(archive.read(name)).hexdigest() for name in archive.namelist()}
        assert files.pop('SHA256SUMS')==record['inventorySha256']
        assert files=={s[66:]:s[:64] for s in archive.read('SHA256SUMS').decode().splitlines()}
        assert files[DLL]==record['serverSha256']
    source=hashes(SOURCE)
    originals={p[8:]:v for p,v in files.items() if p.startswith('wwwroot/') and
               not p.endswith(('.br','.gz'))}
    check_inputs(source, originals, record['excluded'])
    check_output(files, originals, record['excluded'])
    assert len(originals)==record['servedAssets']
    assert len([k for k in files if k.endswith('.br')])==record['compressedPairs']
    print('Verified extracted asset inventory against the exact internal server ZIP.')


def check_package(record, portable):
    assert record['internalOnly'] and record['installationUnchanged']
    prior=read(PRIOR)
    assert record['excluded']==prior['excluded'] and record['missing404']==prior['missing404']
    assert len(record['missing404'])==20 and record['lobbySha256']==prior['lobbySha256']
    assert record['sourceLobby']==sha(SOURCE/'index.html')
    assert len(record['worlds'])==24 and record['worlds']==portable['worlds']
    assert record['modes']==portable['modes'] and not record['legacyTitlePages']
    assert record['sourceAssets']==portable['servedAssets']==record['servedAssets']+5
    assert record['files']==record['servedAssets']+2*record['compressedPairs']+5
    second=read(PACK/'recheck.json')
    assert {k:v for k,v in second.items() if k!='browser'}=={k:v for k,v in record.items() if k!='browser'}
    for run in (record,second):
        trial=run['browser']
        assert trial['received']==2 and trial['rejected']==1
        assert trial['trailerRequests']==0 and trial['activePlayers']==2 and trial['world']=='yerevan'
        assert all(trial[k] for k in ('localMailbox404','codeVerified','linkVerified','returnLogin','crouch','knifeSprint'))
        assert (trial['shots'],trial['loaded'],trial['reserve'])==(1,12,23)
        assert set(trial['photos'])=={'ready','reload','sprint'}
    for name,digest in record['browser']['photos'].items():
        assert sha(PACK/(name+'.jpg'))==digest
    lobby=read(PACK/'lobby.json')
    for label,reference in [('portable',portable),('server',record)]:
        assert lobby[label]['archive']==reference['sha256']
        for row,width in zip(lobby[label]['trials'],(1440,390),strict=True):
            assert row['width']==width and row['reload'] and row['hasOpening']==(label=='portable')
            assert row['photo']==label+'-'+str(width)+'.jpg'
            assert sha(PACK/row['photo'])==row['sha256']


def check_server_costs():
    report=ROOT/'state/report.json'
    assert sha(report)=='f01d0139d7e6deb1114d55fa805efc34a43a8a5fe63c2187963d10ddc4e784f0'
    state=read(report)
    assert state['assembly']==read(ROOT.parent/'safestop/release.json')['serverSha256']
    assert [(r['teamSize'],r['split']) for r in state['rooms']]==[(1,False),(1,True),(8,False),(8,True)]
    for r in state['rooms']:
        assert ('sharedRosterTrial' in r['perRoom'])==r['split']
        assert len(r['socketSamples'])==(2 if r['split'] else 1)
        for sample in r['socketSamples']:
            if sample['audience']=='cyan':
                assert 'DisableCompression' in sample['messageFlags']
            assert sample['payload']>r['rawRosterBytes']
        for cost in r['perRoom'].values():
            assert 0<cost['minUs']<=cost['medianUs']<=cost['maxUs'] and cost['medianBytes']>=0
    subprocess.run([sys.executable,'-I','-B',str(QA/'FrameCostChecks/verify.py')],
                   stdout=subprocess.DEVNULL,check=True)


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--server-zip',type=Path)
    parser.add_argument('--portable-zip',type=Path)
    parser.add_argument('--native',type=Path,help='Recompute the movement and pursuit comparison')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    server=read(PACK/'verification.json')
    portable=read(PACK/'portable.json')
    original=read(ROOT.parent/'safestop/distribution/verification.json')
    runs=read(PACK/'repeat.json')
    assert runs['portable']['original']==original['sha256']
    assert portable.keys()==original.keys()
    assert {k for k,v in portable.items() if v!=original[k]}=={'sha256','inventorySha256','bytes'}
    for name, build in [('portable',portable),('server',server)]:
        trial=runs[name]
        assert trial['first']==trial['second']==build['sha256']
        assert trial['server']==build['serverSha256']
        assert trial['bytes']==build['bytes'] and trial['files']==build['files']
        assert trial['commit']==build['commit'] and trial['endpointDates']>0
        assert trial['sdk']==build['sdk'] and trial['original']!=build['sha256']
        assert trial['changedFiles']==['PrismYard.Server.staticwebassets.endpoints.json','SHA256SUMS']
    profile=read(PACK/'profile-rebuild.json')
    assert profile['previous']==profile['current']==portable['commit']
    assert all(profile[k] for k in ('retainedAccount','restoredAccount','upgradeLogin','restoreLogin',
                                    'backupUnchanged','installationsUnchanged'))
    reload=profile['reloadAfterReturn']
    assert not reload['reloading'] and (reload['loaded'],reload['reserve'])==(12,22)
    if args.portable_zip:
        assert args.portable_zip.stat().st_size==portable['bytes']
        assert sha(args.portable_zip)==portable['sha256']
        check_dates(args.portable_zip,runs['portable'])
        print('Matched the reproducible player ZIP.')
    check_package(server,portable)
    check_server_costs()
    baseline=read(ROOT.parent/'relaybench/routes.json')
    summary=read(PACK/'routes.json')
    assert summary==dict(baseline,server=server['serverSha256'],archive=server['sha256'],
                         movement=summary['movement'],pursuits=summary['pursuits'])
    assert summary['botPursuits']==384 and summary['starts']==384
    if args.server_zip:
        check_zip(args.server_zip,server)
        check_dates(args.server_zip,runs['server'])
    if args.native:
        assert routes(server,dict(serverSha256=portable['serverSha256']),
                      args.native/'moves/verified/movement.json',args.native/'pursuits/chase.json')==summary
    print('Verified two internal archive runs, mail outcomes, seven captures, 24 maps and both transport probes.')
