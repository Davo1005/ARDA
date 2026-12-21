"""Check the new comparison using the same layout and interaction tests as Crestmail."""
from pathlib import Path

import airwave_viewer as viewer

viewer.ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/quillmark'
viewer.FILES=('../quilltip/quilltip.css','index.html','quillmark.css','quillmark.js','samples.js')
# 14 positions x 16 settings and 40 story and 12 screen frames
viewer.CHECK=viewer.CHECK.replace('comparisons===192&&pics.size===384','comparisons===276&&pics.size===552')

viewer.CHECK=viewer.CHECK.replace("mode+'-'+place.value+'.jpg'","place.value+'-'+mode.split('-')[1]+'.jpg'")

viewer.CHECK=viewer.CHECK.replace("const mail=tabName==='mail'", "const mail=tabName!=='signal'")
viewer.CHECK=viewer.CHECK.replace("const expected=mail?", '''
            const entry=tabName==='play'?tests[mode][Number(place.value)]:null;
            const expected=entry?entry[0]+'/'+side+'-'+entry[1]+'.jpg':mail?''')


if __name__=='__main__':
    viewer.verify()
