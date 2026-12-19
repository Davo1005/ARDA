"""Recreate Foldline's occupied/duel movements, physical-depth checks and photographs."""
import argparse,concurrent.futures,subprocess,sys,shutil
from pathlib import Path
def main():
    ap=argparse.ArgumentParser();ap.add_argument('out',type=Path);ap.add_argument('beforeUrl');ap.add_argument('afterUrl');ap.add_argument('inputs',type=Path);a=ap.parse_args()
    w=a.out.resolve();w.mkdir(exist_ok=True,parents=True);src=Path(__file__).resolve().parent;inp=a.inputs.resolve()
    for n in ('capture.py','probe.js','fittings.py','solid.js','report.py','east.py','run.py'):
        if src/n!=w/n:shutil.copyfile(src/n,w/n)
    def run(n,*args):subprocess.run([sys.executable,'-B','-u',str(w/n),*map(str,args)],check=True)
    def task(it):
        e,u,m,kind=it
        p=inp/(e+('-east'if kind=='east'else'')+'-frames.json.gz');folder=w/'east'/e if kind=='east'else w/e
        for act in ('actual','solid'):run('capture.py',u,p,folder,m,act)
        if kind=='main':run('fittings.py',u,p,folder,m)
    editions=(('before',a.beforeUrl),('after',a.afterUrl));modes=('360-on','800-off')
    with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
        list(pool.map(task,[(e,u,m,k)for k in ('main','east')for e,u in editions for m in modes]))
        b=inp/'before-frames.json.gz';c=inp/'after-frames.json.gz';run('report.py',w,b,c,'plans')
        def photos(it):
            e,u,m=it;run('capture.py',u,inp/(e+'-frames.json.gz'),w/e,m,'photos','--plan',w/(e+'-'+m+'-plan.json'))
        list(pool.map(photos,[(e,u,m)for e,u in editions for m in modes]))
    run('east.py',w,inp/'before-east-frames.json.gz',inp/'after-east-frames.json.gz');run('report.py',w,b,c,'seal')
if __name__=='__main__':main()
