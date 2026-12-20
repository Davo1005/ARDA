"""Print the three market panels from the vertices delivered to the player."""
import argparse
import hashlib
import json
from pathlib import Path
from xml.etree.ElementTree import fromstring

ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/sailcloth'


def render(root):
    record=json.loads((root/'views/comparison.json').read_bytes())
    raw=(root/'views/print.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==record['drawing']
    scene=json.loads(raw)
    groups=scene['groups']
    faces=scene['faces'][groups['bench']:groups['market']]
    centres=(-15.59,-16.825,-18.06)
    symbols=[[] for _ in centres]
    links=[]
    for f in faces:
        vertices=[scene['vertices'][i] for i in f['indices']]
        ends=[i for i,x in enumerate(centres) if all(abs(x-v[0])<.531 for v in vertices)]
        if not ends:
            links.append(f)
            continue
        index,=ends
        cx=centres[index]
        cy=1.405+(-14.2-cx)/3
        points=' '.join(f'{(cx-x)*500+275:.2f},{225-(y-cy)*500:.2f}' for x,y,_ in vertices)
        colour=scene['palette'][f['material']]
        symbols[index].append(f'<polygon points="{points}" fill="{colour}"/>')
    assert len(links)==10 and sum(map(len,symbols))==97
    def svg(title,w,h,body):
        text=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><title>{title}</title>\n'
        text+='\n'.join(body)+'\n</svg>\n'
        fromstring(text)
        return text
    sheet=[]
    for i,(name,caption) in enumerate([('eye','Զննիչ'),('boat','Երկու առագաստ'),('drop','Խմելու ջուր')]):
        (root/f'{name}.svg').write_bytes(svg(caption,550,450,symbols[i]).encode())
        sheet.append(f'<g transform="translate({i*570} 0)">')
        sheet.extend(symbols[i])
        sheet.append('</g>')
    content=svg('Spindle Quay · ARDA',1690,450,sheet)
    (root/'Spindle-Quay.svg').write_bytes(content.encode())
    # Local HTML cannot fetch a sibling SVG in browsers with opaque file origins.
    # Create an identical UTF-8 download from the same geometry with a blob URL.
    raw=json.dumps(content,ensure_ascii=False)
    link='const sheetFile=new Blob(['+raw+'],{type:"image/svg+xml"});\n'
    link+='document.querySelector("a.print").href=URL.createObjectURL(sheetFile);\n'
    (root/'print.js').write_bytes(link.encode())


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',nargs='?',type=Path,default=ROOT)
    render(parser.parse_args().folder)
