"""Seal the two Book walks and verify their retained results offline."""
from pathlib import Path
from urllib.request import urlopen
import json
import sys
import hashlib
import math
import shutil

def check(value,message):
    if not value:
        raise ValueError(message)

def save(work,dest,old,new):
    dest.mkdir(parents=True,exist_ok=True)
    report={}
    for phase,url in [('before',old),('after',new)]:
        directory=work/phase
        for stem in ['turn','pace']:
            shutil.copyfile(directory/(stem+'.json'),dest/(phase+'-'+stem+'.json'))
        meta=json.loads((directory/'turn.json').read_bytes())
        script=urlopen(url+'/melbourne-book-walk.js').read()
        check(hashlib.sha256(script).hexdigest()==meta['urls']['melbourne-book-walk.js'],'Wrong live walk')
        arena=json.load(urlopen(url+'/api/arena?world=melbourne'))
        if phase=='before':
            first=script
            firstArena=arena
            inputs=json.loads((directory/'input.json').read_bytes())['browsers']
            control={key:directory/key for key in inputs}
            for key,test in inputs.items():
                if not test['passed']:
                    check('Book Exchange' in test['guide']['stop'],'Unexpected baseline failure')
        else:
            check(first.replace(b'-13.55, z: 20.2',b'-13.40, z: 20.2')==script,'Unexpected guide edit')
            check(all(firstArena[k]==arena[k] for k in ['blocks','walkSurfaces','rooms','halfSize']),'Walk physics')
            shutil.copyfile(directory/'paint.json',dest/'paint.json')
            control={'keyboard':directory/'direct','touch':directory/'direct/portrait'}
            inputs={key:dict(passed=True,result=json.loads((folder/'walk.json').read_bytes()))
                    for key,folder in control.items()}
        report[phase]=dict(revision=arena['mapRevision'],inputs=inputs)
        for key,test in inputs.items():
            if test['passed']:
                shutil.copyfile(control[key]/'complete.png',dest/(phase+'-'+key+'.png'))
    (dest/'browser.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8',newline='\n')


def verify(dest):
    paint=json.loads((dest/'paint.json').read_bytes())
    check(paint['pavement']['maxY']<0 and paint['beam']['minY']>1.33,'Paint height')
    paired=json.loads((dest/'browser.json').read_bytes())
    for phase,expected in [('before',10),('after',0)]:
        data=json.loads((dest/(phase+'-turn.json')).read_bytes())
        matrix=json.loads((dest/(phase+'-pace.json')).read_bytes())
        check(data['rail']['id']=='binder-deck-end' and data['next']['x']==-13.55,'Wrong turn')
        check(len(matrix)==75 and sum(r['starts']for r in matrix)==4125,'Pace grid')
        check(sum(len(r['blocked'])for r in matrix)==(414 if expected else 0),'Pace failures')
        for hz,row,sample in zip((30,60),data['trials'],data['samples'],strict=True):
            check(row['hz']==hz==sample['hz'] and sample['start']==-14.045,'Sample')
            for key in (['released'] if expected else ['released','original']):
                trials=row[key]
                check(len(trials)==55 and sum(not r['reached'] for r in trials)==expected,'Incorrect result')
                if not expected:
                    check(all(r['minimumClearance']>=.04 for r in trials),'Insufficient clearance')
            check(sample['reached']==(expected==0),'Witness case')
            check(len(sample['frames'])==sample['tick']+1,'Missing frame')
            for a,b in zip(sample['frames'],sample['frames'][1:]):
                check(b['tick']==a['tick']+1 and math.hypot(b['x']-a['x'],b['z']-a['z'])<=6/hz+1e-6,'Camera jump')
        controls=paired[phase]['inputs']
        check(set(controls)=={'keyboard','touch'},'Missing mode')
        for key,test in controls.items():
            if not test['passed']:
                check(phase=='before','Unfinished walk')
                continue
            walk=test['result']
            check(walk['input']==key and not walk['browserErrors'] and len(walk['feet'])==3,'Browser')
            check(all(walk[x]for x in ['hiddenAndReopened','resumedFromFirstStop','reloadedCompleted','replayed']),'Checkpoint')
            check((dest/(phase+'-'+key+'.png')).read_bytes().startswith(b'\x89PNG'),'Missing proof')
    print('Verified paired Book walk, direct inputs, two start grids and pace controls.')

if __name__=='__main__':
    if len(sys.argv)==5:
        work,dest,old,new=sys.argv[1:]
        save(Path(work),Path(dest),old,new)
    elif len(sys.argv)==2:
        dest=sys.argv[1]
    else:
        raise SystemExit('Use: SCRATCH DEST OLD_URL NEW_URL or DEST')
    verify(Path(dest))
