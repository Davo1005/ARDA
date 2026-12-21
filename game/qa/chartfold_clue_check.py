"""Check both Atlas builds and archive matched images, or verify the offline report."""
import argparse
import json
from math import hypot
from pathlib import Path
from shutil import copyfile

from chartfold_clue import ROOT, SCRATCH, MODES, SECTORS, STAGES, first, slug, digest
from waystitch_story import read
from chartfold_clue_edges import CASES

KEYS=tuple(slug(v['name']) for v in SECTORS.values())
DETAILS={'water-wide':('water','wideBack'),'brass-key':('platform','platformBack'),
         'pollen':('garden','partialBack'),'bed-nine':('garden','liftedBack'),
         'sunbird':('press','landed'),'winch':('winch','landed')}


def visible(row):
    assert row['visible'] and row['readable'] and row['lines'] and row['clue'] and not row['clipped'],row


def hidden(row):
    assert not row['visible'] and not row['readable'] and row['lines']==0,row


def same_pose(a,b):
    x,y=a['pose'],b['pose']
    assert a['revision']==b['revision'] and a['world']==b['world']
    assert dict(x,yaw=y['yaw'])==y and abs(x['yaw']-y['yaw'])<1e-10,(x,y)


def same_scene(a,b,layout=True):
    same_pose(a,b)
    for key in ['choices','buttons','clue','visible','opening','single']+(['frame','lines'] if layout else []):
        assert a[key]==b[key],(a['world'],key,a[key],b[key])


def check_first(data,after=True):
    entry,old,away,new,next_stop,end=(data[k] for k in ('entry','original','abroad','restored','advanced','end'))
    for row in (entry,old,away,new,next_stop,end):
        assert row['renderer']==data['mode'] and not row['expanded'] and not row['journal']
        assert not any(row['overflow']) and not row['missed'] and row['focus']=='inspect-view',row
    hidden(entry)
    visible(old)
    visible(away)
    assert old['opening'] and new['opening'] and old['choices']==new['choices'] and old['buttons']==new['buttons']
    assert away['world']!=old['world'] and away['clue']!=old['clue'] and away['back'] and not new['back']
    same_pose(old,new)
    if after:
        visible(new)
        same_scene(old,new)
    else:
        hidden(new)
    visible(next_stop)
    assert old['clue']!=next_stop['clue']
    same_scene(entry,end)


def check_details(rows,after):
    water,platform,garden=rows['water'],rows['platform'],rows['garden']
    for name,group in rows.items():
        for step,row in group.items():
            if step=='walk':
                continue
            assert not row['missed'] and not row['clipped'],(step,row)
            if step!='crossing' and (after or step not in ('platformBack','reverseBack')):
                assert not any(row['overflow']),(step,row)
            if row['visible']:
                visible(row)
    for group,prefixes in [(garden,['partial','lifted','lock']),(platform,['platform','reverse']),(water,['wide'])]:
        for prefix in prefixes:
            a,b=group[prefix+'Out'],group[prefix+'Back']
            visible(a)
            same_pose(a,b)
            if after:
                visible(b)
                same_scene(a,b)
            else:
                hidden(b)
    assert '2/3' in garden['partialOut']['clue'] and 'Three flowers' in garden['pollinated']['clue']
    assert garden['liftedOut']['tray']=='Lower cloth' and garden['liftedBack']['tray']==('Lower cloth' if after else 'Lift cloth')
    assert ('Bed 9' in garden['liftedBack']['choices'])==after
    assert 'Pin 1 of 3' in garden['lockOut']['clue'] and 'Ninth bed' in garden['bed']['clue']
    for k in ('platform','reverse'):
        assert platform[k+'Out']['platform']=='Brass key'
        assert platform[k+'Back']['platform']==('Brass key' if after else None)
    if after:
        assert platform['next']['platform']=='Patrol eye' and platform['previous']['platform']=='Water run'
    assert water['dismissedOut']['pose']['zoom'] and not water['wideOut']['pose']['zoom']
    for k in ('dismissed','walk','scenic'):
        hidden(water[k+'Out'])
        same_pose(water[k+'Out'],water[k+'Back'])
        if k=='scenic' and not after:
            visible(water[k+'Back'])
        else:
            hidden(water[k+'Back'])
    x,y=water['landmark']['pose'],water['walkOut']['pose']
    assert hypot(x['x']-y['x'],x['z']-y['z'])>1.25 and water['walk']['stopped']
    assert 'Transfer hose' in water['hose']['clue'] and water['local']['scenic']
    same_scene(water['tug'],water['localBack'])
    assert [water['chain'+k]['world'] for k in ('Start','Middle','End','Back')]==['harbor','depot','observatory','depot']
    assert not water['chainBack']['back'] and water['chainEnd']['back']
    if after:
        same_scene(water['chainMiddle'],water['chainBack'],layout=False)
    else:
        hidden(water['chainBack'])
    for key,caption in [('press','Sunbird print'),('winch','Safe landing')]:
        group=rows[key]
        assert group['landed']['clue'].startswith(caption)
        same_scene(group['rolling'],group['replay'])
        (visible if after else hidden)(group['landed'])


def check(report,archive):
    assert len(KEYS)==len(report['photos'])==24 and set(report['photos'])==set(KEYS)
    for mode in MODES:
        for side in STAGES:
            check_details(report['details'][mode][side],side=='after')
        for key in KEYS:
            pair=report['stories'][mode][key]
            for side in STAGES:
                data=pair[side]
                assert data['mode']==mode and data['touch']==(mode=='webgl') and slug(data['name'])==key
                check_first(data,side=='after')
                if mode=='webgl':
                    assert digest(archive/(side+'-'+key+'.jpg'))==data['restored']['photo']==report['photos'][key][side]
            for k in ('entry','original','advanced','end','abroad'):
                same_scene(pair['before'][k],pair['after'][k],layout=k!='abroad')
    for key,(case,step) in DETAILS.items():
        for side in STAGES:
            expected=report['details']['canvas'][side][case][step]['photo']
            assert digest(archive/'detail'/(side+'-'+key+'.jpg'))==report['detailPhotos'][key][side]==expected
    print('24 sectors, 48 first-stop comparisons, 2 motion suites, 30 paired photos verified.')


def archive(scratch,out):
    report=dict(stories={},details={},photos={},detailPhotos={})
    (out/'detail').mkdir(exist_ok=True,parents=True)
    for mode in MODES:
        def load_pair(key):
            return {side:read(scratch/side/mode/(key+'.json')) for side in STAGES}
        report['stories'][mode]={key:load_pair(key) for key in KEYS}
        suffix='-keys' if mode=='webgl' else '-touch'
        report['details'][mode]={side:{k:read(scratch/side/mode/(k+suffix+'.json')) for k in CASES} for side in STAGES}
    def transfer(group,dest,key,mode,source):
        report[group][key]={}
        for side in STAGES:
            picture=scratch/side/mode/(source+'.jpg')
            copyfile(picture,dest/(side+'-'+key+'.jpg'))
            report[group][key][side]=digest(picture)
    for key in KEYS:
        transfer('photos',out,key,'webgl',key)
    for key,(case,step) in DETAILS.items():
        transfer('detailPhotos',out/'detail',key,'canvas',case+'-touch-'+step)
    check(report,out)
    (out/'report.json').write_bytes((json.dumps(report,ensure_ascii=False,separators=(',',':'))+'\n').encode())


def live(url,touch,folder):
    """One fresh WebGL Water tug round trip on an installed player port."""
    from playwright.sync_api import sync_playwright
    folder=Path(folder)
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        data=first(browser,url,folder,'harbor','webgl',touch)
    check_first(data)
    return dict(clue=data['restored']['clue'],pose=data['restored']['pose'],choices=data['restored']['choices'],
                frame=data['restored']['frame'],revision=data['restored']['revision'],photo=data['restored']['photo'])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('archive','verify'),default='verify',nargs='?')
    parser.add_argument('--folder',type=Path,default=SCRATCH)
    parser.add_argument('--out',type=Path,default=ROOT)
    args=parser.parse_args()
    if args.action=='archive':
        archive(args.folder,args.out)
    else:
        check(read(args.out/'report.json'),args.out)
