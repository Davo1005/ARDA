"""Unroll the crew's three windbreaks onto a printable sheet at a common scale."""
from pathlib import Path
import json
import xml.etree.ElementTree as xml

ROOT = Path(__file__).resolve().parents[1] / 'verification/arda-worlds/tideguard'


def export(root=ROOT):
    game = json.loads((root / 'views/panels.json').read_bytes())['quay-tide-guards']
    sheet = xml.Element('svg', xmlns="http://www.w3.org/2000/svg", viewBox="0 0 1320 574",
                        width="264mm", height="114.8mm", role="img")
    xml.SubElement(sheet,'title').text = 'Spindle Quay · Նավամատույցի ու շուկայի վահանակները'
    xml.SubElement(sheet,'rect',width="1320",height="574",fill="#f7f4e9")
    # Select a single exterior side per run. Remove only the incline of
    # the board, preserving each local print, including its actual width.
    for i, plane in enumerate((-20.24, -17.76, -7.86)):
        quay = i != 2
        outer = 1 if i == 0 else -1
        board = xml.SubElement(sheet,'g',id=('beacon','towers','sails')[i])
        faces=[]
        for face in game['faces']:
            points = [game['vertices'][k] for k in face['indices']]
            normal = [(plane-(x if quay else z))*outer for x,y,z in points]
            if min(normal)<.0589 or max(normal)>.06001:
                continue
            pixels=[]
            for x,y,z in points:
                u = z+24 if quay else -14.2-x
                v = y-(u*.16+.72 if quay else u/3+.74)
                px = 60+200*u if quay else 500+200*u
                py = (154+158*i if quay else 510)-200*v
                pixels.append(f'{px:.2f},{py:.2f}')
            faces.append((min(normal),' '.join(pixels),game['palette'][face['material']]))
        assert len(faces)==(51,55,17)[i],len(faces)
        for _, pts, colour in sorted(faces,key=lambda row:row[0]):
            xml.SubElement(board,'polygon',points=pts,fill=colour)
    for x, text in [(60,'ARDA  /  SPINDLE QUAY'),(1048,'TIDEGUARD     01 – 03')]:
        xml.SubElement(sheet,'text',x=str(x),y='545',fill='#0c293c',style='font:700 16px sans-serif;letter-spacing:2px').text=text
    xml.indent(sheet)
    content = xml.tostring(sheet, encoding="unicode")+"\n"
    (root/'Spindle-Quay.svg').write_bytes(content.encode())
    # The offline page cannot fetch sibling files from an opaque origin.
    data = json.dumps(content, ensure_ascii=False)
    link = f'const printFile=new Blob([{data}],{{type:"image/svg+xml"}});\n'
    link += 'document.querySelector("a.print[download]").href=URL.createObjectURL(printFile);\n'
    (root/'print.js').write_bytes(link.encode())


if __name__=='__main__':
    export()
