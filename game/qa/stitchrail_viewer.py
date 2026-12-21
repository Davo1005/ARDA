"""Check the new comparison using the same layout and interaction tests as Boundleaf."""
from pathlib import Path

import airwave_viewer as viewer

viewer.ROOT=Path(__file__).resolve().parents[1]/'verification/arda-worlds/stitchrail'
viewer.FILES=('../quilltip/quilltip.css','index.html','stitchrail.css','stitchrail.js','samples.js')
# 12 positions x 16 settings and 32 story frames
viewer.CHECK=viewer.CHECK.replace('comparisons===192&&pics.size===384','comparisons===224&&pics.size===448')

if __name__=='__main__':
    viewer.verify()
