"""Seal the supplementary east +432 mm walk to x=3.9 for both shooter stances."""
import argparse,gzip,shutil
from pathlib import Path
from report import read,write,window,MODES,EDS
def main():
    ap=argparse.ArgumentParser();ap.add_argument('workspace',type=Path);ap.add_argument('beforeFrames',type=Path);ap.add_argument('afterFrames',type=Path);a=ap.parse_args()
    w=a.workspace;s=w/'sealed';s.mkdir(exist_ok=True); z=s/'inputs';z.mkdir(exist_ok=True);native={};groups={};detail={};changed=[]
    for e,p in zip(EDS,(a.beforeFrames,a.afterFrames)):
        native[e]=read(p);target=z/(e+'-east-frames.json.gz')
        if p.suffix=='.gz':shutil.copyfile(p,target)
        else:target.write_bytes(gzip.compress(p.read_bytes(),mtime=0))
        groups[e]={};detail[e]={}
        for m in MODES:
            q=read(w/'east'/e/(m+'.json'));assert q['solidComplete']and q['revision']==native[e]['revision'];groups[e][m]={};detail[e][m]={}
            for stance in ['SS','CS']:
                fs=[f for f in native[e]['frames']if f['posture']==stance];assert fs[-1]['camera']['x']>3.89
                for fix in ['duel','occupied']:
                    group=f'moving/a8>c8/{stance}/16/east/{fix}';rr=[q['measured'][q['alias'][group+'/'+str(f['tick'])]]for f in fs]; detail[e][m][group]=rr
                    groups[e][m][group]=dict(rangeTicks=[fs[0]['tick'],fs[-1]['tick']],xRange=[fs[0]['camera']['x'],fs[-1]['camera']['x']],onBodyRgb=window([r[4]for r in rr]),body=window([r[0]for r in rr]),shotAtEnd=fs[-1]['shots'][fix])
                    if e=='after':changed.extend([m,group,i]for i,(b,r)in enumerate(zip(detail['before'][m][group],rr))if r!=b)
    write(s/'coil-east.json',dict(revisions={e:d['revision']for e,d in native.items()},pose='a8>c8/SS/16 and a8>c8/CS/16 at +432 mm; east continued to x3.9 in both postures',summary=groups,changed=changed,fields=q['fields'],rows=detail,inputs=[f'inputs/{e}-east-frames.json.gz'for e in EDS]))
if __name__=='__main__': main()
