"""Repeat the Brinefold actor masks with a shorter C5/A2 gallery for Wellmark.

Supply BEFORE_URL AFTER_URL BEFORE_PUBLICATION AFTER_PUBLICATION LEDGERS OUTPUT.
LEDGERS is ParallaxArrivals' sealed directory after --world salt for both editions.
"""
from dataclasses import replace

from brinefold_visibility import BRINEFOLD
from wildleaf_visibility import main


def reopening(label):
    return (label["assignment"] == "c5-a2-ba" and label["site"] in ("aim", "parked")
            and label["tick"] in (268, 314))


if __name__ == "__main__":
    main(replace(BRINEFOLD, release="Wellmark", take_photo=reopening), __doc__)
