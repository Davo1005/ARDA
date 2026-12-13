"""Original periodic rush mat and indigo fabric for the Tokyo printmaker's house."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def paint(directory):
    size = 512
    y, x = np.mgrid[:size, :size] / size
    tau = 2 * np.pi
    rng = np.random.default_rng(45356)
    row = (y * 56).astype(int)
    strand = 56*y + .11*np.sin(tau*(3*x + .12*np.cos(tau*y))) + .04*np.cos(tau*(11*x + y))
    reed = np.sin(tau*strand)
    cord = np.exp(-36 * np.sin(tau*(5*x + .013*np.sin(tau*strand)))**2)
    dye = rng.uniform(-9,9,56)[row] + 3*np.sin(tau*(x*3+y*2))
    light = 14*reed + dye - 16*cord + 8*cord*np.cos(tau*strand/2) + rng.normal(0,2,x.shape)
    pixels = np.clip(np.array([178,167,118]) + light[:,:,None]*[1,.91,.67], 0, 255).astype(np.uint8)
    rush = Image.fromarray(pixels)
    rush.save(directory/"house-rush.webp", "WEBP", lossless=True, method=6)
    rush.transpose(Image.Transpose.ROTATE_90).save(directory/"house-rush-cross.webp", "WEBP", lossless=True, method=6)
    warp, weft = np.sin(tau*(64*x+.04*np.sin(tau*y*12))), np.sin(tau*(64*y+.04*np.sin(tau*x*12)))
    light = 6*warp + 5*weft + 4*warp*weft + 4*np.sin(tau*(3*x+2*y))
    stitch = (np.abs(np.sin(tau*4*(x+y)))<.075) & (np.cos(tau*32*(x-y))>-.14)
    light += np.where(stitch, 38, 0)
    pixels = np.clip(np.array([90,109,122])+light[:,:,None]*[.86,.92,1],0,255).astype(np.uint8)
    Image.fromarray(pixels).save(directory/"house-stitched-indigo.webp", "WEBP", quality=95,method=6)


if __name__ == "__main__":
    paint(Path(sys.argv[1]))
