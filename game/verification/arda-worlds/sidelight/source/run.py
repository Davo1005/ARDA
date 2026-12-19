"""Reproduce the 60 Hz Rosevault visibility experiment from the paired native frame JSON files."""
import argparse,concurrent.futures,json,os,subprocess,sys
from pathlib import Path
def main():
    ap=argparse.ArgumentParser();ap.add_argument('output',type=Path);ap.add_argument('before_url');ap.add_argument('before_poses',type=Path);ap.add_argument('after_url');ap.add_argument('after_poses',type=Path);ap.add_argument('--jobs',type=int,default=2)
    args=ap.parse_args();out=args.output.resolve();out.mkdir(parents=True,exist_ok=True);scripts=Path(__file__).resolve().parent
    # Report generation also copies the runnable sources into the shareable seal.
    import shutil
    for fname in ('capture.py','probe.js','run.py','report.py'):
        if (out/fname).resolve()!=(scripts/fname).resolve():shutil.copyfile(scripts/fname,out/fname)
    def run(script,*opts):subprocess.run([sys.executable,'-B','-X','utf8','-u',str(out/script),*map(str,opts)],check=True)
    editions=[('before',args.before_url,args.before_poses),('after',args.after_url,args.after_poses)]
    def single(stage,url,poses,mode,captures=False):
        run('capture.py',url,poses,out/stage,mode,*(['--photos',out/(mode+'-plan.json')]if captures else[]))
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs)as ex:
        work=[ex.submit(single,*ed,m)for ed in editions for m in ('360-on','800-off','360-off')]
        for f in work:f.result()
        run('report.py',out,args.before_poses,args.after_poses,'plans')
        work=[ex.submit(single,*ed,m,True)for ed in editions for m in ('360-on','800-off')]
        for f in work:f.result()
    run('report.py',out,args.before_poses,args.after_poses,'seal')
if __name__=='__main__':main()
