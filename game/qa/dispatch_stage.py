"""Rehearse a server-only package on loopback, independently of the portable game."""
from argparse import ArgumentParser
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import verify_web_package as package
from verify_web_package import require, hashes, sha

HERE = Path(__file__).resolve().parent
CHECKPOINT = 'safestop'
PRIOR = HERE.parent/'verification/arda-worlds'/CHECKPOINT/'distribution/no-film.json'
PREFIX = 'ARDA-internal-server-'


def reviewed_lobby(source_digest):
    # Eyepiece adds only the touch scope button and its manual text to
    # the reviewed film-free page. Keep the original for prior rebuilds.
    lobby = json.loads(PRIOR.read_bytes())['lobbySha256']
    if source_digest == '10247fd1ca1c0bdc635616568e3638dcb13f2c89212b4cfbc94fb80ac340fe8a':
        lobby = 'd83d2f840a076942fcc5ec444b9b40c9a3a55a36d86663dfd4c559f393870ea4'
    # Marchline adds only a passive knife label between the scope and beacon.
    elif source_digest == '32df9c3178e7f924bdb9847450f5426f2b9335315b7dabaad2e475814d95fe79':
        lobby = 'ad56ec0cfc9c4c3d8f106f4ea6184882691a977c263fcfba6bc981d1a9718495'
    return lobby


def internal_release(release, record):
    # Player builds retain the opening films. Check the corresponding
    # reviewed lobby when exercising the internal server and its replays.
    files = release['changedFiles']
    if 'index.html' not in files:
        return release
    source = files['index.html']
    require(source == record['sourceLobby'], 'Unrecognized source lobby')
    digest = reviewed_lobby(source)
    require(digest == record['lobbySha256'], 'Unrecognized server lobby')
    return dict(release, changedFiles={**files, 'index.html': digest})


def check_inputs(original, filtered, excluded):
    reviewed = json.loads(PRIOR.read_bytes())
    require(excluded==reviewed['excluded'], 'Review the new opening inventory before building')
    require(set(original)-set(excluded)==set(filtered), 'Unexpected difference in web inventory')
    require([k for k in filtered if filtered[k]!=original[k]]==['index.html'], 'Unexpected asset edits')
    lobby = reviewed_lobby(original['index.html'])
    require(filtered['index.html']==lobby, 'Review the revised stripped lobby')


def check_output(outputs, web, excluded):
    require(not set(outputs.values()).intersection(excluded.values()), 'Excluded payload remains')
    require(not any('trailer' in name.lower() or '.mp4' in name.lower() for name in outputs),
            'A film file remains')
    expected = package.SERVER | {'wwwroot/'+name for name in web}
    extras = set(outputs)-expected
    require(expected<=set(outputs), 'Required content missing')
    require(all(name.endswith(('.br','.gz')) and name[:-3] in expected and
                name.startswith('wwwroot/') for name in extras), 'Unreviewed server file or sidecar')
    require({n[:-3] for n in extras if n.endswith('.gz')}==
            {n[:-3] for n in extras if n.endswith('.br')}, 'Unpaired compressed files')
    require(all(outputs['wwwroot/'+name]==digest for name,digest in web.items()),
            'Unexpected change to the publication')


def missing(game, excluded):
    checked = []
    for name in sorted(excluded):
        for suffix in ('','?v=f700b6d02da7','.br','.gz'):
            path = '/'+name+suffix
            game.request('GET',path)
            response = game.getresponse()
            response.read()
            require(response.status==404, f'Unexpected HTTP {response.status} for {path}')
            checked.append(path)
    return checked


def prepare(commit, work):
    from roundtrip_no_film import remove_opening
    revision=package.git('rev-parse','--verify','--end-of-options',commit+'^{commit}').decode().strip()
    require(re.fullmatch('[0-9a-f]{40,64}',revision),'Use a local commit')
    source=package.export(revision,work)
    original,removed=remove_opening(source/'wwwroot')
    excluded={p:original[p] for p in removed}
    web=hashes(source/'wwwroot')
    check_inputs(original,web,excluded)
    env=package.environment(work)
    sdk=subprocess.check_output(['dotnet','--version'],cwd=work,env=env,text=True).strip().splitlines()[-1]
    require(sdk.startswith('10.'),'Use the .NET 10 SDK')
    nuget=work/'NuGet.Config'
    nuget.write_text('<configuration><packageSources><clear /></packageSources></configuration>')
    publish=work/'publish'
    package.compile_project(source,publish,nuget,env,revision)
    require(package.inventory(source,publish)==web,'Web assets changed')
    outputs=hashes(publish)
    check_output(outputs,web,excluded)
    for f in publish.glob('*.staticwebassets*.json'):
        require(b'trailer' not in f.read_bytes().lower(),'Film reference in static manifest')
    archive=work/(PREFIX+revision[:12]+'.zip')
    inventory=package.zip_tree(publish,archive)
    target=work/'extracted'
    paired=package.unpack(archive,target,inventory)
    tool=package.decoder(work,nuget,env,revision)
    decoded=subprocess.check_output(['dotnet',str(tool),str(target/'wwwroot')],cwd=work,env=env,text=True)
    require(paired==int(decoded),'Compressed file mismatch')
    return dict(commit=revision,archive=archive.name,sha256=sha(archive.read_bytes()),sdk=sdk,
                bytes=archive.stat().st_size,serverSha256=inventory[package.DLL],files=len(inventory),
                inventorySha256=inventory['SHA256SUMS'],compressedPairs=paired,
                excluded=excluded,sourceLobby=original['index.html'],lobbySha256=web['index.html'],
                sourceAssets=len(original),internalOnly=True),web


def reopen(directory, work):
    record=json.loads((directory/'verification.json').read_bytes())
    name=PREFIX+record['commit'][:12]+'.zip'
    require(re.fullmatch('[0-9a-f]{40,64}',record['commit']) and record['archive']==name,
            'Check the internal server archive name')
    archive=directory/name
    require(sha(archive.read_bytes())==record['sha256'],'Archive digest mismatch')
    with ZipFile(archive) as z:
        listing=z.read('SHA256SUMS')
        order=z.namelist()
    require(sha(listing)==record['inventorySha256'],'Inventory digest mismatch')
    expected={line[66:]:line[:64] for line in listing.decode().splitlines()}
    expected['SHA256SUMS']=record['inventorySha256']
    target=work/'extracted'
    require(len(order)==len(expected)==record['files'] and set(order)==set(expected),'File list changed')
    paired=package.unpack(archive,target,{name:expected[name] for name in order})
    require(paired==record['compressedPairs'],'Compressed pair count changed')
    outputs=hashes(target)
    web={name[8:]:v for name,v in outputs.items() if name.startswith('wwwroot/') and
         not name.endswith(('.br','.gz'))}
    del outputs['SHA256SUMS']
    check_output(outputs,web,record['excluded'])
    require(outputs[package.DLL]==record['serverSha256'],'Wrong server')
    return record,web


def exercise(work, record, web, captures, checkpoint=CHECKPOINT):
    from dispatch_mail import mailbox,play
    folder=work/'extracted'
    initial=hashes(folder)
    release=json.loads(package.git('show',record['commit']+
                             ':game/verification/arda-worlds/'+checkpoint+'/release.json'))
    with mailbox() as sink, package.local_game(
            work,folder,package.environment(work),local_smtp_port=sink.server_address[1]) as game:
        result=package.smoke(game,web,internal_release(release,record))
        result['missing404']=missing(game,record['excluded'])
        result['browser']=play('http://127.0.0.1:'+str(game.port),sink,captures)
    require(hashes(folder)==initial,'Game wrote files in the server installation')
    result['installationUnchanged']=True
    return result


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True,help='New internal result folder')
    parser.add_argument('--checkpoint',default=CHECKPOINT,help='Release manifest for the selected web revision')
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--commit')
    mode.add_argument('--recheck',type=Path,help='Folder with previously tested archive and verification.json')
    args=parser.parse_args()
    require(__debug__,'Enable assertions')
    require(re.fullmatch('[a-z0-9-]+',args.checkpoint),'Invalid checkpoint name')
    destination=args.out.resolve()
    require(not destination.exists(),'Use a new output directory')
    with TemporaryDirectory() as directory:
        work=Path(directory).resolve()
        if args.commit:
            record,web=prepare(args.commit,work)
        else:
            record,web=reopen(args.recheck.resolve(),work)
        captures=work/'screens'
        captures.mkdir()
        trial=exercise(work,record,web,captures,args.checkpoint)
        if args.recheck:
            require(record['worlds']==trial['worlds'] and record['modes']==trial['modes'],
                    'Archive changed during replay')
        record.update(trial)
        destination.mkdir(parents=True)
        if args.commit:
            shutil.copyfile(work/record['archive'],destination/record['archive'])
            require(sha((destination/record['archive']).read_bytes())==record['sha256'],'Copy failed')
        shutil.copytree(captures,destination/'screens')
        label='verification.json' if args.commit else 'recheck.json'
        (destination/label).write_bytes((json.dumps(record,indent=2)+'\n').encode())
        print('Checked internal package',record['sha256'],record['servedAssets'],'served assets.')


if __name__=='__main__':
    main()
