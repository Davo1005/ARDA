"""Confirm that the journal patch leaves the closed story route intact."""
from argparse import ArgumentParser
from difflib import unified_diff
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen

from storyglass_story import DEFAULT, SCRATCH
from waystitch_story import write

PROBES=('cloudbell-conservatory','saffron-tideworks')


def download(root,name):
    with urlopen(root.rstrip('/')+'/'+name,timeout=10) as response:
        return response.read()


def compare(first,second):
    proof={}
    for name in ('client.js','assets/lobby-look/landmark-poses.js','yard.css'):
        files=[download(url,name) for url in (first,second)]
        proof[name]=[sha256(file).hexdigest() for file in files]
        if name!='yard.css':
            assert files[0]==files[1]
        else:
            old,new=[f.decode().splitlines() for f in files]
            proof['changes']=list(unified_diff(old,new,n=0,lineterm=''))
    return proof


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--first',default=DEFAULT['after'])
    p.add_argument('--second',default='http://127.0.0.1:7312')
    p.add_argument('--folder',type=Path,default=SCRATCH)
    args=p.parse_args()
    result=compare(args.first,args.second)
    write(args.folder/'proof.json',result)
    print(result)
