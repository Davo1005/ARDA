"""Run with Python, Pillow, Playwright and Chrome. All inputs and sources are portable."""
import argparse,concurrent.futures,shutil,subprocess,sys
from pathlib import Path
def main():
    ap=argparse.ArgumentParser();ap.add_argument('out',type=Path);ap.add_argument('beforeUrl');ap.add_argument('afterUrl');ap.add_argument('input',type=Path);a=ap.parse_args();w=a.out.resolve();w.mkdir(exist_ok=True,parents=True)
    source=Path(__file__).resolve().parent
    for n in ('capture.py','probe.js','scene.js','envelope.js','envelope.py','single.py','dense.py','report.py','run.py'):
        if w/n!=source/n:shutil.copyfile(source/n,w/n)
    def run(tool,*opts):subprocess.run([sys.executable,'-B','-u',str(w/tool),*map(str,opts)],check=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:
        tasks=[]
        for e,url in [('before',a.beforeUrl),('after',a.afterUrl)]:
            for m in ['360-off','360-on','800-off']:tasks.append(pool.submit(run,'capture.py',url,a.input,w/e,m))
            for m in ['360-off','360-on']:tasks.append(pool.submit(run,'envelope.py',url,a.input,w/e,m))
            for n in ['single.py','dense.py']:tasks.append(pool.submit(run,n,url,a.input,w/e))
        for f in tasks:f.result()
    run('report.py',w,a.input)
if __name__=='__main__':main()
