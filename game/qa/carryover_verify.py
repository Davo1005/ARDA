"""Verify the two local recovery histories, replay checks and Chrome scope comparisons offline."""
from argparse import ArgumentParser
from hashlib import sha256
from pathlib import Path
import subprocess
import sys

QA = Path(__file__).resolve().parent
sys.path.insert(0,str(QA))
from carryover_progress import BASE, OUT, SOURCES, read


def check_run(label, record, folder):
    source = read(BASE/'dispatchcheck/package'/SOURCES[label])
    assert record['archive']==source['sha256'] and record['assembly']==source['serverSha256']
    assert all(record[k] is True for k in ('installationUnchanged','backupsUnchanged','advancedProfileUnchanged'))
    assert record['restartLogins']==10
    assert record['series']==[
        dict(rounds=['cyan','amber','cyan'],agreement=10,ratings=[1020,980],xp=25),
        dict(rounds=['amber','amber'],agreement=10,ratings=[1000,1000],xp=50)]
    assert record['restores']==[
        dict(freshLogins=10,restoredSeries=n,storage=dict(
            matches=n,ratings=10,deliveries=n,changes=10*n,
            checkedDatabases=['economy.sqlite3','moderation.sqlite3','ranked.sqlite3']))
        for n in (1,2)]
    pictures = ['series-1','series-2','restore-1','restore-2'] if label=='server' else []
    assert record['pictures']=={key:sha256((folder/(key+'.jpg')).read_bytes()).hexdigest()
                                for key in pictures}
    assert len(set(record['pictures'].values()))==len(pictures)
    return {k:record[k] for k in ('series','restores','restartLogins')}


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--progress',type=Path,default=OUT,help='Folder containing the player and server subfolders')
    args = parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    results = []
    for name in SOURCES:
        folder = args.progress/name
        results.append(check_run(name,read(folder/'results.json'),folder))
    assert results[0]==results[1]
    for command in ['carryover_native','carryover_scope','lastseat_verify']:
        subprocess.run([sys.executable,'-I','-B',str(QA/(command+'.py'))],check=True)
    print('Matched both Ranked series, three fresh sign-ins per participant and two restores per archive.')
