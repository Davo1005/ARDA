"""Reproduce the Switchyard actor comparison using Python, Playwright and Chrome."""
import argparse,concurrent.futures,shutil,subprocess,sys
from pathlib import Path
def main():
    ap=argparse.ArgumentParser();ap.add_argument('out',type=Path);ap.add_argument('beforeUrl');ap.add_argument('beforeFrames',type=Path);ap.add_argument('afterUrl');ap.add_argument('afterFrames',type=Path)
    a=ap.parse_args();w=a.out.resolve();w.mkdir(exist_ok=True,parents=True)
    here=Path(__file__).resolve().parent
    for n in ('capture.py','probe.js','repeat.py','report.py','run.py'):
        if (w/n)!=(here/n):shutil.copyfile(here/n,w/n)
    def run(script,*args):subprocess.run([sys.executable,'-B','-u',str(w/script),*map(str,args)],check=True)
    builds=[('before',a.beforeUrl,a.beforeFrames),('after',a.afterUrl,a.afterFrames)]
    modes=['800-off','360-on']
    with concurrent.futures.ThreadPoolExecutor(max_workers=2)as ex:
        calls=[ex.submit(run,'capture.py',u,f,w/e,m)for e,u,f in builds for m in modes]
        for c in calls:c.result()
        calls=[ex.submit(run,'repeat.py',u,f,w/e)for e,u,f in builds]
        for c in calls:c.result()
        run('report.py',w,a.beforeFrames,a.afterFrames,'plans')
        calls=[ex.submit(run,'capture.py',u,f,w/e,m,'--photos',w/(m+'-plan.json'))for e,u,f in builds for m in modes]
        for c in calls:c.result()
    run('report.py',w,a.beforeFrames,a.afterFrames,'seal')
if __name__=='__main__':main()
