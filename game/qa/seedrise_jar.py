"""Rehearse the carving, the journal and the return from another district."""
import argparse
import gzip
import json
import math
from pathlib import Path
import shutil

import waystitch_jar as wide
from presswell_jar import TRAIL, WIDTHS, read, write, digest

ROOT = Path(__file__).resolve().parents[1]/'verification/arda-worlds/seedrise/jar'
FILTERS = ('walks', 'landmarks', 'remaining', 'album', 'postcard', 'all')
ENGINES = ('webgl','canvas')
BUILDS = ('before','after')


def record(browser, url, folder, width, engine, trial=False):
    from playwright.sync_api import expect
    from platform_tour_check import OBSERVE
    from world_scenic_check import observe
    from place_postcard_check import download, download_journal_copy

    touch = width == 320
    sizes = wide.SIZES if touch else wide.DESKTOP
    if engine == 'canvas':
        sizes = sizes[:1]
    page = browser.new_page(viewport=dict(width=width,height=sizes[0][1]),is_mobile=touch,
                            has_touch=touch,reduced_motion='reduce')
    page.set_default_timeout(10000)
    errors, frames, filters, photos, returns = [], {}, {}, [], []
    page.on('pageerror',lambda e:errors.append(str(e)))
    closed = {}
    if trial:
        assert touch
        # Only this page tests using the existing eye drop while the journal is open.
        def adjust(route):
            response = route.fetch()
            marker = b'finePointer.matches){\n        const aspect=inspectionView.clientWidth'
            replacement = b'(finePointer.matches || !element("field-journal").hidden)){\n        const aspect=inspectionView.clientWidth'
            source = response.body().replace(b'\r\n',b'\n')
            assert source.count(marker)==1
            route.fulfill(response=response,body=source.replace(marker,replacement))
        page.route('**/client.js',adjust)
    page.goto(url.rstrip('/')+'/?world=marrakesh',wait_until='domcontentloaded')

    def button(node):
        node.tap() if touch else node.press('Enter')

    def press(name, label=None):
        b = page.locator('#'+name)
        if label:
            expect(b).to_have_text(label)
        button(b)

    def settle():
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(r))))')

    def sample():
        settle()
        value = page.evaluate(wide.SAMPLE)
        assert value['tag'] and not value['expanded']
        assert value['ray']['backend']==engine
        value['projection'] = wide.project(geometry,value)
        return value

    def select(name):
        page.locator('#journal-filter').select_option(name)
        settle()

    def photo(name):
        filename = f'{name}-{width}.jpg'
        page.screenshot(path=folder/filename,quality=91)
        photos.append(filename)

    press('arda-intro-skip')
    observe(page)
    page.evaluate(OBSERVE.replace('window.arena =','window.host=this;window.eyeDrop=p.exploreEyeDrop??0;window.arena ='))
    press('inspect-lobby')
    page.wait_for_function("window.arena?.world==='marrakesh' && window.visit?.zoom===false")
    origin = page.evaluate('visit')
    geometry = page.evaluate(wide.VERTICES)
    page.evaluate(wide.TRACE)
    revision = page.evaluate('arena.mapRevision')
    journal = page.locator('#field-journal')
    for answer in ('original','match'):
        for label in TRAIL:
            press('inspect-story',label)
        if answer=='original':
            press('inspect-story','Notched')
        else:
            press('inspect-story-other','Smooth')
            press('inspect-story','See original')
        page.wait_for_function("visit.x===8.233 && visit.z===-16.7 && visit.zoom")
        start = sample()
        for zoom in (2,1):
            press('journal-toggle')
            expect(journal).to_be_visible()
            select('all')
            for w,h in sizes:
                page.set_viewport_size(dict(width=w,height=h))
                frame = sample()
                assert frame['camera']['zoom']==(zoom==2)
                frame['viewport'] = [w,h]
                frames[f'{answer}-{zoom}-{w}'] = frame
                if engine=='webgl' and answer=='match' and w in (320,1120,1280):
                    photo(f'open-{zoom}-{w}')
            page.set_viewport_size(dict(width=width,height=sizes[0][1]))
            settle()
            press('journal-toggle')
            expect(journal).to_be_hidden()
            if trial:
                closed[answer+('1' if zoom==1 else '')+'-320'] = sample()
            press('inspect-magnify')
            settle()
        back = sample()
        assert back['camera']==start['camera'] and back['size']==start['size']
        if answer=='match':
            press('journal-toggle')
            expect(journal).to_be_visible()
            shot = sample()
            card = download(page,'marrakesh','Jar carving',folder/f'jar-{width}.png',lambda:press('inspect-postcard'))
            assert card['frame']==shot['size']
            for name in FILTERS:
                select(name)
                value = sample()
                assert value['camera']==start['camera']
                filters[name] = dict(count=page.locator('#journal-places li').count(),
                                     overflow=value['overflow'],size=value['size'],projection=value['projection'])
                if name=='postcard':
                    press('journal-postcard-open')
                    expect(page.locator('#postcard-preview')).to_be_visible()
                    download_journal_copy(page,card,button)
                    press('postcard-preview-close')
                    expect(page.locator('#journal-postcard-open')).to_be_focused()
                    press('journal-pin')
                    expect(page.locator('#journal-pin')).to_have_text('Pinned')
                    saved = page.locator('#journal-pins li button').first
                    button(saved)
                    expect(page.locator('#postcard-preview')).to_be_visible()
                    download_journal_copy(page,card,button)
                    press('postcard-preview-close')
                    expect(saved).to_be_focused()
                if engine=='webgl' and name=='walks':
                    photo('walks')
            assert filters['walks']['count']>0 and filters['remaining']['count']>0
            assert filters['landmarks']['count']>0 and filters['album']['count']==0
            # A trip to a landmark preserves both the original route and zoom.
            select('landmarks')
            target = page.locator('button[data-landmark]:enabled:not([data-landmark="marrakesh"])').first
            destination = target.get_attribute('data-landmark')
            button(target)
            page.wait_for_function('key=>arena.world===key',arg=destination)
            press('journal-city-return')
            page.wait_for_function("arena.world==='marrakesh' && visit.x===8.233 && visit.zoom")
            page.evaluate(wide.TRACE)
            restored = sample()
            assert restored['camera']==start['camera']
            expect(journal).to_be_hidden()
            press('journal-toggle')
            select('postcard')
            saved = page.locator('#journal-pins li button').first
            button(saved)
            download_journal_copy(page,card,button)
            if engine=='webgl':
                photo('pinned')
            press('postcard-preview-close')
            select('all')
            press('journal-toggle')
        press('inspect-frontline','Return to start')
        page.wait_for_function('expected=>Object.keys(expected).every(k=>expected[k]===visit[k])',arg=origin)
        expect(page.locator('#inspect-story')).to_have_text('Find the forgery')
        returns.append(page.evaluate('visit'))
    press('inspect-close')
    page.close()
    assert not errors
    return dict(width=width,revision=revision,frames=frames,filters=filters,card=card,downloads=4,
                **({'closed':closed} if trial else {}),
                destination=destination,restored=restored['camera'],returns=returns,errors=errors,photos=photos)


def capture(url, folder, engine, widths=WIDTHS, trial=False):
    from playwright.sync_api import sync_playwright
    folder.mkdir(parents=True,exist_ok=True)
    args = ['--mute-audio']+(['--disable-webgl'] if engine=='canvas' else [])
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=args) as browser:
        for width in widths:
            row = record(browser,url,folder,width,engine,trial)
            write(folder/f'{engine}-{width}.json',row)
            print(engine,width,len(row['frames']),'journal positions, six filters, four downloads',flush=True)


def check_journal(row, closed, engine):
    width = row['width']
    assert not row['errors'] and row['revision']==closed['revision']
    assert row['returns']==[closed['reopened']['camera']]*2
    assert row['destination'] and row['destination']!='marrakesh'
    assert row['restored']==closed['poses'][f'match-{width}']['camera']
    card = row['card']
    assert row['downloads']==4 and card['exactFrame'] and card['caption']=='Jar carving'
    assert card['frame']==row['frames'][f'match-2-{width}']['size']
    assert list(row['filters'])==list(FILTERS)
    assert [v['count'] for v in row['filters'].values()]==[22,24,11,0,0,11]
    assert all(v['projection']['bottomPx']>0 for v in row['filters'].values())
    assert len(row['frames'])==(4 if engine=='canvas' else 24 if width==320 else 44)
    for key,v in row['frames'].items():
        answer,zoom,w = key.split('-')
        normal = closed['poses'][answer+('1' if zoom=='1' else '')+'-'+w]
        assert v['camera']==normal['camera'] and v['viewport']==normal['viewport']
        assert v['size'][0]==normal['size'][0] and v['ray']['backend']==engine
        assert wide.project(closed['geometry'],v)==v['projection']
        if width==320 and zoom=='1':
            assert v['projection']['below']==13 and -2.63<v['projection']['bottomPx']<0
        else:
            assert v['projection']['below']==0 and v['projection']['bottomPx']>0


def check_closed(earlier,now):
    for row in (earlier,now):
        wide.guards(row,True)
        assert row['errors']==[] and len(row['geometry'])==98
        assert len(row['returns'])==2 and len(row['controls'])==3
        assert all(not v['tag'] and not v['eyeDrop'] for v in row['controls']+row['returns']+[row['reopened']])
        assert all(v['camera']==row['reopened']['camera'] for v in row['returns'])
        assert len(row['cards'])==2 and all(c['exactFrame'] for c in row['cards'])
        for v in row['poses'].values():
            assert v['projection']==wide.project(row['geometry'],v)
            assert v['projection']['bottomPx']>0 and not v['overflow'] and v['edge']>=0
    # Walking samples depend on when the browser first sees the held key.
    assert {k:v for k,v in earlier.items() if k!='free'}=={k:v for k,v in now.items() if k!='free'}


def compare_open(old,new):
    changes = {}
    for key,item in new['frames'].items():
        prior = old['frames'][key]
        assert not item['overflow'] and item['edge']>=0
        assert all(dx==dy==0 and edge>=0 for _,_,dx,dy,edge in item['buttons'].values())
        assert item['size']==new['frames'][key.replace('match','original')]['size']
        assert item['projection']['horizontalDegrees']>=prior['projection']['horizontalDegrees']
        if item==prior:
            continue
        assert new['width']==1120 and key.startswith('match-')
        assert prior['overflow']>0 and item['size'][1]<prior['size'][1]
        assert item['camera']==prior['camera'] and item['size'][0]==prior['size'][0]
        changes[key] = dict(before=prior['size'],after=item['size'],overflowPx=prior['overflow'])
    assert all(not v['overflow'] for v in new['filters'].values())
    assert old['destination']==new['destination']
    if new['width']==320:
        assert old==new
    return changes


def check_trial(current,probe,closed):
    assert {k:v for k,v in probe.items() if k not in ('closed','frames')}=={
        k:v for k,v in current.items() if k!='frames'}
    assert len(probe['closed'])==4
    for name,v in probe['closed'].items():
        assert all(item==closed['poses'][name][k] for k,item in v.items())
    margins = []
    for key,v in probe['frames'].items():
        prev = current['frames'][key]
        if '-2-' in key:
            assert v==prev
            continue
        for k in ('camera','size','buttons','viewport','overflow','edge'):
            assert v[k]==prev[k]
        assert v['eyeDrop']==.055 and prev['eyeDrop']==0
        assert wide.project(closed['geometry'],v)==v['projection']
        assert v['projection']['horizontalDegrees']==prev['projection']['horizontalDegrees']
        assert v['projection']['bottomPx']>1
        margins.append([prev['projection']['bottomPx'],v['projection']['bottomPx']])
    return margins


def check_zoom(first, second):
    # The independent run includes expanded views, movement and two closed-journal downloads.
    assert first['zoom']['cards']==second['zoom']['cards']
    for run in (first,second):
        extra = run['zoom']
        w = extra['width']
        states = extra['checks']
        assert extra['revision']==run['closed']['revision'] and not extra['errors']
        assert len(extra['cards'])==2 and all(c['exactFrame'] for c in extra['cards'])
        for card in extra['cards']:
            assert card['frame']==states[Path(card['file']).stem]['size']
        for tag,frame in states.items():
            assert frame['camera']['zoom'] and not frame['eyeDrop']
            if 'Journal' in tag:
                ref = run['journal']['frames'][tag.replace('Journal-','-2-')]
            elif tag in run['closed']['poses']:
                ref = run['closed']['poses'][tag]
            else:
                continue
            assert all(ref[k]==v for k,v in frame.items())
        for name in ('original','match'):
            start = states[f'{name}-{w}']
            back = states[f'{name}Restored-{w}']
            assert start['camera']==back['camera'] and start['size']==back['size']
        if w==1120:
            assert states['Control']['camera']['crouch']
            assert math.isclose(states['Control']['ray']['eye'],.19)
            assert states['ArrowLeft']['camera']['yaw']!=math.pi and states['w']['camera']['z']!=-16.7
            assert states['w']['ray']['eye']==1.33 and states['w']['camera']['y']==0


def compare_runs(data):
    matches = []
    for engine in ENGINES:
        for width in WIDTHS:
            key = f'{engine}-{width}'
            first,second = [data[name][key] for name in BUILDS]
            check_closed(first['closed'],second['closed'])
            for run in (first,second):
                journal = run['journal']
                check_journal(journal,run['closed'],engine)
            if engine=='webgl':
                check_zoom(first,second)
            changes = compare_open(first['journal'],second['journal'])
            trial = check_trial(second['journal'],data['trial'][engine],second['closed']) if width==320 else []
            matches.append(dict(backend=engine,width=width,closed=len(second['closed']['poses']),
                                opened=len(second['journal']['frames']),changes=changes,trialMarginsPx=trial,
                                downloads=second['journal']['downloads']+2+(2 if engine=='webgl' else 0),
                                restored=True))
    assert [m['closed'] for m in matches]==[88,48,8,8]
    assert [len(m['changes']) for m in matches]==[20,0,2,0]
    assert [len(m['trialMarginsPx']) for m in matches]==[0,12,0,2]
    return matches


def load_runs(folder):
    data = dict(before={},after={},trial={})
    for stage in BUILDS:
        for engine in ENGINES:
            source = folder/stage if engine=='webgl' else folder/stage/'canvas'
            for width in WIDTHS:
                key = f'{engine}-{width}'
                item = data[stage][key] = dict(closed=read(source/f'visit-{width}.json'),
                                             journal=read(source/f'{key}.json'))
                if engine=='webgl':
                    item['zoom'] = read(source/f'zoom-{width}.json')
    for engine in ENGINES:
        trial = folder/'trial' if engine=='webgl' else folder/'trial'/'canvas'
        data['trial'][engine] = read(trial/f'{engine}-320.json')
    return data


def photo_names(data):
    photos = {}
    for width in WIDTHS:
        run = data['after'][f'webgl-{width}']['journal']
        for source in run['photos']:
            label = source.removesuffix(f'-{width}.jpg')+'.jpg' if source.startswith('open-') else source
            photos[label] = source
        photos[run['card']['file']] = run['card']['file']
    assert len(photos)==12
    return photos


def seal(folder):
    data = load_runs(folder)
    matches = compare_runs(data)
    ROOT.mkdir(exist_ok=True,parents=True)
    archive = ROOT/'records.json.gz'
    archive.write_bytes(gzip.compress(json.dumps(data,separators=(',',':')).encode(),mtime=0))
    photos = {}
    for name,source in photo_names(data).items():
        photos[name] = {}
        for stage in BUILDS:
            target = ROOT/f'{stage}-{name}'
            shutil.copyfile(folder/stage/source,target)
            photos[name][stage] = digest(target)
    trial = ROOT/'trial-open-1-320.jpg'
    shutil.copyfile(folder/'trial'/'open-1-320-320.jpg',trial)
    write(ROOT/'tour.json',dict(matches=matches,photos=photos,trialPhoto=digest(trial),records=digest(archive)))


def archive_data():
    report = read(ROOT/'tour.json')
    archive = ROOT/'records.json.gz'
    assert digest(archive)==report['records']
    return json.loads(gzip.decompress(archive.read_bytes()))


def verify():
    report = read(ROOT/'tour.json')
    data = archive_data()
    assert report['matches']==compare_runs(data)
    assert report['photos'].keys()==photo_names(data).keys()
    for name,pair in report['photos'].items():
        for stage in BUILDS:
            assert digest(ROOT/f'{stage}-{name}')==pair[stage]
            if name.endswith('.png'):
                width = Path(name).stem.split('-')[1]
                assert pair[stage]==data[stage]['webgl-'+width]['journal']['card']['sha256']
    assert digest(ROOT/'trial-open-1-320.jpg')==report['trialPhoto']
    print('152 closed and 76 open views. 22 desktop corrections, 14 touch trial measurements, 12 photo pairs.')


def live(url,touch,folder):
    width = 320 if touch else 1120
    folder = Path(folder)
    capture(url,folder,'webgl',(width,))
    row = read(folder/f'webgl-{width}.json')
    ref = archive_data()['after'][f'webgl-{width}']
    check_journal(row,ref['closed'],'webgl')
    for key in ('frames','filters','revision','restored','returns','destination'):
        assert row[key]==ref['journal'][key],key
    return dict(width=width,input='touch' if touch else 'keyboard',revision=row['revision'],restored=True,
                browserErrors=row['errors'],poses=len(row['frames']),filters=len(row['filters']),
                downloads=row['downloads'],traveledTo=row['destination'])


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('capture','seal','verify'))
    parser.add_argument('--url')
    parser.add_argument('--folder',type=Path)
    args = parser.parse_args()
    if args.action=='capture':
        if not args.url or not args.folder:
            parser.error('Supply --url and --folder ending in before or after')
        from pinroll_jar import proof
        wide.record(args.url,args.folder)
        wide.record(args.url,args.folder/'canvas',brief=True,software=True)
        proof(args.url,args.folder)
        for backend in ENGINES:
            folder = args.folder if backend=='webgl' else args.folder/'canvas'
            capture(args.url,folder,backend)
            if args.folder.name=='after':
                trial = args.folder.parent/'trial'
                capture(args.url,trial if backend=='webgl' else trial/'canvas',backend,(320,),True)
    else:
        if args.action=='seal':
            if not args.folder:
                parser.error('Supply --folder containing before, after and trial')
            seal(args.folder)
        verify()
