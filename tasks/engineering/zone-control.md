# PY-ZONE-01 · Zone Control

<a id="product-acceptance"></a>

**Product Lead-ն ընդունել է PY-ZONE-01-ը տեղական խաղի համար 2026-12-11 05:59:50.228 UTC-ին։** Պաշտոնական խաղը (տեղական փորձի հասցե) աշխատում է PID 40844-ով՝ `35ea4659608fbe79bd15b77d70bb575d96924ddcc2fa21545628b34938ad183f`։ 54859-ի `98625bf1…` տարբերակում ընդունվել են Opal-ի Amber 10–2 և Cinder-ի Cyan 10–2 արդյունքները, երկու Replay և Classic հսկիչը։ Վերջնական փաթեթի սերվերի DLL-ը նույնն է՝ `9e5d1744…`։ QA-38-ի վերջնական ստորագրությունը՝ `74fe1c8ae9585931a7d0714c3aadb78efb4acd788633274fcf5c646a3b4ae9d3`։ QA Lead-ի որոշում (`../../game/qa/evidence/QA-38/Q38-ZONE-01/qa-lead-acceptance.json`) · Ops-ի ստացական (`../../game/verification/lobby/ops/handoff.json`) · [PM ցուցիչ](../README.md) · [Նախորդ ընդունում](playable-expansion.md#product-acceptance)։

## Ռեժիմ և աշխարհներ

Մեկ խաղացողի ու հակառակորդ բոտի մարզումը երկու աշխարհում ընդունվել է 54861-ի առանձին խաղարկմամբ։ [PY-ZONE-BOT-01-ի որոշում և QA-40](zone-bot-practice.md#product-acceptance)։

<a id="py-zone-guide-01"></a>

### PY-ZONE-GUIDE-01 · Հուշում՝ ըստ խաղացողի դիրքի

54861-ի Q40-HANDOFF-ում Cyan խաղացողն առաջին միավորն արդեն ստացել էր, բայց շարունակում էր տեսնել օղակին մոտենալու հուշումը։ Դրսի Amber-ի էջում նույն տեքստն էր։ Ներսի Cyan (`../../game/qa/evidence/QA-40/Q40-ZONE-BOT-01/final-handoff-54861/previous-point-A.png`) · Դրսի Amber (`../../game/qa/evidence/QA-40/Q40-ZONE-BOT-01/final-handoff-54861/previous-point-B.png`)։

QA-41-ի ընդունումից հետո Product Lead-ը մեկնարկեց շտկումը։ [PY-ZONE-GUIDE-01-ի գործող քարտ](zone-guide.md)։

Լոբբիի «Game mode» ընտրիչի լռելյայն ռեժիմը Classic-ն է (`classic`)։ Հին սենյակը, որի տվյալներում ռեժիմ չկա, բացվում է Classic-ով։ Zone Control-ի ID-ն `zone-control` է։ Սերվերը պահում է սենյակի առանձին `gameMode` դաշտը և բոլոր միացողներին տալիս նույն ռեժիմը։ PM 08-ը վարում է ռեժիմի կանոնները, PM 06-ը՝ երկու աշխարհների գոտիները։

Ստեղծողը մինչև սենյակը ստեղծելը տեսնում է՝ որ աշխարհներում է Zone Control-ը հասանելի։ Գործող սենյակի հրավերը մինչև Join հայտնում է, որ կիրառվելու են ստեղծողի կարգավորումները։ Նախամուտքի `/access`-ը պահում է առկա չորս հանրային դաշտը։ Մուտքից հետո երկու էջերն էլ ցույց են տալիս սերվերի ուղարկած իրական ռեժիմն ու աշխարհը, այդ թվում երբ միացողի նախնական ընտրությունը տարբերվել է։

| Աշխարհ | Գոտու կենտրոն (x, z) | Ընդունում |
| --- | --- | --- |
| Opal Viaduct | (0, 0) | Հատակի նշված շրջանը կապվում է կամրջատան իրական տեսքին և սերվերի նույն կետին։ |
| Cinder Library | (−6, 4) | Հատակի նշված շրջանը կապվում է ընթերցասրահի իրական տեսքին և սերվերի նույն կետին։ |

Երկու աշխարհում էլ շառավիղը 3.0 մ է՝ ներառյալ սահմանը։ Միայն մեկ թիմի խաղացողների ներկայությամբ յուրաքանչյուր լրիվ անընդմեջ վայրկյանը տալիս է մեկ թիմային միավոր՝ անկախ գոտում այդ թիմի մարդկանց քանակից։ Դատարկ գոտին, երկու թիմերի միաժամանակյա ներկայությունը կամ մյուս թիմին վերահսկման անցումը զրոյացնում են նախորդ թերի վայրկյանը։ Թիմի հաշիվը ձևավորվում է գոտու վերահսկումից։

10 միավորի առաջինը հասած թիմը հաղթում է։ 90 վրկ-ի ավարտին առավել միավոր ունեցող թիմը հաղթում է, հավասարության դեպքում արդյունքը ոչ-ոքի է։ Replay-ը սկսում է նոր ռաունդ՝ նոր `roundId`, զրո հաշիվ, զրո կուտակված ժամանակ և մաքրված գոտու կազմ։ Սենյակը պահում է ռեժիմը, աշխարհը և խաղաշարի սովորական ընթացքը։

## Խաղացողի միջերես

**UX/UI 07-ի իրական չափում, 54859։** `98625bf1…` թեկնածուում Q38-OPAL-ի և Q38-CINDER-ի երկու խաղացողի 35 կադրերում վահանակի վիճակը, երկու թիմի ներկայությունը և միավորները համընկան նույն էջի սերվերային վիճակին։ Երկու աշխարհի մեկնարկից էլ խաղացողը կարդում է՝ ուր գնալ և ինչպես միավոր ստանալ։ 1280×850-ում վահանակը տեսադաշտի կենտրոնից դուրս է։ Վիճարկումը բացատրում է հաշվի դադարը, արդյունքը՝ 10 միավորի շեմը, նոր ռաունդի աղյուսակը վերադառնում է զրոյի։ Opal-ի մեկնարկ (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-opal-2/01-spawn-A.png`) · Cinder-ի հակառակ մեկնարկ (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-cinder-1/01-spawn-B.png`) · Կադրեր, DOM, սերվերային հաշիվ և SHA-256 (`../../game/verification/zone-control/ux07/live-ui.json`) · Մատուցված 4 ֆայլ (`../../game/verification/zone-control/ux07/http-54859.json`)։

ZONE-HUD-UX07-ի [ոճաթերթը](../../game/work/full-game/PrismYard.Server/wwwroot/zone-hud.css) գոտու վահանակը տեղադրում է խաղադաշտի աջ եզրին՝ Leave room կոճակից ներքև։ Դատարկ, վիճարկվող, Cyan և Amber վիճակները ունեն իրենց անունը և տարբեր նշան՝ օղակ, երկու շեղ գիծ, շեղանկյուն և եռանկյուն։ «Team / In zone / Points» աղյուսակում թիմի ներկայությունն ու հաշիվը առանձին սյունակներում են։ Opal-ի հուշումն ուղղում է կամրջատան կենտրոն, Cinder-ինը՝ ընթերցասրահի նշված օղակ։ Վիճարկման ժամանակ ցուցադրվում է «Both teams are inside. Scoring is paused.»։ F06-ի և Web-ի իրական բաղադրիչներով ստուգվել է 2 աշխարհ × 4 վիճակ, արդյունքի 5 տարբերակ, վերամեկնարկը և Classic-ի թաքնված վահանակը։ Բաղադրիչների ստուգում և աղբյուրների հեշեր (`../../game/verification/zone-control/ux07/component.json`)։

Dev Lead-ը և Product Lead-ը հաստատել են ստեղծման `gameMode=classic|zone-control` պարամետրը և սերվերի `roomConfig.mode` դաշտը։ Zone Control-ի `state.zone`-ը պարունակում է `x,z,radius`, `status` (empty, controlled կամ contested), `owner` (null, cyan կամ amber) և `counts.cyan/amber`։ Դատարկ և վիճարկվող վիճակներում owner=null է։ Դիտողն ու ժամանակավորապես պահված տեղը գոտու ներկաների թվի մեջ չեն մտնում։ Classic-ում դաշտը բացակայում է կամ null է։ Հաշիվը, հաղթողը և շարքը գալիս են առկա `state.scores/winner/series` դաշտերից։ Վիճարկվող գոտում սարքի օրինական հպումը թիմային միավոր չի ավելացնում։

| Արդյունք | Տոմս և պատասխանատու | Ընդունող |
| --- | --- | --- |
| Սենյակի ռեժիմ և Classic-ի համատեղելիություն | ZONE-ROOM-B03 · Backend 03 | Dev Lead, PM 08 |
| Գոտու ժամանակ, հաշիվ և Replay | ZONE-RULE-B06 · Backend 06 | Dev Lead, PM 08 |
| [Opal/Cinder կենտրոններ և հատակի նշում](series/worlds-pm.md#py-zone-01) | ZONE-WORLD-B02 · Backend 02, ZONE-RENDER-F02 · Frontend 02, ZONE-ART-UX02 · UX/UI 02 | Dev Lead և Product Lead, PM 06 |
| Անկախ C# ստուգում | ZONE-CHECK-B04 · Backend 04, `game/verification/zone-control/server-contract.json` | Dev Lead, PM 08 |
| Մուտքի ընտրիչ, HUD և Help | ZONE-ENTRY-F01 · Web, ZONE-HUD-F06 · Frontend 06, ZONE-HUD-UX07 · UX/UI 07 | Dev Lead և Product Lead |

UX/UI 07-ը պատասխանատու է ընտրիչի, HUD-ի և Help-ի համար, UX/UI 02-ը՝ աշխարհում տեսանելի հատակային շրջանի։ Երկու թիմերի էջերում համընկնում են գոտին պահող թիմը, ներկաների թվերն ըստ թիմի, թիմերի հաշիվը և ռաունդի արդյունքը։ Help-ի հաստատված տեքստը՝ “Hold the marked zone alone as a team. Score 1 point per second. First to 10 wins. Empty or contested zones score no points. 90-second round.”

Product-ի հաստատած 3 մ շառավղով նշանի աշխատանքային աղբյուրի SHA-256-ն է `8b14de04030ac99b2dadb49eb702dd5452441b0cc35fb9795b3dbdf883fb5dbc`։ PM-01-ը վերահաշվեց ֆայլը։ Վաղ `c410e92b…` փաթեթում նշանի հեշը `47a1405c…` էր։ QA-38-ի թեկնածուում Dev/Ops-ը համադրում են չորս վիճակների նոր նշանի աղբյուրը, փաթեթն ու HTTP պատասխանը։ [Նշանի աղբյուր](../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/zone-mark.js) · Աշխարհների չափագրում (`../../game/verification/zone-control/product/world-geometry.json`)։

<a id="dev-zone-delivery"></a>

## Dev-ի խաղարկելի հանձնումը

Առաջին Dev խաղը (տեղական փորձի հասցե) մատուցվում է առանձին պահոցով։ 2026-12-11 05:46:40 UTC-ին PID 26928-ից բոլոր 169 ստատիկ ֆայլերը համընկան `c410e92b…` փաթեթին։ Release build-ն ավարտվեց 0 սխալով և 0 զգուշացմամբ, `dotnet test`-ը՝ 0 ելքի կոդով։ Տասը աշխարհների ցանկում Opal-ի և Cinder-ի երկրաչափությունը համընկավ խաղի API-ին։ QA Lead-ը ստացել է այս տարբերակը առաջին բնական փորձի համար։ Սառեցված ֆայլացանկ (`../../game/verification/zone-control/publish/c410e92b8d16922f84e7bc5317005d72e1bf0197ae4a88fb4ad0e8141ffdfa36.json`) · HTTP պատասխաններ և DLL (`../../game/verification/zone-control/dev/c410e92b8d16922f84e7bc5317005d72e1bf0197ae4a88fb4ad0e8141ffdfa36/http-5219.json`)։

Dev Lead-ը Ops-ին և QA-ին հանձնեց `98625bf163738ec82b25c409935d0f8d0dfc64a7ec83ebaae126000e77c14b81` փաթեթը։ Release build՝ 0 սխալ, 0 զգուշացում։ `dotnet test`՝ ելք 0։ 458 ֆայլի SHA-256-ից վերակառուցված փաթեթի հեշը համընկավ մատյանի հետ։ Սերվերի DLL-ը՝ `9e5d1744fa6d772045dc5e7a4e3530e9967b6e5ec75be646e5c28ecd6ebc2210`։ Առաջին խաղարկման հիման վրա նոր տարբերակը մեկնարկին ցույց է տալիս աշխարհի ուղղությունն ու միավոր ստանալու նպատակը, վիճարկման ժամանակ՝ հաշվի դադարի պատճառը, իսկ ավարտին՝ շեմին հասնելը կամ ժամի արդյունքը։ Կազմի պիտակն ու թիվը գրվում են միասին։ Հաղթողի հեռանալիս գոտու կազմը թարմացվում է նաև ավարտված ռաունդում։ Վերջնական ֆայլացանկ (`../../game/verification/zone-control/publish/98625bf163738ec82b25c409935d0f8d0dfc64a7ec83ebaae126000e77c14b81.json`) · 16 փոփոխված աղբյուրների հեշեր (`../../game/verification/zone-control/dev/98625bf163738ec82b25c409935d0f8d0dfc64a7ec83ebaae126000e77c14b81/source-comparison.json`)։

| Պատասխանատու | Փաթեթի փոփոխված ֆայլեր |
| --- | --- |
| ZONE-ROOM-B03 | `GameConnection.cs`, `RoomDirectory.cs`, `GameRoom.cs` |
| ZONE-RULE-B06 | `ZoneHoldClock.cs`, `GameRoom.ZoneControl.cs`, `GameRoom.Devices.cs` |
| ZONE-WORLD-B02 | `Worlds/ZoneCatalog.cs`, `Program.cs` |
| ZONE-ENTRY-F01 | `wwwroot/index.html`, `wwwroot/client.js`, `wwwroot/game-reconnect.js` |
| ZONE-RENDER-F02 | `wwwroot/arena.js`, `wwwroot/zone-renderer.js` |
| ZONE-HUD-F06 | `wwwroot/zone-hud.js` |
| ZONE-HUD-UX07 | `wwwroot/zone-hud.css` |
| ZONE-ART-UX02 | `wwwroot/assets/worlds/zone-mark.js` |

Անկախ սերվերային ընդունման տերը ZONE-CHECK-B04-ն է։ C# գործարկիչ (`../../game/work/full-game/checks/ZoneControlChecks/Program.cs`)։

<a id="qa-38"></a>

## QA-38 · Q38-ZONE-01

<a id="mode-rules-acceptance"></a>

QA Lead-ը 2026-12-11 05:55:46.920 UTC-ին ընդունել է 54859-ի չորս այցերը։ Համընկել են 41/41 PNG և 7/7 WS մատյանների հեշերը։ Երկու աշխարհի 32/32 դիտարկված փուլերում վերևի հաշիվը, կողային աղյուսակը և սերվերի իրական վիճակը համընկել են։ QA Lead-ի 54859-ի ստացական՝ SHA dba62c8f… (`../../game/qa/evidence/QA-38/Q38-ZONE-01/qa-lead-54859.json`)։

**Product Lead-ի և PM 08-ի մասնակի ընդունում։** 54859/PID 16888, `98625bf1…`, DLL `9e5d1744…`։ Q38-OPAL-ում 1/1 վիճարկման ժամանակ հաշիվը կանգնել է 2–0-ի վրա, վերջում Amber-ը հաղթել է 10–2։ Q38-CINDER-ում 1/1-ի ժամանակ հաշիվը կանգնել է 0–2-ի վրա, վերջում Cyan-ը հաղթել է 10–2։ B-ի լոբբիի ընտրությունը տարբերվել է սենյակի կարգավորումներից, բայց երկու welcome-ներում էլ եղել է սենյակի իրական աշխարհն ու ռեժիմը։ Երկու Replay-ն էլ ստացել են նոր ռաունդ՝ Opal `481d6360…` → `89da8db4…`, Cinder `e73f1315…` → `1ac8ab09…`, զրո հաշիվ, 0/0 գոտի և owner=null։ Աշխարհը, ռեժիմն ու շարքի մեկ հաղթանակը պահպանվել են։ Product Lead-ը ստուգել է Classic/Opal/Cinder-ի 41/41 պաշտոնական կադրերը, PM 08-ը՝ չորս WS մատյաններն ու 12/12 վիճարկման, ավարտի ու Replay-ի կադրերը։ Նույն DLL-ի B04-ի անկախ փորձն անցել է 5/5, SHA-256՝ `3fc203139024aeab9c642f9e97872549a0b4d65387c5f638e0856404c59d1ed3`։ Opal-ի մատյան (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-opal-2/observations.json`) · Cinder-ի մատյան (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-cinder-1/observations.json`) · Սերվերային պայմանների ստացական (`../../game/verification/zone-control/server-contract.json`)։

**Առաջին խաղարկում՝ Dev `5219`, Q38-OPAL։** A-ն ստացել է `welcome` 05:48:10.235 UTC-ին, B-ն՝ 05:48:13.178-ին։ Amber-ը հաղթել է 10–1՝ 70 վայրկյան դեռ մնացած։ Երկու էջում երևացել են հաղթողն ու հաշիվը, բայց էկրանից պարզ չէր, որ ռաունդն ավարտել է 10 միավորի շեմը։ Replay-ից հետո երկու էջում հաշիվը 0–0 էր, գոտին՝ դատարկ։ Սենյակի փակումը գրանցվել է 05:48:35.201 UTC-ին, դիտարկիչներինը՝ 05:48:36.835-ին։ Վերջնական `54859` տարբերակում Gameplay QA-ն պետք է ստուգի՝ արդյոք արդյունքի էկրանը խաղացողին բացատրում է շեմով հաղթանակը։ Երկու էջի համադրում (`../../game/qa/evidence/QA-38/Q38-ZONE-01/multiplayer-partial-5219.json`) · B-ի արդյունքի կադր (`../../game/qa/evidence/QA-38/Q38-ZONE-01/partial-5219/q38-opal-1/08-result-B.png`)։

**Ելակետը ստուգված է։** 54858/PID 38780-ի `Q38-BASE` սենյակում երկու սովորական Join-ից հետո երկու էջն էլ ստացել են Depot 1v1, նույն R1-ը (`10c09788…`), երկու խաղացող և 0–0։ Հին պատասխանում mode-ը բացակայում է, zone=null։ Փակվել է 2026-12-11 05:43:06.840 UTC-ին։ A-ի կադր (`../../game/qa/evidence/QA-38/Q38-ZONE-01/baseline-54858/03-playing-A.png`) · B-ի կադր (`../../game/qa/evidence/QA-38/Q38-ZONE-01/baseline-54858/03-playing-B.png`)։

Միակ վարողը Gameplay QA-ն է, ընդունողը՝ QA Lead։ Սենյակներն են `Q38-OPAL` և `Q38-CINDER`։ 54858-ի առաջին սովորական այցը համեմատության ելակետն է։ Նոր թեկնածուի երկու անկախ խաղացողի էջերում գրանցել առաջին ռաունդի հուշումը, գոտու գրավումը, առաջին թիմային միավորը, վիճարկման ընթացքում հաշվի կանգը, վերահսկման անցումը, հաղթողի ու պարտվողի արդյունքը և Replay-ի զրոյացումը։ Յուրաքանչյուր գործողությունը կապել թեկնածուին, սենյակին, նույն ռաունդի և խաղացողների ID-ներին, սերվերի ժամին ու երկու դիտակետին։ Multiplayer QA-ն համադրում է նույն փորձի երկու էջերի ստացած սերվերային վիճակները։ QA-38-ի քարտ (`../../game/qa/QA-38-result.md`) · Նոր խաղարկման մատյան և կադրերի հղումներ (`../../game/qa/evidence/QA-38/Q38-ZONE-01/observations.json`)։

**Առաջին Zone փորձ · Q38-OPAL, Dev 5219։** A և B-ն սովորական մուտքից հետո խաղացել են նույն առաջին ռաունդը։ Երկուսը գոտու ներսում էին՝ Cyan 1 / Amber 1, և վիճարկման ընթացքում երկու էջերում ու սերվերում հաշիվը մնացել է 1–0։ Amber-ը հաղթել է 10–1՝ ժամացույցին 70 վրկ մնացած։ Replay-ով բացվել է նոր ռաունդ։ Փորձը փակվել է 05:48:35.201 UTC-ին։ Վիճարկման էկրան (`../../game/qa/evidence/QA-38/Q38-ZONE-01/partial-5219/q38-opal-1/06-contested-A.png`) · Նույն խաղի մատյան (`../../game/qa/evidence/QA-38/Q38-ZONE-01/observations.json`)։

Այս թողարկման հուշումների ընդունումը կատարվում է պաշտոնական նույն QA-38-ով։ 05:48:13.854/.891 UTC-ի մեկնարկային կադրերում շրջանակն ու «Zone empty» գրությունը երևում են, իսկ խաղացողին հասկանալի ուղին ու թիմի նպատակը բացակայում են։ ZONE-HUD-F06 և ZONE-HUD-UX07 հանձնում են երկու մեկնարկային դիրքերից ընթեռնելի հուշում։ 05:48:34.384/.486 UTC-ի երկու վերջնաէկրաններում հաղթողն ու 1–10 հաշիվը կարդացվում են, սակայն հաղթանակի շեմը չի բացատրվում։ ZONE-HUD-F06-ը երկու կողմերում կապում է արդյունքը սերվերի իրական պատճառին՝ 10 միավոր, ժամի ավարտին առավելություն կամ ոչ-ոքի։ Մեկնարկ A (`../../game/qa/evidence/QA-38/Q38-ZONE-01/partial-5219/q38-opal-1/01-spawn-A.png`) · Մեկնարկ B (`../../game/qa/evidence/QA-38/Q38-ZONE-01/partial-5219/q38-opal-1/01-spawn-B.png`) · Արդյունք A (`../../game/qa/evidence/QA-38/Q38-ZONE-01/partial-5219/q38-opal-1/08-result-A.png`) · Արդյունք B (`../../game/qa/evidence/QA-38/Q38-ZONE-01/partial-5219/q38-opal-1/08-result-B.png`)։ Քանի դեռ երկու թիմերն էլ ներսում են, երկու կողմի HUD-ը պետք է բացատրի հաշվի դադարը։ 5219-ի 05:48:22.050–23.506 UTC պատուհանում գոտու կազմը 1/1 էր և հաշիվը մնաց 1–0, կադրում երևում էին «Zone contested» և թվերը։ Վերջնական թեկնածուում ZONE-HUD-F06-ը և CS/QA-ն նույն պատուհանում համադրում են բացատրությունն ու ավելի քան մեկ վայրկյան կանգնած հաշիվը։ Cyan-ի վիճակ (`../../game/qa/evidence/QA-38/Q38-ZONE-01/partial-5219/q38-opal-1/06-contested-A.png`) · Amber-ի վիճակ (`../../game/qa/evidence/QA-38/Q38-ZONE-01/partial-5219/q38-opal-1/06-contested-B.png`)։

**54859-ի ընդունված խաղային արդյունք և մեկ բաց UI քայլ։** `98625bf1…` փաթեթում Opal-ի երկու խաղացողներն էլ ստացել են կամրջատան կենտրոն հասնելու և թիմի համար միավոր հավաքելու հուշումը։ Վիճարկման պահին երկուսն էլ տեսել են «Both teams are inside. Scoring is paused.», գոտում՝ 1/1, հաշիվը՝ 2–0 ավելի քան 3.11 վրկ։ Արդյունքում երկու էջն էլ հայտնել են «Amber reached 10 points.»։ Բայց 05:52:44.287 UTC-ին կենտրոնում դեռ երևացել է նախորդ «Zone held · Cyan +1» ծանուցումը։ Product Lead-ն ընդունել է սերվերի վարքը և նախորդ անցած քայլերը։ Մեկնարկ A (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-opal-2/01-spawn-A.png`) · Մեկնարկ B (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-opal-2/01-spawn-B.png`) · Վիճարկում A (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-opal-2/06-contested-A.png`) · Վիճարկում B (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-opal-2/06-contested-B.png`) · Արդյունք A (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-opal-2/08-result-A.png`) · Արդյունք B (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-opal-2/08-result-B.png`)։

**54860-ի UI ուղղումն ընդունված է։** Web/ZONE-ENTRY-F01-ի `client.js`-ում մարվում է նախկին թիմի միավորի ծանուցումը վիճարկման անցնելիս։ `Q38-TOAST` R1 `4c03646c…`-ում 05:58:33.905 UTC-ին երկու կողմերը տեսել են Cyan +1, իսկ առաջին վիճարկվող կադրում՝ 05:58:34.401/.400, կենտրոնն ազատ էր և վահանակում երևում էր դադարի բացատրությունը։ Գոտում 1/1 ներկայությամբ երկու էջերն էլ ստացել են 31-ական վիճակ՝ 1–0 հաշիվը 1.446/1.448 վրկ անփոփոխ։ QA Lead-ը հաստատել է 4/4 կադր և 2/2 WS մատյան։ Cyan-ի կադր (`../../game/qa/evidence/QA-38/Q38-ZONE-01/contested-54860/first-contested-A.png`) · Amber-ի կադր (`../../game/qa/evidence/QA-38/Q38-ZONE-01/contested-54860/first-contested-B.png`) · Անցման մատյան (`../../game/qa/evidence/QA-38/Q38-ZONE-01/contested-54860/observations.json`) · Մատուցված ֆայլերի համադրում (`../../game/verification/lobby/ops/changes-from-zone.json`)։

| Ընդունող | Ինչ է ստուգում նույն խաղարկումից |
| --- | --- |
| Finance Operations → Biz Lead · PY-PROD-ACTUAL-01 | **Ֆինանսական ընդունումն ավարտված է։** CFO-ն և PM-01-ը համադրել են նույն նոր A-ի երեք հաշվային վիճակները պաշտոնական 54859/PID 16888, `98625bf1…` փաթեթում։ A-ն սովորական մուտք է գործել 05:52:34.818 UTC-ին։ `Q38-OPAL`, R1 `481d63602b274c789327eac8c7a52c8e`, A-ի խաղային ID՝ `1e17cb0ad2fc4187a63a0d4d7d2c38cc`։ A-ն Cyan-ի գոտում էր։ 05:52:42.004 UTC-ի 0–0-ից երկու էջերն էլ ստացել են 1–0՝ A-ն 05:52:42.063-ին, B-ն՝ .064-ին։ Մուտքից առաջ, առաջին միավորից հետո և ելքին A-ն ունեցել է 0 կրեդիտ, 0 իր, 0 պատվեր և 0 ստացական։ Գնում, կրեդիտի ծախս և նոր վճարային ստացական՝ 0։ Biz Lead-ի որոշում (`../company/PY-PROD-ACTUAL-01.md`) · Երեք հաշվային վիճակ և առաջին միավոր (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-opal-2/observations.json`) · A-ի ստացած վիճակներ (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-opal-2/A-ws.ndjson`) · B-ի ստացած վիճակներ (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-opal-2/B-ws.ndjson`)։ |
| Studio → GTM Lead · COM-015 | GTM Lead-ն ընդունել է խաղացողի չորս քայլերը։ Opal-ի մեկնարկային հուշումն ուղղորդում է դեպի կամրջատան կենտրոնի օղակը, Cinder-ինը՝ ընթերցասրահ։ Խաղացողի քարտ (`../commercial/player-card.md`) · [GTM-ի ընդունում](../commercial/positioning.md)։ |
| CS → CX Lead · COM-017 | CX Lead-ն ընդունել է երկու աշխարհների ուղղության հուշումները և 54860-ի Q38-TOAST-ը։ Երկու էջում առաջին վիճարկվող կադրից հին «+1»-ը մարել է, գոտում մեկական խաղացող էր, հաշիվը՝ 1–0 շուրջ 1.45 վրկ։ [CX-ի ընդունում](../commercial/cx-handoff.md)։ |
| Support → CX Lead · COM-016 | CX Lead-ն ընդունել է 54859-ի չորս վերջնաէկրանները։ Opal-ում երկու խաղացողներն էլ տեսան, որ Amber-ը հասավ 10 միավորի և հաղթեց 10–2։ Cinder-ում նույն հաշվով հաղթեց Cyan-ը։ Support-ի քարտ (`../commercial/issue-report.md`) · [CX-ի ընդունում](../commercial/cx-handoff.md)։ |

<a id="zone-art-ux02"></a>

## ZONE-ART-UX02 · Գոտու հատակային նշան

**Ընդունված է։** Product Lead-ը `54859/98625bf1…` թեկնածուի երկու խաղային կադրերում հաստատեց, որ հատակային նշանը համընկնում է HUD-ում նշված թիմին։ Opal-ի B խաղացողը տեսավ Cyan-ի շեղանկյունը, իսկ Cinder-ի A խաղացողը՝ Amber-ի եռանկյունը։ Opal-ի ստուգված կադր (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-opal-2/04-single-owner-B.png`) · Cinder-ի ստուգված կադր (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-cinder-1/04-single-owner-A.png`)։

Հեղինակ՝ UX/UI 02, PM 06, ընդունող՝ Product Lead։ Frontend 02-ի [ռենդերը](../../game/work/full-game/PrismYard.Server/wwwroot/zone-renderer.js) երկու աշխարհների համար միացնում է մեկ [բնօրինակ արվեստի աղբյուր](../../game/work/full-game/PrismYard.Server/wwwroot/assets/worlds/zone-mark.js)։ SHA-256՝ `8b14de04030ac99b2dadb49eb702dd5452441b0cc35fb9795b3dbdf883fb5dbc`։ Կենտրոնն ու շառավիղը գալիս են `state.zone`-ից։ Նշանն արտաքին պատկեր, տառատեսակ կամ հյուսվածք չի բեռնում։

Օղակի արտաքին եզրը սերվերի 3 մ սահմանն է։ Դատարկ գոտուն համապատասխանում է բաց օղակ, Cyan-ին՝ շեղանկյուն, Amber-ին՝ եռանկյուն, վիճարկմանը՝ խաչ։ Նույն նշանը կրկնվում է հատակի կենտրոնում և ութ ցածր սալիկների երկու երեսներին։

**Դիզայնի ստուգում։** 2026-12-11 05:52 UTC-ին մեկ Chrome էջը 54859/PID 16888-ից բեռնեց մեկ թեկնածու՝ `98625bf163738ec82b25c409935d0f8d0dfc64a7ec83ebaae126000e77c14b81`։ Խաղի WebGL ռենդերում տեսախցիկը դրեցի քարտեզի իրական մեկնակետերին։ Նշանը երևաց չորս բաց դռնային դիտակետերից։ Կենտրոնից 7,3 մ հեռավորության վրա երկու աշխարհներում էլ ստուգեցի բոլոր չորս նշանները՝ նախապես տրված վիճակներով։ Բոլոր 12 բնօրինակ PNG-ները 1280×720 են։ Յոթ մատուցված աղբյուրների SHA-256-ները համընկան ֆայլացանկին։ Թեկնածուի ֆայլացանկ (`../../game/verification/zone-control/publish/98625bf163738ec82b25c409935d0f8d0dfc64a7ec83ebaae126000e77c14b81.json`) · Տեսախցիկներ, վիճակներ և կադրերի հեշեր (`../../game/verification/zone-control/product/zone-art/98625bf16373/frames.json`)։

| Աշխարհ և կենտրոն | Cyan-ի մեկնարկ | Amber-ի մեկնարկ | Մոտեցման օրինակ |
| --- | --- | --- | --- |
| Opal Viaduct (0,0) | 20 մ, հարավ (`../../game/verification/zone-control/product/zone-art/98625bf16373/opal-viaduct-cyan-spawn.png`) | 20 մ, հյուսիս (`../../game/verification/zone-control/product/zone-art/98625bf16373/opal-viaduct-amber-spawn.png`) | Cyan-ի շեղանկյուն (`../../game/verification/zone-control/product/zone-art/98625bf16373/opal-viaduct-approach-cyan.png`) |
| Cinder Library (−6,4) | 20 մ, հարավ (`../../game/verification/zone-control/product/zone-art/98625bf16373/cinder-library-cyan-spawn.png`) | 22 մ, արևելյան բակ (`../../game/verification/zone-control/product/zone-art/98625bf16373/cinder-library-amber-spawn.png`) | Վիճարկման խաչ (`../../game/verification/zone-control/product/zone-art/98625bf16373/cinder-library-approach-contested.png`) |

**Իրական խաղարկում։** Gameplay QA-ն նույն 54859/PID 16888 թեկնածուով երկու սովորական խաղացող միացրեց յուրաքանչյուր աշխարհի սենյակին։ Opal-ում Amber խաղացողի էկրանին երևում են գոտու Cyan շեղանկյունը և «Cyan controls the zone» հուշումը՝ 1–0 հաշվով։ Cinder-ում Cyan խաղացողի էկրանին երևում են Amber եռանկյունը և «Amber controls the zone» հուշումը՝ 0–1 հաշվով։ Վերահաշվարկված PNG հեշերն են համապատասխանաբար `fd84f19905448632a5b443c3bdc55bce9dadb3fea76cbe70878dbffded8501a2` և `6f14a3df01fbfc8f77ebb919df2f713568e53cf06c619ab3204588ede2e01fcc`։ Q38-OPAL · B-ի խաղային կադր (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-opal-2/04-single-owner-B.png`) · Q38-CINDER · A-ի խաղային կադր (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-cinder-1/04-single-owner-A.png`) · QA-38-ի մատյան (`../../game/qa/evidence/QA-38/Q38-ZONE-01/observations.json`)։

Cinder-ի կենտրոնում B-ի դիտակետից «Series wins» տողը մասամբ ծածկում է մոտակա խաչի ստորին մասը։ Նույն պահին «Zone contested» հուշումն ու երկու թիմերի ներկաների թիվը ընթեռնելի են։ Կենտրոնի իրական կադր (`../../game/qa/evidence/QA-38/Q38-ZONE-01/q38-cinder-1/06-contested-B.png`)։

<a id="ops-30"></a>

## OPS-30 · Տեղական թեկնածու

**Փաթեթի անկախ ընդունում։** 05:51:59.305 UTC-ին Ops Lead-ը `54859/zone01`-ում ստուգել է 458/458 ZIP անդամը, 169/169 ստատիկ HTTP ֆայլն ու լոբբին, բեռնված `9e5d1744…` DLL-ն ու `/health`-ի `ok` պատասխանը։ OPS-30-ի ընդունման ստացական (`../../game/verification/zone-control/ops/ops-acceptance.json`)։

Պաշտոնական `54859`-ում Q38-OPAL-ի A/B էջերը ստացել են `welcome` համապատասխանաբար 05:52:34.818 և 05:52:36.084 UTC-ին, Q38-CINDER-ինը՝ 05:52:58.363 և 05:52:59.805 UTC-ին։ Բոլոր QA դիտարկիչները փակվել են 05:53:37.162 UTC-ին։ 05:55:23.339 UTC-ի հետստուգմամբ նախորդ `54858` ցուցադրման PID `38780`-ը, գործընթացի մեկնարկի ժամը և 166/166 HTTP ուղիների հեշերը համընկել են ելակետին, `/health`-ը վերադարձրել է `ok`։ Սենյակների մուտքերն ու փակումը (`../../game/verification/zone-control/ops/ops-acceptance.json`) · 54858-ի հետստուգում (`../../game/verification/zone-control/ops/expansion-after-q38.json`)։ Վիճարկման պահին հին «Zone held · Cyan +1» հաղորդման հեռացումը ստուգվում է `54860`-ում՝ [QA-39-ի վերջնական հանձնումով](lobby-entry.md)։

**QA-38-ի մեկնարկը տրված է։** Zone-ի պաշտոնական խաղը (տեղական փորձի հասցե) պատրաստ էր 05:51:27.465 UTC-ին՝ `zone01`, PID `16888`, `/health` HTTP `200/ok`։ Փաթեթի payload-ը `98625bf163738ec82b25c409935d0f8d0dfc64a7ec83ebaae126000e77c14b81` է, ZIP-ի SHA-256-ը՝ `353c09690b870c493fd13d30a933c6b4a096a5bc427143ff1be483be37e337d1`, DLL-ինը՝ `9e5d1744…`։ Գործարկման հրամանը՝ `.\game\ops\candidate.ps1 -Release .\game\verification\zone-control\ops\release.json`։ Gameplay QA-ն այս նույն տարբերակով երկու սովորական էջից ստուգում է Q38-OPAL-ի վիճարկումը, հաղթանակի պատճառը և Replay-ը, ապա Q38-CINDER-ը։ Ops-ի հանձնում (`../../game/verification/zone-control/ops/handoff.json`)։

**Dev Lead-ի սառեցված տարբերակ։** `98625bf163738ec82b25c409935d0f8d0dfc64a7ec83ebaae126000e77c14b81` փաթեթում կան 458/458 ֆայլերը, վերջնական գոտու նշանը, մեկնարկի և վիճարկման հուշումները, արդյունքի բացատրությունն ու կազմի հաշվիչի ուղղումը։ Dev Lead-ի Release build-ը ավարտվել է առանց սխալների և զգուշացումների, dotnet test՝ exit 0։ PM-01-ը վերահաշվել է փաթեթի DLL-ի `9e5d1744…` և նշանի `8b14de04…` հեշերը։ Ֆայլացանկ (`../../game/verification/zone-control/publish/98625bf163738ec82b25c409935d0f8d0dfc64a7ec83ebaae126000e77c14b81.json`) · Աղբյուրների համեմատություն (`../../game/verification/zone-control/dev/98625bf163738ec82b25c409935d0f8d0dfc64a7ec83ebaae126000e77c14b81/source-comparison.json`)։

Միջանկյալ `54859/zone01` գործարկումը պատրաստ է եղել 05:48:51.524 UTC-ին՝ PID `33528`, payload `4af74dd7…`։ Այս փաթեթով պաշտոնական QA խաղարկում չի անցկացվել։ Փաթեթի չափումների պահին սպասվում էր վերջնական JavaScript-ը։ Միջանկյալ թեկնածուի ֆայլացանկ (`../../game/verification/zone-control/publish/4af74dd7a5a2d4c229ee2fb386708e9d7eae01d1f657d90192a5f4fd04cc2b9e.json`)։

**Առաջին խաղարկելի Dev տարբերակ։** 5219/PID 26928, payload `c410e92b8d16922f84e7bc5317005d72e1bf0197ae4a88fb4ad0e8141ffdfa36`, DLL `de6a9e95951eef67abaecfcfefc1a9208c18bbd0fc4229e863234de72a01dab7`։ Մատուցված 169/169 ստատիկ ֆայլերի հեշերը համընկան։ Կատալոգում 10 աշխարհ կա, երկու նոր աշխարհների `/api/arena`-ում՝ հաստատված կենտրոններն ու 3 մ շառավիղը։ 05:47:02.461 UTC-ին PM-01-ը ստացել է health 200։ QA Lead-ը ստացել է երկու էջով առաջին Dev փորձի հանձնարարությունը։ Բացել Dev խաղը (տեղական փորձի հասցե) · Հեշեր և մատուցման ստացական (`../../game/verification/zone-control/dev/c410e92b8d16922f84e7bc5317005d72e1bf0197ae4a88fb4ad0e8141ffdfa36/http-5219.json`)։

OPS-30-ի կատարողը Cloud-ն է, ընդունողը՝ Ops Lead, համակարգողը՝ PM 03։ Պաշտոնական թեկնածուն աշխատում է առանձին QA պահոցով։ Ops-ի ընդունում (`../../game/verification/zone-control/ops/ops-acceptance.json`)։

## Խաղի ընթացքում հայտնաբերված բարելավում

**Կազմի հաշվիչի պիտակն ու թիվը միասին պահել։** Product Lead-ն ընտրել է այս մեկ հաջորդ բարելավումը։ 2026-12-11 05:43:05.844 UTC-ի Q38-BASE R1 կադրում 1280×850 պատուհանի Help-ի կողքին «Active 2 · Reserved»-ից հետո «0»-ն անցել է առանձին տող։ Պատասխանատուներն են PM-01, Dev Lead → Web/ZONE-ENTRY-F01, QA Lead → Gameplay QA։ Ընդունումը՝ նույն լայնքի 2 ակտիվ/0 պահված և 1 ակտիվ/1 պահված կազմերում «Active» ու «Reserved» պիտակներն իրենց թվերի հետ են, ամբողջ կազմն ընթեռնելի է և Help-ը հասանելի է։ Պաշտոնական Zone խաղում հանդիպած վիճակի կադրը կցվում է նույն մատյանից։ Ելակետային կադր (`../../game/qa/evidence/QA-38/Q38-ZONE-01/baseline-54858/03-playing-A.png`) · Կադրի UTC և հեշ (`../../game/qa/evidence/QA-38/Q38-ZONE-01/observations.json`)։

<a id="py-lobby-01"></a>

Նոր լոբբիի առանձին փաթեթավորման համար ամրագրված հասցեն 54860 (տեղական փորձի հասցե) է։ Կատարող՝ Cloud, ընդունող՝ Ops Lead։ OPS-31-ի տոմս (`operations.md`)։

**PY-LOBBY-01 · ընդունված։** Product Lead-ն ընդունել է լոբբին 2026-12-11 05:58:59.177 UTC-ին։ Երկու չափերի առաջ/հետո կադրերը, իրական միացումները և QA-39-ի ստորագրված որոշումը [լոբբիի կանոնական քարտում են](lobby-entry.md#product-acceptance)։
