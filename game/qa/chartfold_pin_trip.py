"""Exercise pin replacement, longer names, filters and both atlas cameras."""
from place_postcard_check import download_journal_copy
from seedrise_jar import FILTERS
from chartfold_pin import (SCREENS, SIZES, arguments, expect, name, ready, rotate, screen, slug,
                           start, sync_playwright, travel, write, same_camera)

CASES=(
    ('cloudbell-conservatory','reedline-conservatory','front'),
    ('reedline-conservatory','cloudbell-conservatory','front'),
    ('saffron-tideworks','montreal','crew'),
    ('depot','harbor','machine')
)
MODES=('webgl','canvas')


def preview(t,card,fresh,xy=None):
    p=t.page
    button=p.locator('#journal-postcard-open' if fresh else '#journal-pins li:first-child button:first-child')
    if xy is None:
        button.tap()
    else:
        p.touchscreen.tap(*xy)
    p.locator('#postcard-preview-image').evaluate('img=>img.decode()')
    expect(p.locator('#postcard-preview-label')).to_have_text(p.locator('#journal-postcard-label').inner_text())
    download_journal_copy(p,card,lambda b:b.tap())
    t.tap('postcard-preview-close')
    expect(button).to_be_focused()


def journey(browser,url,folder,origin,target,angle,mode):
    t,card,pose=start(browser,url,folder,origin,mode,mode+'-')
    prefix=mode+'-'+slug(name(target))
    pictures=target=='reedline-conservatory' and mode=='webgl'
    p=t.page
    travel(t,target,angle)
    samples=[]
    for w,h in SCREENS:
        rotate(t,(w,h))
        pic=prefix+f'-{w}.jpg' if pictures and w in (320,568) else None
        row=screen(t,'retained',pic)
        assert row['probe']['count']==1 and row['probe']['pin']['disabled']
        assert row['probe']['label']==name(origin)+' · '+card['caption']
        samples.append(row)
    rotate(t,SIZES[0])
    filters={}
    for f in FILTERS:
        t.choose(f)
        sample=t.sample(f)
        filters[f]=dict(list=sample['list'],overflow=sample['overflow'],hint=sample['hint'])
    t.choose('postcard')
    recent=t.probe()['recent']
    preview(t,card,True,recent['xy'] if recent['hit'] else None)
    t.remove()
    t.choose('walks')
    t.choose('postcard')
    repin=t.pin(t.probe())
    assert repin['done']['label']==samples[0]['probe']['label']
    t.tap('journal-toggle')
    unzoomed=t.sample('unzoomed')
    t.tap('inspect-magnify')
    enlarged=t.sample('enlarged')
    assert enlarged['pose']['zoom']!=unzoomed['pose']['zoom']
    place=p.evaluate('placeAtCamera()')
    new=t.save(prefix+'-replacement.png',place)
    t.tap('journal-toggle')
    t.choose('postcard')
    fresh=t.probe()
    assert fresh['count']==1 and fresh['art']!=repin['done']['art']
    assert fresh['pinned']==repin['done']['pinned'] and not fresh['pin']['disabled']
    pinned=t.pin(fresh)
    if pictures:
        t.photo(prefix+'-new.jpg')
    assert [item['art'] for item in pinned['done']['pinned']]==[fresh['art'],repin['done']['art']]
    preview(t,new,False)
    t.export(card,'#journal-pins li:nth-child(2) button:first-child')
    t.remove()
    t.remove()
    t.tap('journal-toggle')
    t.tap('inspect-magnify')
    assert t.sample('restored')['pose']==unzoomed['pose']
    p.locator('[data-key=ArrowLeft]').tap()
    p.wait_for_timeout(245)
    motion=p.evaluate('visit')
    p.wait_for_timeout(110)
    assert motion==p.evaluate('visit') and motion['yaw']!=unzoomed['pose']['yaw']
    t.tap('journal-city-return')
    ready(t,origin)
    back=t.sample('back')['pose']
    assert same_camera(back,pose),(origin,back,pose)
    result=dict(t.finish(),sender=name(origin),destination=name(target),angle=angle,samples=samples,
                filters=filters,retained=repin,replacement=pinned,turn=motion['yaw']-unzoomed['pose']['yaw'])
    write(folder/(prefix+'.json'),result)
    print(prefix,angle,[(r['probe']['pin']['edge'],r['probe']['statusBox']['edge'])for r in samples],flush=True)


if __name__=='__main__':
    args=arguments(__doc__)
    folder=args.folder/args.side/'trips'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in MODES:
            for origin,destination,angle in CASES:
                if args.sectors and destination not in args.sectors:
                    continue
                if args.resume and (folder/(mode+'-'+slug(name(destination))+'.json')).exists():
                    continue
                journey(browser,args.url,folder,origin,destination,angle,mode)
