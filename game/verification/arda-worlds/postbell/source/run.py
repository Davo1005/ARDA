"""Replay Postbell visibility from two publications using Playwright, Pillow and Chrome."""
import argparse,concurrent.futures,shutil,subprocess,sys
from pathlib import Path
def main():
    ap=argparse.ArgumentParser();ap.add_argument('out',type=Path);ap.add_argument('beforeUrl');ap.add_argument('afterUrl');ap.add_argument('inputs',type=Path);a=ap.parse_args()
    w=a.out.resolve();w.mkdir(exist_ok=True,parents=True);src=Path(__file__).resolve().parent;z=a.inputs.resolve()
    for n in ('capture.py','probe.js','report.py','run.py'):
        if src/n!=w/n:shutil.copyfile(src/n,w/n)
    def run(n,*args):subprocess.run([sys.executable,'-B','-u',str(w/n),*map(str,args)],check=True)
    builds=[('before',a.beforeUrl),('after',a.afterUrl)];modes=['360-on','800-off']
    def capture(e,url,m,action):
        flags=['--plan',w/(e+'-'+m+'-plan.json')]if action=='photos'else[]
        run('capture.py',url,z/(e+'-frames.json.gz'),w/e,m,action,*flags)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
        jobs=[pool.submit(capture,e,url,m,action)for action in ['target','second']for e,url in builds for m in modes]
        for job in jobs:job.result()
        run('report.py',w,z/'before-frames.json.gz',z/'after-frames.json.gz','plans')
        jobs=[pool.submit(capture,e,u,m,'photos')for e,u in builds for m in modes]
        for job in jobs:job.result()
    run('report.py',w,z/'before-frames.json.gz',z/'after-frames.json.gz','seal')
if __name__=='__main__':main()
