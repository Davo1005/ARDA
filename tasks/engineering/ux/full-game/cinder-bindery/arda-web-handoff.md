# ARDA վեբ · Cinder Library-ի կադրերը PM05-ին և Studio-ին

**Օգտագործումը։** Տեղական ARDA վեբ թրեյլերի մոնտաժի և լոբբիի համար UX/UI 04-ը տրամադրում է իր հեղինակած Cinder Library-ի խաղային պատկերը։ Լայն կադրում ամբողջ մամլիչը, թղթի կապոցը և արևմտյան ելքը բացատրում են տարածքի գործառույթը։ Մոտիկ կադրում դիտողը կարող է կարդալ կաղնե հենակի երկայնական թելերն ու եզրի կարճ մաշվածքը։ Լոբբիի քայլելի տարբերակի աղբյուրը նույն խաղային տեսարանն է։

**Ծագումը։** UX/UI 04-ը ստեղծել է ընթերցասրահը, կազմարարանոցը, մամլիչի երկրաչափությունն ու նյութերը՝ նախագծի սեփական երկրաչափական պրիմիտիվներով։ Backend 02-ն է վարում քարտեզն ու բախումները, Frontend 02-ը՝ բեռնվող տեսարանը։ Հրապարակված միջավայրերի ուսումնասիրությունը դիզայնի հղում է։ Մոնտաժի պատկերային սկզբնաղբյուրը Prism Yard-ի Cinder Library-ն է, որը ARDA վեբ թողարկման մեջ ներկայացվում է նոր անունով։ [Աշխարհի հեղինակների գրառում](../../../../../legal/next-playable-provenance.md) · [Կազմարարանոցի հանձնում](README.md) · [Կաղնու հանձնում](oak-study/README.md)

| Խաղային մուտք | Ստուգված SHA-256 |
| --- | --- |
| [Մամլիչ և կաղնի](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/cinder-library/bindery.js) | `d8a83092512bfdbfb290158a2c9054558b93e5caf0d3cb9daff045c00491c7e4` |
| [Cinder-ի հեղինակային արվեստ](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/cinder-library/art.js) | `07fbdc722ce002e7bb2ac2541840402b4fdf7bf5007885a4e4a323e9990ff08f` |
| [Տեսարանի բեռնիչ](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/cinder-library/scene.js) | `67ace85826c840244d820077046253e7a5a30271388ad1fcbda90f73f0965bce` |
| [Քարտեզ](../../../../../game/work/full-game/PrismYard.Server/wwwroot/assets/maps/cinder-library.json) | `3a6a12e4e3b5aa4b6f4bb60ae48c550b0f19099598be9068588c09dd66c7590d` |

**Ընտրված երկու բնօրինակները։** Product Lead-ի ընտրած հերթը լայն տեսքն է, ապա կաղնու մոտիկ տեսքը։ Երկու բնօրինակներն էլ 1366 × 850 PNG են։ Յուրաքանչյուր նկարի SHA-256-ը վերահաշվվել է ֆայլից ու համընկել իր խաղարկման մատյանին։

| Կադր և կիրառություն | Խաղարկում | PNG SHA-256 |
| --- | --- | --- |
| Ամբողջ մամլիչը, հենաոտքերն ու արևմտյան բաց ելքը (`../../../../../game/qa/evidence/QA-60/Q60-CREATIVE-INTEGRATION-01/cinder-bindery-official/full-press-and-west-exit-A.png`) · տարածքը ներկայացնող լայն կադր | 54893 պաշտոնական, QA-60, `Q60-BINDERY`, R1 `f00afef0995f4e779bc89025fde234b2`, 11:01:39.155 UTC | `4a422fd4ce04784061c9855c2021c0d1d175b811238e22eec3221455f1cbb672` |
| Մոտակա կաղնե հենակի թելերն ու ձեռքի բարձրության մաշվածքը (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/cinder-press-oak/dev-first/press-and-west-exit-A.png`) · նյութի մոտիկ կադր | 5238 Dev, QA-57, `Q57-CINDER-OAK`, R1 `a47d4b4ec7254caa90955f2981b7a95c`, 11:06:27.239 UTC | `dc05139463eb30fdd24f1798998ff2ef964d0a01f93b2a561394576965deb23d` |

Երկու խաղարկումներն էլ եղել են 2026-12-11-ին։ 54893-ի փաթեթը `cd591196d1c2a4c14e8a6bf59174ba1194c9d4e6a0ef4866bb7482cf1bb07dfb` է, մամլիչը՝ `ab1f5ae9ba874bb237316aa67f48b6f6b9e5a7f566a3eaa59c93f688fe22648f`։ 5238-ի փաթեթը `88a04474e2b2b08c52d89e42d93bea6d4d04f7209f5fe0c1537f1068669efbf5` է, մամլիչը՝ վերը նշված `d8a83092…` տարբերակը։ Կադրերում պահպանված Prism Yard գրությունը պատկանում է սկզբնական խաղային միջերեսին։ 54893-ի մատյան (`../../../../../game/qa/evidence/QA-60/Q60-CREATIVE-INTEGRATION-01/cinder-bindery-official/observations.json`) · 5238-ի մատյան (`../../../../../game/qa/evidence/QA-57/Q57-WORLD-ENTRY-01/cinder-press-oak/dev-first/observations.json`)

**54894-ի առանձին հղում։** Մայր փաթեթը սպասում է OPS-48-ի READY-ին։ Երբ QA-60-ը հանձնի այդ խաղարկման բնօրինակը, PM05/Studio-ն դրա հղումը կստանա 54894-ի սեփական փաթեթի և PNG-ի հեշերով։ OPS-48-ի հանձնում (`../../../../../game/verification/cinder-press-oak/ops/handoff.json`)

**Մոնտաժի գրանցում։** Studio-ն օգտագործված խաղային PNG-ի ID-ն և հեշը կապում է MP4-ի ժամանակակետին։ Կադրված կամ չափափոխված տարբերակի համար սկզբնաղբյուր է մնում ամբողջ PNG-ն։ Այս հանձնումը վերաբերում է վեբ արտադրության պատկերին․ Studio-ն առանձին գրանցում է ձայնի և ARDA բառանշանի ծագումը։ Արտաքին հրապարակման օգտագործման ծավալը վարում է Legal Lead-ը։ [ARDA-ի մեդիայի աղբյուրների ստուգում](../../../../company/GAME-LEGAL-05.md) · [Studio-ի տոմս](../../../../commercial/ARDA-TRAILER-01.md)
