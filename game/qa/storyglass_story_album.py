"""Build two replay manifests from the main route and the individual alternate choices."""
from shutil import copyfile

from PIL import Image
from storyglass_story import SECTORS, STAGES, digest, slug
from waystitch_story import read, write

NAMES={slug(value['name']):world for world,value in SECTORS.items()}


def pictures(runs):
    for key,world in NAMES.items():
        scene=runs[key]
        rows=scene['rows']
        name=SECTORS[world]['name']
        for branch,label in rows['entry']['branches'].items():
            first=rows[branch+'-1']
            for stage in (1,2):
                yield key,dict(name=name,world=world,slug=key,branch=branch,label=label,stage=stage)
            for index,text in enumerate(list(first['branches'].values())[1:],1):
                yield key,dict(name=name,world=world,slug=key,branch=branch,label=label,stage=2,
                    choiceIndex=index,choiceLabel=text,sequence=[label,text])


def gallery(data,out,source=None):
    photos={}
    main=[]
    alts=[]
    for key,info in pictures(data['before']['touch']):
        alternate=info.get('choiceIndex',0)
        layout='alternate' if alternate else 'touch'
        step=info['branch']+'-'+str(info['stage'])+(f'-alt{alternate}' if alternate else '')
        base=key+'-'+step
        shot=photos[base]={}
        after=data['after'][layout][key]['rows'][step]
        info.update(clue=after['clue'],choices=list(after['branches'].values()))
        for side in STAGES:
            row=data[side][layout][key]['rows'][step]
            assert not row['pose']['zoom'] and row['renderer']=='webgl' and row['size']==[568,320]
            assert row['clue']==info['clue'] and list(row['branches'].values())==info['choices']
            path=out/(side+'-'+base+'.jpg')
            if source:
                copyfile(source/side/layout/(base+'.jpg'),path)
            info[side]=path.name
            shot[side]=digest(path)
            assert shot[side]==row['photo']
            with Image.open(path) as image:
                assert image.format=='JPEG' and image.size==(568,320)
                image.verify()
        (alts if alternate else main).append(info)
    assert len(main)==70 and len(alts)==31 and len(photos)==101
    for filename,table in (('manifest.json',main),('alternates.json',alts)):
        if source:
            write(out/filename,table)
        assert read(out/filename)==table
    return photos
