"""Trace the occupied yard shots at 360 x 204 with the actual recipient and intended target."""
from pathlib import Path
from sys import argv
import json
import math
from ink_sight_check import OPEN, LOAD, SAMPLE, sync_playwright, write
from goldspoke_checks_masks import PAIRS

# Match the local tests' shadow-free actor pass. Retain the depth of the 14 other players.
MASK=SAMPLE.replace('return draw.call(this,input,peers.filter(p=>p.id===target.id),...args);',
                    'draw.call(this,input,peers.filter(p=>p.id===target.id),...args); return [];')
assert MASK!=SAMPLE


def collect(page,url,fixture):
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    info=page.evaluate(LOAD,'montreal')
    assert info['revision']==fixture['mapRevision']
    results={}
    for key,recipients in fixture['local'].items():
        place,index,side,stance=key.split('/')
        if place!='arrows' or side!='a' or recipients[8] in '.*':continue
        players={team[0]+str(i+1):dict(**p,team=team,id=team[0]+str(i+1),modelId='wayfinder',
                    grounded=True,crouching=False,y=0,walkAmount=0,walkPhase=0,activeSlot=19)
                 for team,spawns in info['spawns'].items() for i,p in enumerate(spawns)}
        for seat,(x,z),pose in zip(('c1','a1'),PAIRS[place+'/'+index],stance,strict=True):
            players[seat].update(x=x,z=z,crouching=pose=='C')
        camera=players.pop('c1')
        camera['yaw']=math.atan2(players['a1']['x']-camera['x'],players['a1']['z']-camera['z'])
        victim='a'+recipients[8]
        row=dict(recipient=victim)
        for seat in ('a1',victim):
            params=dict(camera=camera,target=players[seat],
                        others=[p for tag,p in players.items() if tag!=seat])
            row[seat]=[page.evaluate(MASK,dict(**params,smooth=value)) for value in [False,True]]
        results[key]=row
    return results


def run(old,new,root):
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        output={}
        for stage,url in [('before',old),('after',new)]:
            data=json.loads((root/(stage+'-damage.json')).read_bytes())
            page=browser.new_page()
            output[stage]=collect(page,url,data)
            page.close()
    write(root/'crossfire.json',output)
    assert output['before']==output['after'] and len(output['after'])==28
    print('Matched all',len(output['after']),'intercepted centre shots at 360 by 204')


if __name__=='__main__':run(argv[1],argv[2],Path(argv[3]))
