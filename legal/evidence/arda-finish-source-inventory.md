# ARDA · Finish source inventory

Reconstructed on 21 December 2026 for the private build `ec8e059ea8d01cf5046cc7fa6f1d727abb5cfa12`. The [historical review](../../tasks/company/GAME-LEGAL-03.md#arda-ten-worlds) describes an earlier inventory. Its original file, source ledgers and preview hashes remain unverified. This reconstruction records the modules present in Git and the two local packages. Public distribution approval remains open.

The [loadout board](../../tasks/engineering/loadout.md#arda-base-models) lists the responsible UX/UI group in the last column. The common ux06 folder in the legacy links is a storage location. The [server list](../../game/work/full-game/PrismYard.Server/Economy/AuthoredFinishes.cs) provides the slot, ID and title. The [current digests](../../game/verification/arda-worlds/anchor/inventory.json) cover editable sources, base meshes, helpers and portraits. The [render checks](../../game/verification/arda-worlds/anchor/skins.json) cover both teams and two sizes.

| Slot | Family | Board assignment | Ledger in Git | Current drawings |
| --- | --- | --- | --- | --- |
| 18 | [five-seven](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/five-seven.js) | UX/UI 06 | Missing | [10](#slot-18) |
| 19 | [m4a4](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/m4a4.js) | UX/UI 06 | Missing | [10](#slot-19) |
| 20 | [r8-revolver](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/r8-revolver.js) | UX/UI 06 | Missing | [10](#slot-20) |
| 21 | [xm1014](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/xm1014.js) | UX/UI 06 | Missing | [10](#slot-21) |
| 22 | [aug](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/aug.js) | UX/UI 06 | Missing | [10](#slot-22) |
| 23 | [desert-eagle](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/desert-eagle.js) | UX/UI 01 | Missing | [10](#slot-23) |
| 24 | [mp5-sd](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/mp5-sd.js) | UX/UI 01 | Missing | [10](#slot-24) |
| 25 | [tec-9](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/tec-9.js) | UX/UI 01 | Missing | [10](#slot-25) |
| 26 | [ump-45](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/ump-45.js) | UX/UI 02 | Missing | [10](#slot-26) |
| 27 | [awp](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/awp.js) | UX/UI 02 | Missing | [10](#slot-27) |
| 28 | [mp7](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/mp7.js) | UX/UI 03 | Missing | [10](#slot-28) |
| 29 | [famas](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/famas.js) | UX/UI 03 | Missing | [10](#slot-29) |
| 30 | [galil-ar](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/galil-ar.js) | UX/UI 03 | Missing | [10](#slot-30) |
| 31 | [p250](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/p250.js) | UX/UI 04 | Missing | [10](#slot-31) |
| 32 | [p90](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/p90.js) | UX/UI 04 | Missing | [10](#slot-32) |
| 33 | [ak-47](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/ak-47.js) | UX/UI 04 | Missing | [10](#slot-33) |
| 34 | [mac-10](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/mac-10.js) | UX/UI 05 | Missing | [10](#slot-34) |
| 35 | [chroma-crescent](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/chroma-crescent.js) | UX/UI 05 | Missing | [10](#slot-35) |
| 36 | [chroma-sail](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/chroma-sail.js) | UX/UI 07 | Missing | [10](#slot-36) |
| 37 | [chroma-spire](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/chroma-spire.js) | UX/UI 07 | Missing | [10](#slot-37) |
| 38 | [chroma-fold](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/bases/chroma-fold.js) | UX/UI 07 | Missing | [10](#slot-38) |

For each family, recover the original ledger and individual previews. Compare their hashes to the historical review and obtain the missing grant records before public delivery. Keep the current module digests separate from historical evidence.

## Slot 18

Board reference from line 38 · `game/verification/arda-art/ux06/base-models/five-seven/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Pomegranate Cut](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/five-seven/pomegranate.js) | `five-seven-pomegranate` | `4778a9e7f3bd4d098fea28ed78416367595642ce88106df5cc0b48d94c5de4a6` |
| [Night Heron](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/five-seven/night-heron.js) | `five-seven-night-heron` | `614afa2ee666afbc16ae0e6a88b39921322aa48486cb21665e0b3f1a6dfd03ae` |
| [Switchback](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/five-seven/switchback.js) | `five-seven-switchback` | `036ddad6086f0e3fc35491b17c9a1538d6324204050ddb84ecede9913b683c45` |
| [Koi Current](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/five-seven/koi.js) | `five-seven-koi` | `6c024aeec94a430a947d920ccba23729f021f33fd6e97fab7ababb210bb5167c` |
| [Sunroom](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/five-seven/sunroom.js) | `five-seven-sunroom` | `89332fbb3851ae4ccd5aeaedf815d862db7c5b7fca2e38e8a3501f25cc557bd8` |
| [Cobalt Weave](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/five-seven/cobalt-weave.js) | `five-seven-cobalt-weave` | `f0a97e043b26ef223dc3d4d2ca973d2be6b328191b925d7c65d214b6aad80fc5` |
| [Paper Kite](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/five-seven/paper-kite.js) | `five-seven-paper-kite` | `131a88984b665f62d8aa22622068424ce2e810a927a0b4f9e5193d9f61bd17a9` |
| [Moon Passage](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/five-seven/moon-passage.js) | `five-seven-moon-passage` | `f8bd2942ea03d20b7c2cbbe69d5c14c6fb3ddefed1b4d1106a52867c28a9a8f6` |
| [Terrace Steps](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/five-seven/terrace-steps.js) | `five-seven-terrace-steps` | `ebeb7dc603fba91585de4193b4c9cceaf8b6a0c72346c795e24c395670381d55` |
| [Shell Fan](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/five-seven/shell-fan.js) | `five-seven-shell-fan` | `482e14fd77ac509f7e6260a5961df6776a9ded4f99d475be407128d439ae3b0c` |

## Slot 19

Board reference from line 39 · `game/verification/arda-art/ux06/base-models/m4a4/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Cable Crossing](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/m4a4/cable-crossing.js) | `m4a4-cable-crossing` | `63c4737e50cac7f317eddfc3b7472b4bdce91304e794a0eb9383e6b3f227a1b5` |
| [Atlas Moth](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/m4a4/atlas-moth.js) | `m4a4-atlas-moth` | `263c4222e1a297146025742342a902409b6ab51bf620f83ebb8e87982d515fe9` |
| [Cobalt Iris](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/m4a4/cobalt-iris.js) | `m4a4-cobalt-iris` | `ed058946708246b349b4ddff1956e5673d6ddb7dca122e2ea3fb65b3a639efae` |
| [Honey Run](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/m4a4/honey-run.js) | `m4a4-honey-run` | `a8b62a07b9fee1d00162ac0ada2e14ea56aee729e15a93d166266ed8171acd46` |
| [Breakwater](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/m4a4/breakwater.js) | `m4a4-breakwater` | `5fd590fd4c61794ac8375a3f446dbc15cf969bef30f64436b4f1c1639fa20551` |
| [Wax Groove](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/m4a4/wax-groove.js) | `m4a4-wax-groove` | `8a63ce815bef17a6b093e1786dd6d7ba16d4634e0000a179ef04f7efe3cc5fd6` |
| [Citrus Peel](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/m4a4/citrus-peel.js) | `m4a4-citrus-peel` | `40975996aa7dada6bcfacd15d62a3b5355cc2af26b4c9108cc17b9d138f863a2` |
| [Glass Comet](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/m4a4/glass-comet.js) | `m4a4-glass-comet` | `9dc406e4c87f5c1f4c825006048125acb1f4d97bb2d8a2cc78ce77e4d681e6cb` |
| [Air Letter](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/m4a4/air-letter.js) | `m4a4-air-letter` | `bbfb074bcdb1e46dcd507d26e238e80582fa8a0519769b33684ab60bcfbd35d1` |
| [Rusttail](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/m4a4/rusttail.js) | `m4a4-rusttail` | `80a68df4eeddfbca335a02dfc9150ebd97abbe96a6c79c5e82a7aae801c0b746` |

## Slot 20

Board reference from line 40 · `game/verification/arda-art/ux06/base-models/r8-revolver/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Orrery Dial](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/r8-revolver/orrery-dial.js) | `r8-revolver-orrery-dial` | `2cb3467a45f0ec20e00f2242a3ef13b97bcd3347391a87ad15a27faabc509ccf` |
| [Nautilus Log](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/r8-revolver/nautilus-log.js) | `r8-revolver-nautilus-log` | `80adecdb9a9f0c956e0cc68c7971c9a2a2ca50851723ec04955d51b7fcc50019` |
| [Ferris Lights](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/r8-revolver/ferris-lights.js) | `r8-revolver-ferris-lights` | `a0d0c2f22f7a1d7261fa2623bbc1e40ba3c63a243f1e24594773d1f297da4e0f` |
| [Cameo Hare](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/r8-revolver/cameo-hare.js) | `r8-revolver-cameo-hare` | `ebf7f12249516f5035857e909ccf58938c685f2d7957c45d6ab048e13c87d1c4` |
| [Tide Clock](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/r8-revolver/tide-clock.js) | `r8-revolver-tide-clock` | `4610f92549026cdc3b32aeacbc94a4e29fce750a477b320fefa02343d73bd409` |
| [Midnight Ferry](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/r8-revolver/midnight-ferry.js) | `r8-revolver-midnight-ferry` | `7c497ce1dc12c72e138384a95a89bbddad8d90e6880b454372ab014be6e466d9` |
| [Kingfisher Cameo](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/r8-revolver/kingfisher-cameo.js) | `r8-revolver-kingfisher-cameo` | `cba0720c98310d8b7fe640afa5db1dce67ba13ac34576ef82241fcea38b74fc9` |
| [Koi Current](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/r8-revolver/koi-current.js) | `r8-revolver-koi-current` | `bca7de1f91fbbf10dd899bd2868895d3c440f6bee3592ce91a0071b5cb296cce` |
| [Polder Windmill](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/r8-revolver/polder-windmill.js) | `r8-revolver-polder-windmill` | `b0357e450508fdaa5c23b753978cc294274645bef79cf2415917cb343a3b825c` |
| [North by Amber](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/r8-revolver/north-by-amber.js) | `r8-revolver-north-by-amber` | `92d63f58f8c6b44d07ac18f38dcbcb58e35dab4309ba339117f1e3af15515bd9` |

## Slot 21

Board reference from line 41 · `game/verification/arda-art/ux06/base-models/xm1014/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Dawn Viaduct](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/xm1014/dawn-viaduct.js) | `xm1014-dawn-viaduct` | `874537fcf8e356a1db597b839a263d2dabba210825df7f2083dfe6bbc8464ff7` |
| [River Otter](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/xm1014/river-otter.js) | `xm1014-river-otter` | `055321cceae2a6401f084ee5b43a5676810cab0ee40eba761f5196b526bf3d2e` |
| [Willow Basket](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/xm1014/willow-basket.js) | `xm1014-willow-basket` | `6b5b2203a675fc761ea7423c7cf84b1b000249972a2cb47212e049fdaa396f1c` |
| [Reed Heron](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/xm1014/reed-heron.js) | `xm1014-reed-heron` | `df889818f24378089e200022b3fd06e47f370b68a3266fb0f33865e83b59e039` |
| [Fog Bell](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/xm1014/fog-bell.js) | `xm1014-fog-bell` | `6f90eb7b4eb9292c3e608506c484677c51badc68f6dfe6017b789c97a41114b2` |
| [Canoe Portage](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/xm1014/canoe-portage.js) | `xm1014-canoe-portage` | `e3bd6b734514363f4ece8d10955b87ebf3c4c1bfedbc7b40c4e161844235526e` |
| [Waterwheel Mill](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/xm1014/waterwheel-mill.js) | `xm1014-waterwheel-mill` | `4df5c425b085e40ff7d45b59d339aac979233a9bf18de3759b10980a221e2e67` |
| [River Market](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/xm1014/river-market.js) | `xm1014-river-market` | `944c377110b6139837c66b89190627f6347150e8908e51c29517d8a4819dc811` |
| [Trout Ladder](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/xm1014/trout-ladder.js) | `xm1014-trout-ladder` | `52a0fab78c9c4e80f90e855a46c59c252749bbe850effa51f2dbe81bcfe112b4` |
| [Lantern Regatta](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/xm1014/lantern-regatta.js) | `xm1014-lantern-regatta` | `b191b56a467fd1b35c82e8df3953eaed06dc77df0a4e8cacb513b304bbbde6be` |

## Slot 22

Board reference from line 42 · `game/verification/arda-art/ux06/base-models/aug/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Palm House](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/aug/palm-house.js) | `aug-palm-house` | `bd39f09e576792e920346088fd4f8736380c055f26ebf696f2796dea171da7f4` |
| [Copper Watering Can](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/aug/copper-watering-can.js) | `aug-copper-watering-can` | `90d20fb6e0f79a9e1104a36a2e04235e10cd43afe2a2659665257f0574409ef1` |
| [Stag Fern](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/aug/stag-fern.js) | `aug-stag-fern` | `140bac36613589391a1b698df230d2a78279d6f71312eda97c5a796372300b7d` |
| [Glasswing Visitor](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/aug/glasswing-visitor.js) | `aug-glasswing-visitor` | `48dcbc6719fa478ebf3a29561e16a008e3eb0c405aa31e5bb10a38766cbe7928` |
| [Ladybird Ledger](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/aug/ladybird-ledger.js) | `aug-ladybird-ledger` | `1d1fd835ecfbc7dde0236e7d4863896a78c17657c7225e3f9befb3b2a88ccace` |
| [Orchid Ladder](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/aug/orchid-ladder.js) | `aug-orchid-ladder` | `74e19d848ce28e0b9d77c781a66b711296e56b1d2797fbcd5206be52c79b22e9` |
| [Seed Drawer](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/aug/seed-drawer.js) | `aug-seed-drawer` | `fc4ce66fe86afe24b10bc2f1de9bd0547015994da82bbd7859086296a6980822` |
| [Pitcher Garden](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/aug/pitcher-garden.js) | `aug-pitcher-garden` | `50f7ded5aeda5f3ecdc158b91ae7153850679e52b5b68d94840e6d3da06c747e` |
| [Fig Lantern](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/aug/fig-lantern.js) | `aug-fig-lantern` | `a18a0002b30975576955d8fbdc91213f9d73d0929698af9709abb46dcf76eaf3` |
| [Snail Trail](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/aug/snail-trail.js) | `aug-snail-trail` | `c1ca9fe07df344f7f3573023044944346c6ddee152df55100a5966a2af21a757` |

## Slot 23

Board reference from line 43 · `game/verification/arda-art/ux06/base-models/desert-eagle/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Ginkgo Press](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/desert-eagle/ginkgo-press.js) | `desert-eagle-ginkgo-press` | `a507b76f7e15cd7a7618a5ec7da0a3cf71e6baaa67691a470fb42e2f3ddbe8ce` |
| [Porcelain Swell](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/desert-eagle/porcelain-swell.js) | `desert-eagle-porcelain-swell` | `e7495e18b2591441859b45ad9fb2463b66bd09b3567df9e7d5a7cab405fdfdea` |
| [Cliff Swifts](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/desert-eagle/cliff-swifts.js) | `desert-eagle-cliff-swifts` | `03432a7e3d368eb769553cd76193dcf0c35ade723fe5ed4bd9da49fc4fe5f812` |
| [Foyer Marquee](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/desert-eagle/foyer-marquee.js) | `desert-eagle-foyer-marquee` | `99856f7650389293605909006fa37aff2293c46db952a745c9962b9119e62c40` |
| [Oxbow Map](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/desert-eagle/oxbow-map.js) | `desert-eagle-oxbow-map` | `9cbc406e090841a07ff90ee83db2943842d0282c0a4e2705c07a886f66754f22` |
| [Velvet Fig](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/desert-eagle/velvet-fig.js) | `desert-eagle-velvet-fig` | `5cdad7c42f74bc5745c680ac3f77b9c90710b8588aa5f58d638fef47c610f539` |
| [Brass Orrery](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/desert-eagle/brass-orrery.js) | `desert-eagle-brass-orrery` | `f99a56fb3366364c8f82476c65dc97e57b2500fbe75b7c720ef9226e0eb517d2` |
| [Folded Crane](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/desert-eagle/folded-crane.js) | `desert-eagle-folded-crane` | `43faea871e9854f65a5cb241e490c76f594c973e4cfd98bf4fb46c25592e5954` |
| [Tessera Mask](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/desert-eagle/tessera-mask.js) | `desert-eagle-tessera-mask` | `0524903c4bc995cff5a517c421ca84109dd8b7a9adc86f8d1c86d64776396c74` |
| [Blue Note](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/desert-eagle/blue-note.js) | `desert-eagle-blue-note` | `a8133dd4188bc5a7155a89d8c4fbd055d1e7c63c1ead9a4e8964623f7f9424e5` |

## Slot 24

Board reference from line 44 · `game/verification/arda-art/ux06/base-models/mp5-sd/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Lantern Walk](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp5-sd/lantern-walk.js) | `mp5-sd-lantern-walk` | `23b863d490255555c341c316126885832c77804406aead32c92cb4bc5a005829` |
| [Blue Marlin](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp5-sd/blue-marlin.js) | `mp5-sd-blue-marlin` | `881987527d378caa3c1da03c5c263a20b1319adc665add036d6383bf55dd02d8` |
| [Salt Terraces](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp5-sd/salt-terraces.js) | `mp5-sd-salt-terraces` | `bf96ec67b736e1477abb442c3dc0ca920d393baf00697514ca3310f31ef21dd1` |
| [Cinema Spool](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp5-sd/cinema-spool.js) | `mp5-sd-cinema-spool` | `a96b2a389891aa47dc1391ae40eb6449402eeefdd2550b17673b5b47c8b647ec` |
| [Ridge Gondola](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp5-sd/ridge-gondola.js) | `mp5-sd-ridge-gondola` | `bd438f8a9a716076446e999c67aa4fec8359f39a9b12b1f96a91a60ddb84abac` |
| [Woodland Berry](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp5-sd/woodland-berry.js) | `mp5-sd-woodland-berry` | `525234b5d40e362445781e9c43b95e570d5359edbfcbd82ef3ae632c01eed31b` |
| [Umber Nautilus](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp5-sd/umber-nautilus.js) | `mp5-sd-umber-nautilus` | `f650dcf6f03c3eb371dd0bcf9ec269847f5f00e3c5f0967f699833fdc31d1efd` |
| [Reading Room](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp5-sd/reading-room.js) | `mp5-sd-reading-room` | `117053a08ea03e44fe2b1d90cfaa86a49c2d369ebcea6d371aba791c465e0cbc` |
| [Falling Pixels](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp5-sd/falling-pixels.js) | `mp5-sd-falling-pixels` | `7c2ab0def43f1c634a11eecb990d550451d116e20e1530b97beec9d6299f6c3f` |
| [Peacock Train](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp5-sd/peacock-train.js) | `mp5-sd-peacock-train` | `30c81a5f6d646706589fc1ce37d9b9816e759f1a045fa0670ba5b7006099d72b` |

## Slot 25

Board reference from line 45 · `game/verification/arda-art/ux06/base-models/tec-9/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Glass Dragonfly](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/tec-9/glass-dragonfly.js) | `tec-9-glass-dragonfly` | `a61af1475e2f9e82ee22a308015b4e0bb427ff95adc109155cc1a124ad9415f2` |
| [Amber Transit](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/tec-9/amber-transit.js) | `tec-9-amber-transit` | `17ebe5e257ec9a6609683dbc224feb560638de82c441dd784ebe2574ce95e3bb` |
| [Coral Nursery](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/tec-9/coral-nursery.js) | `tec-9-coral-nursery` | `8cdaf029f1f17e425d44ce7f86cf3545395c4087075dbb911f4f68bcd98186bd` |
| [Velodrome](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/tec-9/velodrome.js) | `tec-9-velodrome` | `96fe632424348a9befe97b8246fcf3a7786a8f5c923892ed5a6498902fdd3f74` |
| [Paper Theatre](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/tec-9/paper-theatre.js) | `tec-9-paper-theatre` | `53f21375d369ddcd3a567f4a9090afe4756e86c19d5c330344e6c35362d6556c` |
| [Chalk Whale](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/tec-9/chalk-whale.js) | `tec-9-chalk-whale` | `f960d56ad783bfbc1c54ec32ecb8ac9fd71caeba6cc752c129d8be3c53d3b04c` |
| [Prism Post](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/tec-9/prism-post.js) | `tec-9-prism-post` | `f2a660e52f59e702e0e2f94ce0af8088a5645d390570ff9d61acd58fe0799ef4` |
| [Backgammon Club](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/tec-9/backgammon-club.js) | `tec-9-backgammon-club` | `1d8061899ca62d680383d8dd81f13e90a36a3cb9eee2ce32d4e8cddef09eab34` |
| [Amethyst Seam](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/tec-9/amethyst-seam.js) | `tec-9-amethyst-seam` | `176a16c5f4d3d30a6d99220f8c6efad59987973ac0fc967201507de7cdafab50` |
| [Wisteria Rain](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/tec-9/wisteria-rain.js) | `tec-9-wisteria-rain` | `9de90c6e9eaf363de8728f305d135dc75429e4ec8f5f15d441d41ab93f474faa` |

## Slot 26

Board reference from line 46 · `game/verification/arda-art/ux06/base-models/ump-45/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Lantern Fair](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ump-45/lantern-fair.js) | `ump-45-lantern-fair` | `577bd705f625ac2328b768a30c3227f578bdc43f776b900d51f11e29195bfca5` |
| [Tape Loop](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ump-45/tape-loop.js) | `ump-45-tape-loop` | `d5d37fe29651efb3845b6207daa9d077edbcd13b336efb545d463879a22bdd30` |
| [Split Fig](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ump-45/split-fig.js) | `ump-45-split-fig` | `69a464a927e255bf322a37d625a069f14879159f02c669e46f61f48d222ab2dc` |
| [Paperback](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ump-45/paperback.js) | `ump-45-paperback` | `220e2093e8136004f4f8ab50f43ceb234792944e27bfc92aa833020ec4def448` |
| [Moon Jelly](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ump-45/moon-jelly.js) | `ump-45-moon-jelly` | `875f5823c06090145e8f07941a4c60c1bd328bdbeadf8acc7c0946a376ce295c` |
| [Pinwheel Post](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ump-45/pinwheel-post.js) | `ump-45-pinwheel-post` | `0b440d9baa8a6cc3d57dbbd525013457dca5dbe6b28edcac5f2460ef29df55b7` |
| [Rain Parasol](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ump-45/rain-parasol.js) | `ump-45-rain-parasol` | `eea59d2a44c610c5fb9232034c64f6518fc7d63c4bc6993b9f30c05d27d048f1` |
| [Blue Tram](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ump-45/blue-tram.js) | `ump-45-blue-tram` | `c60bb008f650cba62eb783c17a585b948770902e5d04c1769227a98b5e6728a4` |
| [Carousel Horse](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ump-45/carousel-horse.js) | `ump-45-carousel-horse` | `fb3e0864480ecea03e4f5278b712345165cd548ecdcb492069669fc96f07ed98` |
| [Cat at Dusk](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ump-45/cat-at-dusk.js) | `ump-45-cat-at-dusk` | `4d0b227b30f7bf494073ffcc6922d97043d69cf4cf0f2f55f14c22ee21f9a404` |

## Slot 27

Board reference from line 47 · `game/verification/arda-art/ux06/base-models/awp/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Tern Flight](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/awp/tern-flight.js) | `awp-tern-flight` | `aa73cf7a95b40f7c340231706ebff46d8460373a3985e91eb53a44e6d3e67de0` |
| [Night Ferry](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/awp/night-ferry.js) | `awp-night-ferry` | `e1cae8314116eaf0982d97ac8e3460815e1ca25f14efb902c182c1b516a052ff` |
| [Jacquard Runner](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/awp/jacquard-runner.js) | `awp-jacquard-runner` | `88f0d47af9170cb79ad1b37cb0da53f9a866f96a938f9875098a7b065a618908` |
| [Amber Fossil](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/awp/amber-fossil.js) | `awp-amber-fossil` | `05bbbd146521f9aedadd0dc5f9e45d54f758b521388cea7c15a3dabe84062f20` |
| [Marigold Chain](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/awp/marigold-chain.js) | `awp-marigold-chain` | `354409de59d79cd644c0f7af6299bd005628413bea72ae615a120f7b88f34abd` |
| [Peacock Train](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/awp/peacock-train.js) | `awp-peacock-train` | `e01a21d0ed259a2f0c25481c63cc5bfb4c703ec7f7c32b40425e610381760e94` |
| [Glacier Cairn](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/awp/glacier-cairn.js) | `awp-glacier-cairn` | `d424740d232a9b8975d6418cd7dd9bdee955a7564c717cedf135c87381b21b96` |
| [Long Eclipse](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/awp/long-eclipse.js) | `awp-long-eclipse` | `c63adc0aae7d5541f41f6c05ac94e5c881b60196e75d004df2050339fb442da4` |
| [Waltz Score](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/awp/waltz-score.js) | `awp-waltz-score` | `1530a249280fda7d5045737f084d1b7e00582c65b2b0378e2d7f0e527753b7cb` |
| [Ribbon Dancer](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/awp/ribbon-dancer.js) | `awp-ribbon-dancer` | `d5c2b99d3f98d79c84a6fd03cf03847af8283c2d12a5b037e617040d6cd8b87a` |

## Slot 28

Board reference from line 48 · `game/verification/arda-art/ux06/base-models/mp7/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Berry Finch](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp7/berry-finch.js) | `mp7-berry-finch` | `812f43f9d3a89b7577b2427382e8d6137923dcd58ccfac3a4c35d65e8cad77be` |
| [Lantern Walk](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp7/lantern-walk.js) | `mp7-lantern-walk` | `66d8a6aa40fc7bde534418cd1b3d4dccb5e81c813e10cff277032965699eab03` |
| [B-Side](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp7/b-side.js) | `mp7-b-side` | `1058257f4dab3e0cea234ac1384d9ede6834f88129cc2e86abb3c4824730b461` |
| [Apricot Label](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp7/apricot-label.js) | `mp7-apricot-label` | `052f45eb17565cc35e429d8652c26c95102dd93337f5f35bcb0f08cc73741ecc` |
| [Pocket Wheel](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp7/pocket-wheel.js) | `mp7-pocket-wheel` | `5871e566dea7553db186dc96bbcab82cd5e76c2f171005776bc8ad6757fcb4f0` |
| [Sill Cat](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp7/sill-cat.js) | `mp7-sill-cat` | `7e862dda9f59056d3a2b981fcc7e15e649d215634a3afd4ae1a488bf6eb86b47` |
| [Snow Mitten](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp7/snow-mitten.js) | `mp7-snow-mitten` | `8e328bc1d04c064542e46315f1a61e65dc98ce392ce78db6b56417794e9ccf87` |
| [Night Tram](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp7/night-tram.js) | `mp7-night-tram` | `917f1a13118024e009386cb04957a2bdc058cb9729f64a8e1a08b6a89a42c28c` |
| [Greenhouse Peas](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp7/greenhouse-peas.js) | `mp7-greenhouse-peas` | `0c6ee58e2d6dc51498529d85fc0bf62bf7a98a2fadc7d84ff0590fcd152144b9` |
| [Late Checkout](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mp7/late-checkout.js) | `mp7-late-checkout` | `9d45a10b5894206cdaeec822d518f46bf2a7bf54577344a5383652db92a3718b` |

## Slot 29

Board reference from line 49 · `game/verification/arda-art/ux06/base-models/famas/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Tidal Herons](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/famas/tidal-herons.js) | `famas-tidal-herons` | `c7aada14aaefc3511987d7721a9ccccd26db26cc8d960cfcf8d32415b3f6caa2` |
| [Canal Taxi](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/famas/canal-taxi.js) | `famas-canal-taxi` | `61561bcfeea0a1182eb4e193be96e6537949cab5ca6da08ac3e644293e1186d6` |
| [Velvet Marquee](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/famas/velvet-marquee.js) | `famas-velvet-marquee` | `d2bf75f8b2a0b155765141e4a1baf9440543baedda424d186a87fd5c54e1ef9b` |
| [Fairground Pony](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/famas/fairground-pony.js) | `famas-fairground-pony` | `829b71d44476fdb74fc4adc98128e44e2082587ebb2f9b601d92284c8083dd9e` |
| [Yellow Viaduct](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/famas/yellow-viaduct.js) | `famas-yellow-viaduct` | `d370c55d4409f2180ca752a5ec31eed1f94c82e5f7244786f146e41c69e4c576` |
| [Wind Orchard](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/famas/wind-orchard.js) | `famas-wind-orchard` | `09d3c7a650473ab39a7036a6bae033969858925708c8d707be773e1f2c90d2c4` |
| [Long Distance](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/famas/long-distance.js) | `famas-long-distance` | `9fc127a837e31c10fd235df26365360c3aa374ab9cf2af637e7374fceddca27d` |
| [Kiln Shelf](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/famas/kiln-shelf.js) | `famas-kiln-shelf` | `362a5222cf684e29af018bff08c476137689c0b126cf8d304a820c6a26b2e44e` |
| [Folded Summit](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/famas/folded-summit.js) | `famas-folded-summit` | `769a5570f5f510e309a22f6b4aa57d1311670daa6b06eeec4cf34111bd961dd2` |
| [Candle Choir](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/famas/candle-choir.js) | `famas-candle-choir` | `137b8e16dd89071773ff914f7e98724cfaaa813e094a01dd7c07b2538224b030` |

## Slot 30

Board reference from line 50 · `game/verification/arda-art/ux06/base-models/galil-ar/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Rain Tapir](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/galil-ar/rain-tapir.js) | `galil-ar-rain-tapir` | `929c671f0b88d8a78660ab6bedc3dabcc18f2ab59b13729f30729a88e03b19a8` |
| [Parcel Snail](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/galil-ar/parcel-snail.js) | `galil-ar-parcel-snail` | `920d7b55d4cee59624460423e88876c13f055f4a7d2ef205f9e260103a4defcb` |
| [Dressmaker's Cut](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/galil-ar/dressmakers-cut.js) | `galil-ar-dressmakers-cut` | `93b0ce5c1bac431a82976bee4ea80e239c7c945173b479fdcac3646c241f20bd` |
| [Amber Duet](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/galil-ar/amber-duet.js) | `galil-ar-amber-duet` | `dcf092ee412be536616661a3f0b7ba9cc5bac43ee3eddf55d061bd1a6562d6d9` |
| [Strata Sample](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/galil-ar/strata-sample.js) | `galil-ar-strata-sample` | `d8f81cab73372cc66d79e4b34f0d7807e3b565a50ab6ecd4bac204ef497894a7` |
| [Museum Keys](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/galil-ar/museum-keys.js) | `galil-ar-museum-keys` | `daa8a7b65e357fe15faf1d7f4f2f664fe8f71dcd0e0e216c3417294bc17179ed` |
| [Spare Lane](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/galil-ar/spare-lane.js) | `galil-ar-spare-lane` | `ec2ab3a83c17ee019f9c3cfd09e2f9157a78a0a65c2e8ccc8a82b8849ae265bb` |
| [Sardine Tin](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/galil-ar/sardine-tin.js) | `galil-ar-sardine-tin` | `bdf4ff04a7ec6b267ecdc48d277b90bf4c73c8f5f54aea0a22d540f1d61de9d4` |
| [Pearl Diver](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/galil-ar/pearl-diver.js) | `galil-ar-pearl-diver` | `31d24f9edb6ba7342912bacedaaa01d6a72b710d86a034b7bc01392a91f61cff` |
| [Tiler's Fountain](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/galil-ar/tilers-fountain.js) | `galil-ar-tilers-fountain` | `0df00ad3008fea3bb16ec89d3d0c39d10f54bb5fdbe32e52fe963feb97882718` |

## Slot 31

Board reference from line 51 · `game/verification/arda-art/ux06/base-models/p250/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Persimmon Seal](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p250/persimmon-seal.js) | `p250-persimmon-seal` | `d48510418dc5bc8da1c1da091c76b731c80d79e1fb2fdd2490eae45fb8b32e11` |
| [Bellows Song](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p250/bellows-song.js) | `p250-bellows-song` | `a0fa896e8dc7b1fb2221f0dee5c36658a6ffa765439b790553105bdec3635d75` |
| [Puddle Boot](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p250/puddle-boot.js) | `p250-puddle-boot` | `a6f51ac7fe27f8154b9ee48ad96a23b99d07fdffd1f1b2406efc431002090168` |
| [Reed Swan](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p250/reed-swan.js) | `p250-reed-swan` | `0cb5bd65fdaf9e1800d01eee266dd6839c50e0630b617eaddd28486ec08662a3` |
| [Last Ferry](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p250/last-ferry.js) | `p250-last-ferry` | `4ee63b2db2f5a6aad23ab75644f9d60f333fdc4977e046ed6b31fc83fed262cd` |
| [Parrot Tulip](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p250/parrot-tulip.js) | `p250-parrot-tulip` | `b82d4c2947f25e011c9c2cda9fcccd32a6d170316a495ce7c9140b3f29f8e296` |
| [Ink Post](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p250/ink-post.js) | `p250-ink-post` | `1c083dd8b0738660f3e71c95ec1d6e21b3a72ab090467ed4a95c748407ccf72c` |
| [Soda Siphon](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p250/soda-siphon.js) | `p250-soda-siphon` | `589dc4e88b7ebe07c7617613cc79800b262752387e174f27f0bac390465247a2` |
| [Ribbon Dancer](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p250/ribbon-dancer.js) | `p250-ribbon-dancer` | `98a9a6a27095760bee076f2f0f2550bde6699c5092f7ca5e4ee00fc76952fb6a` |
| [Harbor Lantern](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p250/harbor-lantern.js) | `p250-harbor-lantern` | `0559878703f77e425d1b8f924bccc6a0f411b38d6ea4103a1d00812f9bbad8e3` |

## Slot 32

Board reference from line 52 · `game/verification/arda-art/ux06/base-models/p90/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Orchard Bandit](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p90/orchard-bandit.js) | `p90-orchard-bandit` | `a42d2277bd3ba04275a858e2db516a604552f5becc8a98ae9b011dcf9d670e92` |
| [Pond Glider](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p90/pond-glider.js) | `p90-pond-glider` | `15feaafde4243e92b7b5b347f63394d344a78a968d2f9ef269017eb68baf1b65` |
| [Blue Note Record](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p90/blue-note-record.js) | `p90-blue-note-record` | `01940d64ead27255062864b3cbdb1ee85b73f8699136732a34819de1768fa332` |
| [Rain Parasol](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p90/rain-parasol.js) | `p90-rain-parasol` | `615b10f890c26b00183f23618c95872187274be2accd5a00737ab902b2a3d020` |
| [Night Platform](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p90/night-platform.js) | `p90-night-platform` | `a0850c935b428af5a29575a2c2ffe5786d72b2adacfd41d568e4073e08ab2095` |
| [Tide Medusa](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p90/tide-medusa.js) | `p90-tide-medusa` | `5e0658bb1d6fcfba62243b4d3e40d4adf4d346584512443061fcd56dadee686b` |
| [Brass Morning](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p90/brass-morning.js) | `p90-brass-morning` | `7e6914486869c9455d6b10c86f8296b428c57ac45b18bfd180ae1583f533dce6` |
| [Peppermint Twist](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p90/peppermint-twist.js) | `p90-peppermint-twist` | `4784527c80eb8ca3c5645fd67a301e1c3331514c81b5e90c1af8d379e2af5eab` |
| [Canvas Camp](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p90/canvas-camp.js) | `p90-canvas-camp` | `33aaa95087a592f4a88898b20f8fe5ef38f4e77ffe29c77776338f54bfb7ffd0` |
| [Sleeping Calico](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/p90/sleeping-calico.js) | `p90-sleeping-calico` | `a22bca474682eec9de54b689d5da7979b23f21f3e32de678719e9e8859b9efaa` |

## Slot 33

Board reference from line 53 · `game/verification/arda-art/ux06/base-models/ak-47/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Soundings](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ak-47/soundings.js) | `ak-47-soundings` | `d566fe2f645f745f951d28c0684a3e43b5221ab7a3704600d8013a519b24d08e` |
| [Lateen Letter](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ak-47/lateen-letter.js) | `ak-47-lateen-letter` | `80e4627783a3bae5c57030cee146be2da662943a807631d2efe6a270c4efa9a7` |
| [Bakery Knot](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ak-47/bakery-knot.js) | `ak-47-bakery-knot` | `f1f9795244a890c037a0410d6e8ccee84ff5cf8aeb551972ae6d8154173ced34` |
| [Reading Room](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ak-47/reading-room.js) | `ak-47-reading-room` | `524bfd133f16277b341122285bc91e9af92e25f02ddd1b5a84c12667a2420afe` |
| [Wisteria Arbor](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ak-47/wisteria-arbor.js) | `ak-47-wisteria-arbor` | `13437cc28f9a77dbe259d39a95fef8c11ce1ba69ae5b19da221870cb91f1344a` |
| [Peach Scooter](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ak-47/peach-scooter.js) | `ak-47-peach-scooter` | `456685712095227bf191ce6018f6104521d179ea1266eb59a4ce6401406bfb21` |
| [Jam Skate](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ak-47/jam-skate.js) | `ak-47-jam-skate` | `d801592e70cf14983095f6d74d88203f23b3e3280f732fe21d42d4fa9474302d` |
| [Mesa Planter](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ak-47/mesa-planter.js) | `ak-47-mesa-planter` | `76a9137d8b653953049de3e0066ab0541040feb757ec78bdcfb88cc30f7a6260` |
| [Shuttle Loom](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ak-47/shuttle-loom.js) | `ak-47-shuttle-loom` | `1ca38090aae58536ccff471b010c3b4c6ad5aa29471e946671594bdbd4bc9a1a` |
| [High Desert Dome](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/ak-47/high-desert-dome.js) | `ak-47-high-desert-dome` | `9b8a9aa75c04debe82404c26b84e1c0133d9e2f3d437b0a8514fe1b267132883` |

## Slot 34

Board reference from line 54 · `game/verification/arda-art/ux06/base-models/mac-10/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Paper Parade](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mac-10/paper-parade.js) | `mac-10-paper-parade` | `3835b6a81d92287d9735a2b3a18560f26f02869d85ca1611aa7a7705c3f64227` |
| [Salt Swallow](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mac-10/salt-swallow.js) | `mac-10-salt-swallow` | `8a96e53004100e0f8693c8ebde31a3591fb5d9701e393a7de47850610de19b6f` |
| [Reed Organ](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mac-10/reed-organ.js) | `mac-10-reed-organ` | `635e8f6f7e6929fe66f8fd983fbd6224b009ec9e049743a19a46e51c527640c6` |
| [Orchard Pair](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mac-10/orchard-pair.js) | `mac-10-orchard-pair` | `43d3501fafb752deb5189b42828f6b0510af29613a4b043dddffd41a11482b89` |
| [Sideshow Stub](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mac-10/sideshow-stub.js) | `mac-10-sideshow-stub` | `faa34c29ff7123a531c8dc1b6e62b33db51138797e3f8d7033a3599b0a06a6aa` |
| [Tidepool Crab](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mac-10/tidepool-crab.js) | `mac-10-tidepool-crab` | `04bfa8df2cc2e29d200fc59cc0f637cb28be8bafbae332f28f74561abed56e53` |
| [Sugar Cone](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mac-10/sugar-cone.js) | `mac-10-sugar-cone` | `c5c7d7ab949d8c900308f5960aa11fc340da2781d2a217a957c6e832f937e207` |
| [Ribbon Parcel](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mac-10/ribbon-parcel.js) | `mac-10-ribbon-parcel` | `b01a2a143d29c34e9b7b815303e3d3edf2a3121c918fde32067815eabed98a81` |
| [Brass Chorus](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mac-10/brass-chorus.js) | `mac-10-brass-chorus` | `68c142757727543ab26a64957793da5339e969615eaefb819fb782328088cc64` |
| [Night Local](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/mac-10/night-local.js) | `mac-10-night-local` | `627bade205ef9a7a7268f55dde1db0bd3bde7e4d74a609160429a74514365be4` |

## Slot 35

Board reference from line 55 · `game/verification/arda-art/ux06/base-models/chroma-crescent/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Pressed Fern](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-crescent/pressed-fern.js) | `chroma-crescent-pressed-fern` | `bb6f2180a4c3d859516f5ce90e30b6753ccb862637b931a07bf69b7993c60144` |
| [Festival Thread](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-crescent/festival-thread.js) | `chroma-crescent-festival-thread` | `fd8d6dd099b0c5f1641a2d2bfa89840a1c7750ce5e55976ac801f16d7bcbdf0c` |
| [Diver’s Pearls](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-crescent/divers-pearls.js) | `chroma-crescent-divers-pearls` | `be95bcdd31a38aa9bd717eecec2ccff39148a5c8c69b2efb51a9385bcfcf1e2b` |
| [Court Diamonds](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-crescent/court-diamonds.js) | `chroma-crescent-court-diamonds` | `bb51c15a1e47a6dfb657010475f2288fa95b8cffe0f9cdd144b879a87824d698` |
| [Copper Chimes](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-crescent/copper-chimes.js) | `chroma-crescent-copper-chimes` | `f385b9b00220ac419b2cfe3d5238d7b6b9290ff07d6ebc4691ed2795c3323e15` |
| [Toffee Twist](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-crescent/toffee-twist.js) | `chroma-crescent-toffee-twist` | `d59d52ad982134e5e1a3179053e0e702a3186f4d0238046d07fc66675009fee2` |
| [Leaded Wing](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-crescent/leaded-wing.js) | `chroma-crescent-leaded-wing` | `64c94710aacd3d787a7cd057484723c0eb73b5402904cf1798df4df1b14c62d7` |
| [Velvet Gills](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-crescent/velvet-gills.js) | `chroma-crescent-velvet-gills` | `3fb4556f0ac561f956a784cdffb6ee6b18a285d8785ce41f0c53f28eacc8f66c` |
| [Alley Cats](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-crescent/alley-cats.js) | `chroma-crescent-alley-cats` | `fec6bc5a09ec9d9ac31f5b9278199d06e20acde9f4682931af38ff90d9e08cea` |
| [Seamstress](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-crescent/seamstress.js) | `chroma-crescent-seamstress` | `e33737df5f72dd0bf2f664f8244937f295f6e3fe519dd5fb0024e246f99c2c5d` |

## Slot 36

Board reference from line 56 · `game/verification/arda-art/ux06/base-models/chroma-sail/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Evening Regatta](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-sail/evening-regatta.js) | `chroma-sail-evening-regatta` | `c8a2906e489b9a37329e2776e90fa89001d9125383fa3c3136e85349e298bbd9` |
| [Salt Heron](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-sail/salt-heron.js) | `chroma-sail-salt-heron` | `e742d4d509e0d629acd67d22ef34756bfc2f0f634b311383899590c25e85e97d` |
| [Velvet Matinee](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-sail/velvet-matinee.js) | `chroma-sail-velvet-matinee` | `7d45354c426b4de8c45ac4eee19dd42f247466b3454bca456251a3be7f6c1216` |
| [Glass Marbles](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-sail/glass-marbles.js) | `chroma-sail-glass-marbles` | `2ef70f015d4850feab6c8f50856bc2ac63955bcfd5539e8a5b83453a7e44456a` |
| [Fig Harvest](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-sail/fig-harvest.js) | `chroma-sail-fig-harvest` | `6d8dbc8ae02a4e117c1f5e8f730c40d9a0e7488e73ac05be4a1f8c3b793c50f1` |
| [Transit Eclipse](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-sail/transit-eclipse.js) | `chroma-sail-transit-eclipse` | `957142b6365480d910f0ccb14ffd75c6b28eb83a43c93c59561451e2242d2108` |
| [Ribbon Carp](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-sail/ribbon-carp.js) | `chroma-sail-ribbon-carp` | `20b8b97d791746f6b8ab06df601f8b7ee49924e5051dd7a88527e864ef8bcb54` |
| [Kiln Arch](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-sail/kiln-arch.js) | `chroma-sail-kiln-arch` | `3b67aa76c6b918f5f6855a3e6205f2251095ca3e727884f79fc3295de8d98c88` |
| [Ice Fern](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-sail/ice-fern.js) | `chroma-sail-ice-fern` | `78b71d726775dd3f0c860b805fd3c54b067300292fd379697cabe4fe6785a88c` |
| [Harbor Post](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-sail/harbor-post.js) | `chroma-sail-harbor-post` | `d4de07b23103360aa9a7d9546d4a9dc7a5c3015206c3a26a8197e1025fa30adf` |

## Slot 37

Board reference from line 57 · `game/verification/arda-art/ux06/base-models/chroma-spire/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Bluebell Hour](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-spire/bluebell-hour.js) | `chroma-spire-bluebell-hour` | `e4d9df82702e8c719aa2649ba484a4a02b6ec0d0ac1b6464792fc6408a882c68` |
| [Night Watch](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-spire/night-watch.js) | `chroma-spire-night-watch` | `900e62ee05e08067ae5a49ffee6915c55d69fe6aa0c99e64e1690aea13900eaf` |
| [Alpine Cable](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-spire/alpine-cable.js) | `chroma-spire-alpine-cable` | `3b475a85951d5e33ed81d598ccefdd68f8d7f6619a60125efa75cd2f286323e4` |
| [Lace Bobbin](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-spire/lace-bobbin.js) | `chroma-spire-lace-bobbin` | `8a3e3255bba26860f7f5bdd1e61cb752bfdfc251da5697d37dc035d6d164072e` |
| [Basalt Falls](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-spire/basalt-falls.js) | `chroma-spire-basalt-falls` | `1bd4c33024e45717e610820f95c2f956082f3c44dc8b5af95051c9b35b8e091f` |
| [Coral Ladder](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-spire/coral-ladder.js) | `chroma-spire-coral-ladder` | `efd42756bdb0ef67b1c5ff7fd94420c7a9e420c8701f8721f2373697ece811cf` |
| [Cut Opal](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-spire/cut-opal.js) | `chroma-spire-cut-opal` | `b1db2cc52f2863ebebc711a53b2c23187982db3f7b133b709f9c7e17555437c8` |
| [Scribe Feather](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-spire/scribe-feather.js) | `chroma-spire-scribe-feather` | `6537403e159502b65c0376cb1dfb42c4106ea5103c38c34aa8abaabcfe3e5143` |
| [Drying Peppers](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-spire/drying-peppers.js) | `chroma-spire-drying-peppers` | `8da3d294d209f631baa41fb41457f15e4f77401b2dcb2f32380ac0c65f9aa2ca` |
| [Blue Note](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-spire/blue-note.js) | `chroma-spire-blue-note` | `84c4bdc119cfeb3a1342351d2cfde1306f897e112810ced7b8df0222d9f4e687` |

## Slot 38

Board reference from line 58 · `game/verification/arda-art/ux06/base-models/chroma-fold/finishes/source.json`

| Current module | Finish ID | SHA-256 of module |
| --- | --- | --- |
| [Copper Seahorse](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-fold/copper-seahorse.js) | `chroma-fold-copper-seahorse` | `4a811d227fa0fcacb9615023b36b4c388a00b37759532d2fefe6056f6528b4a5` |
| [Festival Fan](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-fold/festival-fan.js) | `chroma-fold-festival-fan` | `56b0f447c3feaa6deeb1e150ce236afcd5d49a3fba9f50bf0ab6a54df2a02004` |
| [Wisteria Rain](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-fold/wisteria-rain.js) | `chroma-fold-wisteria-rain` | `bd8f4610c2a938ef4dcd9215cb5d5f9b53c2686a748d947cdeed85804b71959a` |
| [Tidal Jelly](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-fold/tidal-jelly.js) | `chroma-fold-tidal-jelly` | `0c81788c76de656033654e7199036024193c7ecf718bb26e59816a02eb58078c` |
| [Vermilion Fox](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-fold/vermilion-fox.js) | `chroma-fold-vermilion-fox` | `9c3423e0844c19d6295d0d919a16898ee8f5608afe695de0daada4f3a8e36440` |
| [Spiral Stair](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-fold/spiral-stair.js) | `chroma-fold-spiral-stair` | `38f1d0c11edf1b62f2acd1ab4140fa5e0de828aaf36c552fca55f53afbbd605a` |
| [Raku Seam](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-fold/raku-seam.js) | `chroma-fold-raku-seam` | `7c9cd1417e32f19f26787e69e4b93b5ef8678d574a7e75c9a13dccfa1e4d6043` |
| [Bread Window](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-fold/bread-window.js) | `chroma-fold-bread-window` | `0c217ed7ac54b1466d7e64a8c3eea60a840b077376ab6ce9ca5d05bdf8a473a2` |
| [Cuckoo Clock](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-fold/cuckoo-clock.js) | `chroma-fold-cuckoo-clock` | `e63a9d869175491bd7022b9ea351dbb334ab9e243dbb9078bed6a94491043331` |
| [Paper Crane](../../game/work/full-game/PrismYard.Server/wwwroot/assets/arda/devices/finishes/chroma-fold/paper-crane.js) | `chroma-fold-paper-crane` | `f2d2363474cf12fba2218018ea53f707ed4d77d7bccab3375e683f5ec26d691f` |
