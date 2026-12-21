"""Check matched Waypane and Towline touch runs and build the compact gallery."""
import argparse
from pathlib import Path
from shutil import copyfile

from PIL import Image
from towline_touch import ROOT, SCRATCH, SIZES, STAGES, digest, manifest, read, write

EXTRAS={
    'webgl-320-landscape-2':(568,320), 'webgl-320-landscape-1':(568,320),
    'webgl-320-rotated-walks-2':(568,320), 'webgl-320-portrait-1':(320,568),
    'webgl-360-landscape-2':(640,360), 'webgl-390-landscape-2':(844,390),
    'canvas-320-portrait-2':(320,568), 'webgl-320-water-6':(320,568)
}
PARTS=('high','low','fish','gauge','paint')


def compare(scratch,key,steps,cards,counts):
    old,new=(read(scratch/tag/(key+'.json')) for tag in STAGES)
    assert old['revision']==new['revision'] and old['name']==new['name']
    for tag,data in zip(STAGES,(old,new)):
        assert len(data['rows'])==steps and len(data['cards'])==cards
        assert data['exitFocus']=='inspect-lobby' and not data['errors']
        folder=scratch/tag/Path(key).parent
        for card in data['cards']:
            assert card['exactFrame'] and card['sha256']==digest(folder/card['file'])
        for file,sha in data['photos'].items():
            assert digest(folder/file)==sha
        total=counts[tag]
        total['screens']+=steps
        total['postcards']+=cards
        for screen in data['rows']:
            total['overflow']+=int(any(screen['overflow']))
            total['missedHint']+=int(screen['hint'] is False)
            total['readableClues']+=int(screen['readable'] is True)
            assert screen['readable'] is not False and not screen['clipped']
            if 'geometry' in screen:
                total['projections']+=1
            if tag=='before':
                continue
            assert not any(screen['overflow']) and screen['hint'] is not False
            assert not screen['tapMiss'] or (screen['filter']=='postcard' and
                                            screen['tapMiss']==['journal-pin'])
            assert all(min(w,h)>=44 for button,w,h in screen['buttons']
                       if button not in ('journal-filter','journal-pin'))
            if 'geometry' in screen:
                parts=screen['geometry']['parts']
                for name in PARTS[:3] if screen['pose']['zoom'] else PARTS:
                    part=parts[name]
                    assert part['margin']>0 and not part['overlap'],(key,screen['step'],name,part)
    for a,b in zip(old['rows'],new['rows']):
        for k in ('step','renderer','pose','focus','choices','clue','badge','water','filter','expanded','single'):
            assert a[k]==b[k],(key,a['step'],k)
    for a,b in zip(old['cards'],new['cards']):
        assert a['caption']==b['caption'] and a['pose']==b['pose']
        if a['frame']==b['frame']:
            assert a['sha256']==b['sha256']
            counts['sameSizeSameBytes']+=1
    return old,new


def sectors(scratch,counts):
    pairs=[]
    for item in manifest():
        old,new=compare(scratch,item['slug'],12,1,counts)
        assert old['name']==item['name']
        for session in (old,new):
            rows=session['rows']
            assert session['travel']['distance']>0 and session['travel']['stopped']
            assert rows[1]['pose']['zoom']!=rows[6]['pose']['zoom']
            for i in (0,5):
                entry,story,journal,back,end=rows[i:i+5]
                assert entry['pose']==end['pose'] and entry['frame']==end['frame']
                assert journal['filter']=='all' and not back['filter']
                assert story['frame']==back['frame']==session['cards'][0]['frame']
                assert story['readable'] and story['choices']
                a,b=story['pose'],back['pose']
                assert dict(a,yaw=b['yaw'])==b and abs(a['yaw']-b['yaw'])<1e-10
        for a,b in zip(old['rows'],new['rows']):
            assert b['opening']==(b['step'] not in ('entry','return'))
            assert b['tug']==(b['opening'] and new['name']=='Breakwater')
            assert b['hint'] and not b['tapMiss'] and len(b['touch'])==5
            if not b['opening']:
                assert b['frame']==a['frame']
        first=rows[1]
        pairs.append(dict(name=item['name'],revision=new['revision'],zoom=2 if first['pose']['zoom'] else 1,
                          beforeFrame=old['rows'][1]['frame'],afterFrame=first['frame'],
                          journalFrame=rows[2]['frame'],metres=new['travel']['distance']))
    return pairs


def margins(row):
    return {k:row['geometry']['parts'][k]['margin'] for k in PARTS}


def deep(scratch,counts):
    result=[]
    for w,h in SIZES:
        reference=None
        for mode in ('webgl','canvas'):
            both=compare(scratch,f'tug/{mode}-{w}',35,4,counts)
            summary={}
            for tag,run in zip(STAGES,both):
                assert run['renderer']==mode
                rows=run['rows']
                assert len([r for r in rows if r['water']])==2
                if tag=='after':
                    assert all(r['tug'] and r['opening'] for r in rows[1:21])
                    assert all(not r['tug'] and not r['opening'] for r in rows[21:])
                summary[tag]={r['step']:dict(frame=r['frame'],overflow=r['overflow'][1],
                    **(dict(clearance=margins(r)) if 'geometry' in r else {}))
                    for r in rows if r['step'].startswith(('portrait-','landscape-','rotated-walks-'))}
            if reference is None:
                reference=summary
            else:
                assert reference==summary
        result.append(dict(size=[w,h],**reference))
    for mode in ('webgl','canvas'):
        old,new=compare(scratch,'pin/'+mode+'-pin',2,1,counts)
        assert new['rows'][0]['pose']['zoom'] is False and new['rows'][1]['water']
        assert new['pinScroll'][1]>0
        mark=dict(before=old['pinScroll'],after=new['pinScroll'],
                  pumpDial=margins(new['rows'][0])['gauge'])
        if mode=='webgl':
            pin=mark
        else:
            assert pin==mark
    return result,pin


def controls(scratch):
    out={}
    for stage in STAGES:
        checks=read(scratch/stage/'tug/controls.json')
        for journal in checks['journal']:
            assert journal['ready']['atlas']['hit'] and journal['scrolled']['filter']['hit']
            if stage=='after':
                assert journal['initial']['atlas']['hit'] and journal['initial']['filter']['hit']
        for mode in ('webgl','canvas'):
            left,right,down,up,run,duck=checks['inputs'][mode]
            assert left['turn']<0<right['turn']
            assert run['metres']<down['metres']<duck['metres']<0<up['metres']
            assert duck['crouched'] and not run['crouched']
        out[stage]=checks
    return out


def pictures():
    for tag in STAGES:
        for item in manifest():
            yield tag,item['slug']+'.jpg',item[tag],(320,568)
        for name,size in EXTRAS.items():
            yield tag,'tug/'+name+'.jpg',f'tug/{tag}-{name}.jpg',size


def seal(scratch):
    counts={tag:dict(screens=0,overflow=0,missedHint=0,readableClues=0,
                     postcards=0,projections=0) for tag in STAGES}
    counts['sameSizeSameBytes']=0
    pairs=sectors(scratch,counts)
    views,pin=deep(scratch,counts)
    data=dict(counts=counts,pairs=pairs,tug=views,pin=pin,controls=controls(scratch),photos={})
    (ROOT/'tug').mkdir(parents=True,exist_ok=True)
    for tag,source,filename,size in pictures():
        path=scratch/tag/source
        with Image.open(path) as image:
            assert image.size==size
        copyfile(path,ROOT/filename)
        data['photos'][filename]=digest(path)
    write(ROOT/'manifest.json',manifest())
    write(ROOT/'measurements.json',data)


def verify():
    data=read(ROOT/'measurements.json')
    assert read(ROOT/'manifest.json')==manifest()
    assert len(data['pairs'])==24 and len(data['tug'])==3
    for item,pair in zip(manifest(),data['pairs']):
        assert item['name']==pair['name']
        assert pair['beforeFrame'][0]==pair['afterFrame'][0]==288
        assert pair['afterFrame'][1]>pair['beforeFrame'][1] and pair['metres']>0
    for tag in STAGES:
        values=data['counts'][tag]
        assert values['screens']==502 and values['postcards']==50 and values['projections']==88
    assert data['counts']['after']['overflow']==data['counts']['after']['missedHint']==0
    assert len(data['photos'])==len(list(pictures()))
    for _,_,filename,size in pictures():
        assert digest(ROOT/filename)==data['photos'][filename]
        with Image.open(ROOT/filename) as image:
            assert image.size==size
    print('Verified',data['counts'])


if __name__=='__main__':
    reader=argparse.ArgumentParser(description=__doc__)
    reader.add_argument('action',choices=('seal','verify'))
    reader.add_argument('--folder',type=Path,default=SCRATCH)
    args=reader.parse_args()
    if args.action=='seal':
        seal(args.folder)
    verify()
