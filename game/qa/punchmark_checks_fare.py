"""Two opposing lines past each fare plate plus controlled blocked and passing views."""
from pathlib import Path
from sys import argv
from quillbend_checks_masks import GROUPS, OPEN, collect, sync_playwright, write


def run(url, root, stage):
    probes=[]
    for sign in (-1,1):
        def x(offset):
            return -19.5 + sign*offset
        for shift in (-.80,-.37,0,.37,.8):
            probes.append(((x(3.36),-18.5),(x(1.85),-18.5+shift)))
            probes.append(((x(3.36),-18.5+shift),(x(-1.87),-18.5)))
        for offset in (1.76,1.84,2.05,2.32):
            probes.append(((x(offset),-20.64),(x(offset),-17.57)))
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as chrome:
        page=chrome.new_page()
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(OPEN)
        saved=GROUPS.copy()
        try:
            GROUPS.clear()
            GROUPS['fare']=probes
            result=collect(page,dict(assignments=[],mapRevision=page.evaluate(
                "fetch('/api/arena?world=melbourne').then(r=>r.json()).then(m=>m.mapRevision)")))
            result['tram']=page.evaluate("view.scene.meshes.find(m=>m.id==='melbourne-fern-and-cream-tram').faces.length")
        finally:
            GROUPS.clear()
            GROUPS.update(saved)
        write(root/(stage+'-fare.json'),result)
        print(stage,len(result['results'])*6,'fare samples',result['tram'],'faces')

if __name__=='__main__':run(argv[1],Path(argv[2]),argv[3])
