"""Check the new comparison using the same layout and interaction tests as Crestmail."""
from pathlib import Path

import airwave_viewer as viewer

viewer.ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/cobaltshift'
viewer.FILES=('../quilltip/quilltip.css','index.html','cobaltshift.css','cobaltshift.js','samples.js')
# 12 positions x 16 settings and 30 story frames
viewer.CHECK=viewer.CHECK.replace('comparisons===192&&pics.size===384','comparisons===222&&pics.size===444')

viewer.CHECK=viewer.CHECK.replace("mode+'-'+place.value+'.jpg'","place.value+'-'+mode.split('-')[1]+'.jpg'")

if __name__=='__main__':
    viewer.verify()
