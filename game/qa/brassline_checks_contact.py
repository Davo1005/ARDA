"""Measure any changed static mask rows on the paired published renderers."""
from pathlib import Path
from sys import argv
from claywing_checks_contact import collect, compare, sync_playwright, load, write


def run(root,old,new):
    captures=[]
    for side in ['before','after']:
        a,b=(load(root/f'{side}-{suffix}.json') for suffix in ('local','platform'))
        assert a['revision']==b['revision']
        a['results'].update(b['results'])
        captures.append(a)
    a,b=captures
    assert a['results'].keys()==b['results'].keys()
    keys=[k for k,v in a['results'].items() if v!=b['results'][k]]
    changes={}
    if keys:
        with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
            changes=compare(collect(browser,old,a,keys),collect(browser,new,b,keys))
    write(root/'contact-rows.json',changes)
    print('Changed actor samples',len(changes),'in',len(keys),'poses')


if __name__=='__main__':
    run(Path(argv[1]),argv[2],argv[3])
