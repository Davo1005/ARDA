"""Reproduce the paired Coil Market verification with Playwright, Pillow and Chrome."""
import argparse,concurrent.futures,shutil,subprocess,sys
from pathlib import Path
def main():
    ap=argparse.ArgumentParser();ap.add_argument('out',type=Path);ap.add_argument('beforeUrl');ap.add_argument('afterUrl');ap.add_argument('inputs',type=Path);a=ap.parse_args()
    src=Path(__file__).resolve().parent;w=a.out.resolve();w.mkdir(exist_ok=True,parents=True);z=a.inputs.resolve()
    for n in ('common.py','matrix.py','probe.js','parts.js','solid.js','study.py','dense.py','core.py','photos.py','report.py','run.py'):
        if src/n!=w/n:shutil.copyfile(src/n,w/n)
    archive=z/'signed-frames.json.gz'
    def run(name,*args):subprocess.run([sys.executable,'-B','-u',str(w/name),*map(str,args)],check=True)
    def test(e,u,m):
        f=z/(e+'-west380.json.gz');out=w/e
        if m=='dense':run('dense.py',u,f,archive,out);return
        run('study.py',u,f,out,m);run('matrix.py',u,archive,out,m,'actual');run('core.py',u,archive,out,m);run('photos.py',u,archive,out,m)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2)as p:
        fs=[p.submit(test,e,u,m)for e,u in [('before',a.beforeUrl),('after',a.afterUrl)]for m in ['360-on','360-off','800-off','dense']]
        for f in fs:f.result()
    run('report.py',w,archive,z/'before-west380.json.gz',z/'after-west380.json.gz')
if __name__=='__main__':main()
