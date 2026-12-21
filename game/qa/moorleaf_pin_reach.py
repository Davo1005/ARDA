"""Measure access in a clean journal at each camera scale, with no scroll helper."""
from moorleaf_pin import Journal, args_for, SECTORS, slug, write, sync_playwright, same_view


def check(browser,url,key,folder,alternate):
    t=Journal(browser,url,key,folder)
    base=slug(t.name)+('-alternate' if alternate else '-standard')
    t.tap('inspect-story')
    if alternate:
        t.tap('inspect-magnify')
    screen=t.sample('story')
    place=screen['clue'].split(' · ')[0]
    card=t.save(base+'.png',place)
    result=t.show_card(place)
    assert result['scroll']==[0,0]
    recent=result['recent']
    if recent['hit']:
        t.export(card,'#journal-postcard-open',xy=recent['xy'])
    returned=t.probe()
    if returned['pin']['hit'] and returned['pin']['edge']>=-.5:
        pinned=t.pin(returned)
        assert pinned['initial']['scroll']==pinned['ready']['scroll']==[0,0]
        t.export(card)
        t.remove()
    else:
        pinned=None
    t.tap('journal-toggle')
    same_view(screen,t.sample('restored'))
    data=dict(t.finish(),initial=result,returned=returned,pinned=pinned)
    write(folder/(base+'.json'),data)
    print(base,screen['pose']['zoom'],recent['hit'],result['pin']['hit'],bool(pinned),flush=True)


if __name__=='__main__':
    args=args_for(__doc__)
    folder=args.folder/args.side/'reach'
    folder.mkdir(exist_ok=True,parents=True)
    with sync_playwright() as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        for key in args.sectors or ['harbor',*(k for k in SECTORS if k!='harbor')]:
            for alternate in (False,True):
                suffix='-alternate' if alternate else '-standard'
                if args.resume and (folder/(slug(SECTORS[key]['name'])+suffix+'.json')).exists():
                    continue
                check(browser,args.url,key,folder,alternate)
