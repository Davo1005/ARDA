"""Compare the sluice camera's occupied and empty full-colour renders on each backend."""
from base64 import b64decode
from pathlib import Path
from sys import argv

from playwright.sync_api import sync_playwright
from detent_checks import COLOR, DEPTH, OPEN, SWEEP
from frontline_render_check import write
from lampline_check import load
from moonwake_regression import fields

RAW=COLOR.replace("const frames={};","const frames={},samples={};").replace(
    "const hashes=[];", "const hashes=[],pair=samples[mode]=[];").replace(
    "const hash=await", """let raw='';
    for(let i=0;i<bytes.length;i+=4096)raw+=String.fromCharCode(...bytes.slice(i,i+4096));
    pair.push(btoa(raw));
    const hash=await""").replace("crouching,frames};","crouching,frames,samples};")


def render(browser,url,receipt):
    page=browser.new_page()
    page.goto(url.rstrip('/')+'/health')
    page.evaluate(OPEN)
    page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
    ref=load(receipt)['stockholm']
    row=page.evaluate(SWEEP,'stockholm')
    assert row['revision']==ref['revision']
    for rig in ref['rigs']:
        cfg=dict(camera=dict(id='observer',y=0,**fields(row['machine'],'x','z','yaw')),
            targets=[dict(**row['actor'],crouching=c) for c in (False,True)],
            targetTeam=rig['team'],model=rig['model'],slot=rig['slot'],low=False)
        page.evaluate(DEPTH,cfg)
        if cfg['targetTeam']=='cyan' and cfg['slot']==18:
            data=page.evaluate(RAW,cfg)
            assert row['actor']==ref['actor'] and fields(row['machine'],'x','z','yaw')==fields(ref['machine'],'x','z','yaw')
            assert fields(data,'model','slot','targetTeam','crouching')==fields(ref['color'],'model','slot','targetTeam','crouching')
            page.close()
            return data
    raise ValueError('missing machine model')


def changed(a,b):
    return {i for i in range(480*270) if a[i*4:i*4+4]!=b[i*4:i*4+4]}


def compare(old,new,root):
    with sync_playwright() as pw, pw.chromium.launch(channel='chrome',args=['--mute-audio']) as browser:
        a,b=[render(browser,url,root/(side+'-views.json')) for side,url in [('before',old),('after',new)]]
    report={}
    for mode in ('WebGL','Canvas'):
        x,y,u,v=map(b64decode,a['samples'][mode]+b['samples'][mode])
        assert len(x)==len(y)==len(u)==len(v)==4*480*270
        old_rival,new_rival=changed(x,y),changed(u,v)
        edits=changed(x,u)
        report[mode]=dict(hashes=[a['frames'][mode],b['frames'][mode]], before=len(old_rival),after=len(new_rival),emptyEdits=len(edits),
                           occupiedEdits=len(changed(y,v)),overlap=len(edits & (old_rival|new_rival)),
                           lost=len(old_rival-new_rival),gained=len(new_rival-old_rival))
    write(root/'sluice.json',report)
    print(report)


if __name__=='__main__':
    compare(argv[1],argv[2],Path(argv[3]))
