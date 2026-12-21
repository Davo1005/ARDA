"""Rotate a Water tug visit and carry two pinned postcards through an atlas trip."""
from moorleaf_pin import Journal,args_for,expect,sync_playwright,write
from seedrise_jar import FILTERS
from towline_touch import SIZES, SECTORS


def trip(browser,url,folder,mode,size):
    w,h=size
    t=Journal(browser,url,'harbor',folder,mode,size)
    p=t.page
    prefix=f'{mode}-{w}'
    snaps={}

    def view(key,photo=False):
        t.settle()
        state=snaps[key]=t.probe()
        t.sample(key)
        if photo and mode=='webgl' and w==320:
            t.photo(prefix+'-'+key+'.jpg')
        return state

    def rotate(turn):
        x,y=(h,w) if turn else (w,h)
        p.set_viewport_size(dict(width=x,height=y))
        p.wait_for_function('([x,y])=>innerWidth===x && innerHeight===y',arg=[x,y])
        t.settle()

    def ready(world):
        p.wait_for_function('w=>window.arena?.world===w',arg=world)
        expect(p.locator('#inspect-postcard')).to_be_enabled()
        t.name=SECTORS[world]['name']
        t.world=world

    start=t.sample('entry')
    t.tap('inspect-story')
    t.sample('story')
    card=t.save(prefix+'-first.png','Water tug')
    t.show_card('Water tug')
    filters={}
    for choice in FILTERS:
        t.choose(choice)
        filters[choice]=p.locator('#journal-places li').count()
    t.choose('postcard')
    view('first',True)
    rotate(True)
    view('landscape',True)
    rotate(False)
    original=view('upright')
    t.pin(original)
    t.export(card)
    view('pinned',True)
    # Save the visible 1× frame while the journal is still scrolled down to the pin list.
    t.tap('inspect-magnify')
    departing=t.sample('wider')['pose']
    assert not departing['zoom']
    second=t.save(prefix+'-second.png','Water tug')
    expect(p.locator('#journal-pin')).to_be_enabled()
    fresh=view('new-upload',True)
    t.pin(fresh)
    t.export(second)
    t.export(card,'#journal-pins li:nth-child(2) button:first-child')
    t.choose('all')
    t.tap('journal-atlas-open')
    atlas=p.locator('#atlas-world')
    expect(atlas).to_have_value('harbor')
    t.tap('atlas-next')
    t.tap('atlas-prev')
    expect(atlas).to_have_value('harbor')
    atlas.select_option('depot')
    for angle in ('crew','machine','front'):
        t.tap('atlas-'+angle)
        expect(p.locator('#atlas-'+angle)).to_have_attribute('aria-pressed','true')
        p.locator('#atlas-new').evaluate('img=>img.decode()')
    t.tap('atlas-visit')
    ready('depot')
    t.tap('journal-toggle')
    t.choose('postcard')
    assert view('arrived',True)['count']==2
    expect(p.locator('#journal-postcard-label')).to_have_text('Breakwater · Water tug')
    t.export(second,'#journal-postcard-open')
    t.tap('journal-toggle')
    t.tap('inspect-story')
    step=t.sample('other')
    place=step['clue'].split(' · ')[0]
    replacement=t.save(prefix+'-replacement.png',place)
    t.show_card(place)
    snap=view('replacement',True)
    t.pin(snap)
    t.export(replacement,photo=prefix+'-preview.jpg' if w==320 and mode=='webgl' else None)
    view('list',True)
    t.export(second,'#journal-pins li:nth-child(2) button:first-child')
    t.export(card,'#journal-pins li:nth-child(3) button:first-child')
    for i in range(3):
        t.remove()
    assert view('empty')['count']==0
    t.tap('journal-city-return')
    ready('harbor')
    back=t.sample('back')
    assert back['pose']==departing
    t.tap('inspect-frontline')
    assert t.sample('returned')['pose']==start['pose']
    # A full exit forgets the latest card and a removed card stays removed.
    t.tap('inspect-close')
    t.tap('inspect-lobby')
    ready('harbor')
    t.tap('journal-toggle')
    t.choose('postcard')
    expect(p.locator('#journal-pin')).to_be_hidden()
    expect(p.locator('#journal-postcard-open')).to_be_hidden()
    expect(p.locator('#journal-pins')).to_have_js_property('childElementCount',0)
    t.tap('journal-toggle')
    data=dict(t.finish(),snaps=snaps,filters=filters)
    write(folder/(prefix+'.json'),data)
    print(prefix,[(k,s['scroll'][1],s['pin']['edge']) for k,s in snaps.items() if k in ('first','landscape','upright','new-upload','replacement')],flush=True)


if __name__=='__main__':
    args=args_for(__doc__)
    folder=args.folder/args.side/'trip'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for mode in ('webgl','canvas'):
            for size in SIZES:
                if args.resume and (folder/f'{mode}-{size[0]}.json').exists():
                    continue
                trip(browser,args.url,folder,mode,size)
