"""Check the new comparison using the same layout and interaction tests as Crestmail."""
from pathlib import Path

import airwave_viewer as viewer

viewer.ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/brineglass'
viewer.FILES=('../quilltip/quilltip.css','index.html','brineglass.css','brineglass.js','samples.js')
# 12 positions x 16 settings and 28 story frames
viewer.CHECK=viewer.CHECK.replace('comparisons===192&&pics.size===384','comparisons===220&&pics.size===440')

viewer.CHECK=viewer.CHECK.replace("mode+'-'+place.value+'.jpg'","place.value.split('-')[0]+'-'+mode.split('-')[1]+'-'+place.value.split('-')[1]+'.jpg'")

if __name__=='__main__':
    viewer.verify()
