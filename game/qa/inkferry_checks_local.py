"""Rime Ferry two-sided rig checks and approaching the channel with a held or moving C7."""
from math import atan2, pi
from pathlib import Path
from sys import argv
from playwright.sync_api import sync_playwright

from goldspoke_checks_masks import ACTOR, SETUP, SOFTWARE, OPEN, STRIDE, fields, write
from lampline_check import load

# Approach ticket and chart tables, then inspect each end of the print-room through path.
GROUPS = {
    'ticket': [((-10.95,z),(-15.65,z)) for z in (-18.77,-18.62,-17.85,-16.86,-16.75)]
              + [((-14.85,-17.85),(-15.87,z)) for z in (-19.44,-19.10,-16.0)],
    'porch': [((x,-18 if x>-14 else -17.85),(max(x,-15.27),-13.65)) for x in (-15.85,-15.63,-14.78,-13.98,-13.72)]
             + [((-14.78,-13.65),(-6.8,-12.8))],
    'table': [((-6.8,-12.8),(x,-5.66)) for x in (-7.65,-6.80,-5.64)]
             + [((-6.8,-6.3),(-10.45,z)) for z in (-5.58,-6.10,-6.59,-7.1,-8.65)],
    'bank': [((-10.45,-8.65),(x,-.52)) for x in (-10.45,-9.41,-8.18,-6.91)],
    'door': [((-10.45,z),(-6.91,z)) for z in (-1.77,-1.56,-1.53,-.52,.47,.52,.89)]
            + [((-10.45,-.52),(x,-1.88)) for x in (-8.25,-7.8,-6.91,-6.12,-5.59)],
    'bench': [((-6.91,1.37),(x,-1.88)) for x in (-8.19,-7.65,-6.91,-6.28,-5.62)],
    'bridge': [((x,-.52),(x,2.86)) for x in (-7.57,-7.32,-7.27,-6.91,-6.28,-5.62)]
              + [((-6.91,-.52),(x,3.87)) for x in (-8.55,-7.82,-6.28,-5.35)],
}
PAIRS={f'{site}/{n}':pair for site,group in GROUPS.items() for n,pair in enumerate(group)}
TICKS=(*range(185,189),*range(319,325),405)


def capture(page,path,stage):
    points=sorted({p for pair in PAIRS.values() for p in pair})
    result=page.evaluate(SETUP.replace('montreal','stockholm'),points)
    page.evaluate(SOFTWARE.replace('montreal','stockholm'))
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
    for policy in ('contact','parked'):
        feed=load(path/f'{stage}-rime-{policy}.json')
        assert result['revision']==feed['mapRevision']
        for r in feed['assignments']:
            frames=r['samples']
            for side,enemy in [('cyan','amber'),('amber','cyan')]:
                seq=[[f['tick'],*(f[enemy][k] for k in ('x','y','z'))] for f in frames]
                gait=page.evaluate(STRIDE,seq)
                for t in TICKS:
                    f=frames[t]
                    assert f['tick']==t and (f['cyan']['id'],f['amber']['id'])==('c7','a8')
                    examine(f"{policy}/{r['cyanMark']}/{side}/{t}",f[side],f[enemy],enemy,False,gait[t])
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
