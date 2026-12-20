"""Probe C1's two native opening pairs and the occupied A2 interception."""
from pathlib import Path
from sys import argv
from playwright.sync_api import sync_playwright

from goldleaf_views import GLAZE, kiln_corner
from lampline_check import OPEN, SAMPLE, load, make_cases, native, probe_path, read_query, write
from moonwake_regression import digest


def capture(url, root, release, stage, inputs, control_only=False):
    if not control_only:
        native(release, root, stage, GLAZE)
    equip = load(root/(stage+'-equipment.json'))
    contact = load(inputs/(stage+'-glaze-contact.json'))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        page = browser.new_page(viewport={'width':640,'height':360})
        page.goto(url.rstrip('/')+'/health')
        revision = page.evaluate(OPEN.replace('gyumri',GLAZE.world))
        assert revision==equip['revision']==contact['mapRevision']
        page.evaluate(probe_path().read_text('utf-8-sig'),dict(width=640,height=360,smooth=False))
        page.evaluate("src=>{window.readBody=(0,eval)(src)}", SAMPLE)
        queries, labels, _ = make_cases(page,contact,equip,GLAZE)
        corner = kiln_corner(page, GLAZE, queries, None)
        write(root/(stage+'-corner.json'), dict(revision=revision,**corner))
        if control_only:
            return
        selected = {}
        for key,q in queries.items():
            label = labels[key]
            if label['site'] in ('race','occupied','recipient-control','stance-control'):
                use = 28 <= label['tick'] <= 41
            else:
                use = True
            if use:
                selected[key] = q
        batches = {}
        for key,q in selected.items():
            batches.setdefault(digest(q),[]).append(key)
        sets = list(batches.values())
        print(stage, len(selected), 'controls', len(sets), 'distinct draws',flush=True)
        measured = {}
        for i in range(0,len(sets),20):
            block = sets[i:i+20]
            rows = read_query(page,[selected[group[0]] for group in block])
            for group,row in zip(block,rows,strict=True):
                for key in group:
                    measured[key] = row
        assert selected.keys() == measured.keys()
        write(root/(stage+'-kiln.json'),dict(revision=revision,poses=digest(selected),
              masks=measured,labels={k:labels[k] for k in measured}))


if __name__=='__main__':
    source, output, publication, phase, native_dir = argv[1:6]
    capture(source,Path(output),Path(publication),phase,Path(native_dir),argv[6:]==['--only-corner'])
