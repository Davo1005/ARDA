"""Occupied workshop visibility on both angular limits of every accepted interval."""
import json
from pathlib import Path
from sys import argv

from spokeguard_checks_body import LOAD, MASK, OPEN, PAIRS, SOFTWARE, sync_playwright, write


GALLERY={f'{pose}/{stance}/{index}' for pose in ('stand/3/a','bench/2/a','stand/11/c')
         for stance in ('SS','CC') for index in (10,11)}


def select(angles):
    # Include the two extreme old gaps at each setup, even if the whole group is blocked.
    groups={}
    chosen={}
    for key,line in angles.items():
        if line['kind']=='hit':
            chosen[key]=line
        if line['kind']=='stop' and not line['mesh']:
            groups.setdefault(key.rsplit('/',1)[0],[]).append(key)
    assert len(chosen)==296
    for keys in groups.values():
        keys.sort(key=lambda k:angles[k]['offsetRad'])
        for key in keys[0],keys[-1]:
            chosen[key]=angles[key]
    chosen.update({k:angles[k] for k in sorted(GALLERY)})
    return chosen


def suppress(route):
    response=route.fetch()
    src=response.text()
    original='base.faces.concat(faces)'
    assert src.count(original)==1
    change='item===prop?(window.hiddenProps=(window.hiddenProps||0)+1,base.faces):'+original
    route.fulfill(response=response,body=src.replace(original,change))


def collect(page,url,angles,shots,bare):
    if bare: page.route('**/loadout-model.js*',suppress)
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    info=page.evaluate(LOAD,'montreal')
    assert info['revision']==shots['mapRevision']
    page.evaluate(SOFTWARE)
    output={}
    for key,sample in angles.items():
        group,i,target,stance,index=key.split('/')
        observer,rival=('c1','a1') if target=='a' else ('a1','c1')
        actors={team[0]+str(i+1):dict(**p,team=team,id=team[0]+str(i+1),modelId='wayfinder',
                grounded=True,crouching=False,y=0,walkAmount=0,walkPhase=0,activeSlot=19)
                for team,spawns in info['spawns'].items() for i,p in enumerate(spawns)}
        for seat,(x,z) in zip(('c1','a1'),PAIRS[group+'/'+i],strict=True):
            actors[seat].update(x=x,z=z)
        camera,actor=actors.pop(observer),actors.pop(rival)
        camera.update(yaw=sample['yaw'],crouching=stance[0]=='C')
        actor['crouching']=stance[1]=='C'
        assert [camera['x'],camera['z']]==sample['start'][::2]
        assert (shots['local'][key.rsplit('/',1)[0]][int(index)]=='*')==(sample['kind'] in ('hit','clear'))
        args=dict(camera=camera,target=actor,others=list(actors.values()))
        # Verify the high tier on these extra angles. Centre tests exercise all three.
        mask=MASK.replace('for(const tier of [1,.5,0])','for(const tier of [1])')
        values=[page.evaluate(mask,dict(**args,smooth=flag))[0] for flag in (False,True)]
        values.append(page.evaluate('data=>measureBody(data)',args))
        output[key]=values
    assert not bare or page.evaluate('window.hiddenProps')>0
    return output


def run(url,root,stage):
    angles=select(json.loads((root/'before-angles.json').read_bytes()))
    shots=json.loads((root/f'{stage}-damage.json').read_bytes())
    report=dict(revision=shots['mapRevision'])
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in ('equipped','body'):
            page=browser.new_page()
            rows=report[key]=collect(page,url,angles,shots,key=='body')
            page.close()
            print(stage,key,len(rows),'views per mode. Hidden probes:',[k for k,v in rows.items() if not min(v)])
    write(root/f'{stage}-angles-view.json',report)


if __name__=='__main__':
    run(argv[1],Path(argv[2]),argv[3])
