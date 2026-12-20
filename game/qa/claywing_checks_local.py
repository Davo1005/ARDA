"""Compare native Rosevault positions and the 21 original north lane cameras."""
from math import atan2, pi, sin, cos
from pathlib import Path
from sys import argv
from playwright.sync_api import sync_playwright

from goldspoke_checks_masks import ACTOR, SETUP, SOFTWARE, OPEN, STRIDE, fields, write
from lampline_check import load
from goldfold_scout import VIEWS

# First pair at each camera is straight ahead at its original heading.
DISTANCES=(5,3,6,4.5,2,5,1.6,10,2.6,4.5,8,2.5,2.96,5,4.35,3,1.7,6.05,5.65,1.89,5.25)
PAIRS={}
for (name,(x,z,yaw)),depth in zip(VIEWS.items(),DISTANCES,strict=True):
    PAIRS[f'walk/{name}']=((x,z),(round(x+depth*sin(yaw),7),round(z+depth*cos(yaw),7)))

GROUPS={
    'clock': [((x,27),(-16.7,30.65)) for x in (-20.92,-19.38,-18.77,-15.22,-14.03,-13.94)],
    'relay': [((-15.85,32.55),(-21.75,z)) for z in (31.05,31.29,31.39,32.56,33.7,33.85,34.15)]
           + [((-15.85,32.55),(x,z)) for x,z in ((-34.55,33.99),(-37.45,33.95),(-37.45,34.5))],
    'tower': [((-21.75,z),(-34.55,34)) for z in (32.23,32.45,32.58,32.7,33.1,34.15)],
    'door': [((-37.45,33.95),(x,44)) for x in (-38.55,-38,-37.42,-36.1,-35.22,-34.65,-34.25)],
    'north': [((x,57.15),(-36.55,61.25)) for x in (-38.62,-38.22,-38.08,-37.45,-35.26,-35.09,-34.47)]
           + [((-36.55,57.15),(x,61.25)) for x in (-42.6,-39,-38.09,-38.06,-35.05,-34.99,-31)],
    'fired': [((-42.6,61.25),(-42.6,z)) for z in (55.6,53.6)]
           + [((-42.6,53.6),(-36.55,z)) for z in (50.95,51.29,51.61,53.6,55.54,55.99,56.7)],
    'jar': [((x,53.6),(x,60.4)) for x in (-44.36,-44.85,-44.905,-45.29,-45.75,-46.05)]
         + [((-42.6,z),(-45.75,56.34)) for z in (54.1,55.82,56.34,57.61,58.65)]
}
PAIRS.update({f'{site}/{n}':pair for site,group in GROUPS.items() for n,pair in enumerate(group)})
TICKS=(0,1,2,4,7,11,15,17,18,19,20,21,22,23,27,30,35,38,39,41,45,52,59,60)


def capture(page,path,stage):
    points=sorted({p for pair in PAIRS.values() for p in pair})
    result=page.evaluate(SETUP.replace('montreal','yerevan'),points)
    page.evaluate(SOFTWARE.replace('montreal','yerevan'))
    page.evaluate("async()=>{window.GateMotion=(await import('/rival-motion.js')).RivalMotion}")
    rows=result['results']={}

    def examine(key,a,b,team,low,walk=None):
        yaw=atan2(b['x']-a['x'],b['z']-a['z'])
        camera=dict(**fields(a,'x','y','z'),yaw=yaw,crouching=low,id='observer')
        amount,phase=walk or (0,0)
        config=dict(camera=camera,targets=[dict(**fields(b,'x','z'),crouching=c) for c in (False,True)],
                    model='fitter' if walk else 'wayfinder',base=b['y'],slot=19,targetTeam=team,
                    amount=amount,phase=phase,heading=b.get('yaw',yaw+pi))
        webgl=page.evaluate(ACTOR,config)['samples']
        canvas=page.evaluate('config=>frostActor(config)',config)
        assert key not in rows and len(webgl)==6 and len(canvas)==2
        assert all(s['silhouette']>0 and s['visible']<=s['silhouette'] for s in webgl),key
        rows[key]=dict(config=config,webgl=webgl,canvas=canvas)

    for name,pair in PAIRS.items():
        a,b=[dict(x=x,y=0,z=z) for x,z in pair]
        for team,p,q in [('amber',a,b),('cyan',b,a)]:
            for stance in 'SC':
                examine(f'{name}/{team}/{stance}',p,q,team,stance=='C')

    feed=load(path/f'{stage}-rosevault-contact.json')
    assert result['revision']==feed['mapRevision']
    for r in feed['assignments']:
        frames=r['samples']
        for side,enemy in [('cyan','amber'),('amber','cyan')]:
            seq=[[f['tick'],*(f[enemy][k] for k in ('x','y','z'))] for f in frames]
            gait=page.evaluate(STRIDE,seq)
            for t in TICKS:
                f=frames[t]
                assert f['tick']==t
                examine(f"{r['pair']}/{r['cyanMark']}/{side}/{t}",f[side],f[enemy],enemy,False,gait[t])
    assert len(rows)==4*len(PAIRS)+8*len(TICKS)
    return result


if __name__=='__main__':
    if argv[1]=='fixtures':
        write(Path(argv[2]),PAIRS)
    else:
        with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
            page=chrome.new_page()
            page.goto(argv[1].rstrip('/')+'/health')
            page.evaluate(OPEN)
            write(Path(argv[2]),capture(page,Path(argv[3]),argv[4]))
