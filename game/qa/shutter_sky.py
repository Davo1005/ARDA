"""Separate skyline loading from the seven variable first colour captures."""
from argparse import ArgumentParser
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/shutter/checks'


def measure(url):
    from shutter_checks import view, sync_playwright, CAMERAS, WORLD
    stations=json.loads((ROOT/'regression.json').read_bytes())['stations']
    cases={name:row for name,row in stations.items()if isinstance(row,dict) and 'pose' in row and row['initial']}
    with sync_playwright()as pw,pw.chromium.launch(channel='chrome',args=['--mute-audio'])as browser:
        page=browser.new_page()
        held=[]
        page.route('**/skyline.webp*',lambda route:held.append(route))
        page.goto(url.rstrip('/')+'/health')
        page.evaluate(view.OPEN)
        page.evaluate("async()=>{window.cornerEye=(await import('/movement-stance.js')).eyeHeight}")
        page.evaluate(CAMERAS,WORLD)
        assert len(held)==1 and page.evaluate('!view.skyline')
        def capture():
            frames={}
            for key,item in cases.items():
                zoom=item['zoom']
                page.evaluate('z=>{view.exploreMagnified=z===2; view.depot.stillReady=false; view.depot.lastView=null;view.movement.reset()}',zoom)
                page.evaluate(view.DEPTH.replace('337.5,',f'{337.5*zoom},'),item['pose'])
                frames[key]=page.evaluate(view.RAW,item['pose'])['frames']
            return frames
        fallback=capture()
        held.pop().continue_()
        page.wait_for_function('!!view.skyline')
        ready=capture()
        assert ready==capture()
        print('repeated',list(ready))
    result={}
    for key,row in cases.items():
        states={}
        for mode in ('WebGL','Canvas'):
            final=row[mode]['hashes'][2:]
            assert ready[key][mode]==final,(key,mode)
            states[mode]=[]
            for first,a,b in zip(row['initial']['after'][mode],fallback[key][mode],final,strict=True):
                states[mode].append('same' if first==a==b else 'skyline' if first==b else 'fallback' if first==a else 'other')
        result[key]=dict(states=states,held=fallback[key],ready=ready[key])
        print(key,states)
    return result


def verify():
    stations=json.loads((ROOT/'regression.json').read_bytes())['stations']
    report=json.loads((ROOT/'sky.json').read_bytes())
    assert len(report)==7
    for key,item in report.items():
        for mode in ('WebGL','Canvas'):
            assert item['ready'][mode]==stations[key][mode]['hashes'][2:]
            first=stations[key]['initial']['after'][mode]
            for x,y,z,state in zip(first,item['held'][mode],item['ready'][mode],item['states'][mode],strict=True):
                assert state==('same' if x==y==z else 'skyline' if x==z else 'fallback' if x==y else 'other')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--url')
    args=parser.parse_args()
    if not __debug__:
        parser.error('Enable assertions')
    verify()
    if args.url:
        print(json.dumps(measure(args.url),indent=2))
