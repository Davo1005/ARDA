"""Reproduce Switchyard actor and disk comparisons using two published games."""
from pathlib import Path
import argparse,concurrent.futures,shutil,subprocess,sys
def main():
    ap=argparse.ArgumentParser();ap.add_argument('output',type=Path);ap.add_argument('beforeUrl');ap.add_argument('afterUrl');ap.add_argument('inputs',type=Path);a=ap.parse_args();w=a.output.resolve();w.mkdir(exist_ok=True,parents=True);ip=a.inputs.resolve();src=Path(__file__).resolve().parent
    for n in ('common.py','probe.js','profile.js','capture.py','control.py','report.py','run.py'):
        if src!=w:shutil.copyfile(src/n,w/n)
    def run(n,*args):subprocess.run([sys.executable,'-B','-u',str(w/n),*map(str,args)],check=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        jobs=[pool.submit(run,script,u,ip/(e+'-switchyard-frames.json.gz'),w/e,m)for script in ('capture.py','control.py')for e,u in [('before',a.beforeUrl),('after',a.afterUrl)]for m in ('360-on','360-off','800-off')]
        for f in jobs:f.result()
    run('report.py',w,ip)
if __name__=='__main__':main()
