# PY-PRACTICE-ENTRY-01 · Բոտով մարզման մեկնարկ սպասման էկրանից

<a id="product-acceptance"></a>

**Product Lead-ն ընդունել է տեղական խաղը 2026-12-11 06:11:55.557 UTC-ին։** Բացել խաղը (տեղական փորձի հասցե)։ Zone Control 1v1 սենյակի սպասման քարտում վարողը սեղմում է «Practice with a bot» կամ կոճակին անցնում Tab-ով ու սեղմում Enter։ Մեկ հրամանից ավելանում է մեկ բոտ ու սկսվում մեկ R1։ Իրական մրցակցի ավելի շուտ միանալու դեպքում խաղում են երկու մարդ։ PID 31780, փաթեթ `e33fba4f…`, ZIP `6f9f1a81…`, DLL `de283902…`։ Սպասման էկրան (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/official/Q41-PRAC-MOUSE/host-waiting.png`) · Մեկնարկ (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/official/Q41-PRAC-MOUSE/host-playing.png`) · QA-41-ի որոշում (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/qa-lead-acceptance.json`) · Ops-ի ստացական (`../../game/verification/practice-entry/ops/ops-acceptance.json`)։

Ելակետը՝ 54861, Q40-BOT-OPAL։ 1280×850 էկրանին սպասող խաղացողը տեսնում էր սենյակի կոդով ընկերոջը հրավիրելու հուշումը։ Բոտ ավելացնելու հրամանը հայտնաբերվում էր Help-ում։ Ելակետային կադր (`../../game/qa/evidence/QA-40/Q40-ZONE-BOT-01/official-54861/Q40-BOT-OPAL-1/00-welcome.png`) · Ձեռնարկ (`../../game/qa/evidence/QA-40/Q40-ZONE-BOT-01/official-54861/Q40-BOT-OPAL-1/01-help.png`) · [PM հերթ](../README.md#local-game-queue)։

| Պատասխանատվություն | Հանձնում |
| --- | --- |
| PM-01 → Product Lead | Ընտրված աշխատանքի ծավալը, իրական փորձերը և վերջնական որոշումը կապել նույն քարտին։ |
| PRACTICE-ENTRY-F01 · Web → Dev Lead | Սպասման քարտի կոճակը ցույց տալ մենակ սպասող Zone Control 1v1 սենյակի վարողին, երբ հակառակորդի տեղն ազատ է և պահված տեղ չկա։ Օգտագործել սերվերի գործող բոտ ավելացնելու հրամանը։ |
| UX/UI 07 → Product Lead | Կոճակի անունը, ստեղնաշարով հասանելիությունն ու ֆոկուսը համադրել սպասման և խաղի վիճակների հետ։ |
| QA-41/Q41-PRACTICE-ENTRY-01 · QA → QA Lead | Մեկ վարող։ Q41-PRAC-MOUSE՝ սեղմում ու կրկնություն, Q41-PRACTICE-KEY՝ Tab/Enter, Q41-PRAC-HUMAN՝ մարդու մուտք։ Մատյանը՝ `game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/observations.json`։ |
| [OPS-33](#ops-33) · Cloud → Ops Lead | Պաշտոնական `54862/practice01` գործարկումը հանձնվել է QA-41-ին՝ PID `31780`, payload `e33fba4f…`։ Dev՝ `5222`։ |

## Dev-ի առաջին հանձնումը

Web/PRACTICE-ENTRY-F01-ի առաջին խաղարկելի տարբերակը (տեղական փորձի հասցե) QA-ն ստացել է 2026-12-11 06:08:15 UTC-ին։ PID 26168։ `index.html`-ում ավելացել է սպասման քարտի կոճակը, իսկ `client.js`-ը կիրառում է սենյակի գործող `bot add 1` հրամանը։ Ակտիվացումը սպասում է սերվերի որոշմանն ու կազմին։ Սերվերի DLL-ը `de283902…` է։ Release build՝ 0 սխալ, 0 զգուշացում։ `dotnet test`՝ ելք 0։ Փաթեթի 461 ֆայլի ու 170 ստատիկ HTTP պատասխանի հեշերը ստուգվել են։ Փոփոխված երկու աղբյուրների հեշեր (`../../game/verification/practice-entry/dev/e33fba4f47d1367d8f1bd265fb8c6693c0607195219c7520967039726a94309e/source-comparison.json`) · Փաթեթի ֆայլացանկ (`../../game/verification/practice-entry/publish/e33fba4f47d1367d8f1bd265fb8c6693c0607195219c7520967039726a94309e.json`) · Առաջին մատուցման ստացական (`../../game/verification/practice-entry/dev/e33fba4f47d1367d8f1bd265fb8c6693c0607195219c7520967039726a94309e/http-5222.json`)։

## Ընդունման խաղարկում

**QA-41-ն ընդունվել է 2026-12-11 06:11:42.492 UTC-ին։** 54862/PID 31780 խաղում 1.6 մվ անց երկրորդ սեղմմանը կոճակը դեռ սպասում էր հաստատման։ Սերվերն ընդունեց մեկ հրաման, ավելացրեց մեկ բոտ և սկսեց մեկ ռաունդ։ Tab/Enter-ն ունեցավ նույն արդյունքը։ Երբ մրցակիցն առաջինը միացավ, նույն R1-ում խաղացին երկու մարդ։ Կոճակը թաքնված էր նաև հակառակորդի պահված տեղի, Classic-ի և Zone 2v2-ի դեպքում։ QA Lead-ը ստուգել է հինգ պաշտոնական սենյակների 12/12 կադրերը։ Ստորագրություն՝ 9db41390… (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/qa-lead-acceptance.json`) · Մկնիկի փորձ (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/official/Q41-PRAC-MOUSE/observations.json`) · Ստեղնաշար (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/official/Q41-PRACTICE-KEY/observations.json`) · Իրական մրցակից (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/official/Q41-PRAC-HUMAN/observations.json`)։

54862-ի լրացուցիչ երկու այցով Classic 1v1-ի և Zone Control 2v2-ի սպասման քարտերում մարզման կոճակը թաքնված էր։ Այս երկու կադրերով UX/UI 07-ը համադրել է ութ այցի բոլոր 22 բնօրինակ PNG-ների հեշերն ու 1280×850 չափը։ QA-41-ի այցերի արդյունքներ (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/observations.json`)։

**UX/UI 07-ի տեսողական ընդունում։** Dev 5222-ի և պաշտոնական 54862-ի նույն `e33fba4f…` փաթեթում ստուգվեցին վեց այցի 20 բնօրինակ 1280×850 կադրերի չափերն ու հեշերը։ 54862-ում կոճակի սահմաններն էին x=843.81–1184.81, y=464.16–513.16։ Կոճակի անունը կարդացվում էր ամբողջությամբ, իսկ կիսվելու հուշումն ու Help-ը հասանելի էին։ 06:10:37.490 UTC-ին մեկ Tab-ից հետո ֆոկուսի եզրը կոճակի շուրջն էր։ Enter-ից հետո հաստատվեց մեկ `bot add 1`, խաղարկվեց մեկ մարդ և մեկ բոտ պարունակող R1, և 06:10:37.894-ին ֆոկուսը խաղադաշտինն էր։ Արագ կրկնասեղմման պահին կոճակը պահեց ֆոկուսը, ցուցադրեց «Adding a practice bot…» և ուղարկեց մեկ հրաման։ Իրական հակառակորդի՝ շուտ միանալու փորձն ավարտվեց երկու մարդ/զրո բոտ կազմով։ Ելակետ (`../../game/qa/evidence/QA-40/Q40-ZONE-BOT-01/official-54861/Q40-BOT-OPAL-1/00-welcome.png`) · Dev-ի սպասում (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/dev/Q41-PRAC-MOUSE/host-waiting.png`) · Պաշտոնական սպասում և ֆոկուս (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/official/Q41-PRACTICE-KEY/host-keyboard-focus.png`) · Նույն խաղացողի R1 (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/official/Q41-PRACTICE-KEY/host-playing.png`) · Երկու իրական խաղացող (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/official/Q41-PRAC-HUMAN/host-human-first.png`)։

**UX/UI 07-ի հանձնումը Web-ին։** Սպասման քարտում, Cyan-ի և Amber-ի կազմերի տակ տեղադրել «Practice with a bot» անվամբ սովորական կոճակ՝ քարտի ներքին լայնքով և մոտ 44 px բարձրությամբ։ Վերնագրից մեկ Tab-ով այն հասանելի է։ Հարցումն ուղարկելիս պահպանել ֆոկուսը, ժամանակավորապես անգործուն դարձնել կրկնակի ակտիվացումը և հայտարարել «Adding a practice bot…»։ Սերվերի հաստատած ռաունդի մեկնարկին սպասման քարտից ֆոկուսը վերադարձնել խաղադաշտին։ Եթե հրամանը մերժվել է, իսկ տեղը դեռ ազատ է, բացատրել պատճառը և կրկին հասանելի դարձնել կոճակը։

1. Նոր սենյակի վարողը սովորական Join-ից հետո տեսնում է «Practice with a bot» և ընկերոջը կոդը փոխանցելու տարբերակը։ Help-ի console-ը հասանելի է։
2. Մեկ սեղմումով կամ կոճակին ֆոկուս տված Enter-ով ուղարկվում է մեկ գործողություն։ Մինչ սերվերի պատասխանը կրկնասեղմումը երկրորդ բոտ չի ավելացնում։ Հաստատված կազմը մեկ մարդ և մեկ հակառակորդ բոտ է, սկսվում է մեկ R1։
3. Երբ իրական մրցակիցն առաջինն է զբաղեցնում ազատ տեղը, սերվերի կազմը մնում է երկու մարդ։ Երկու էջում նույն ռաունդն է, բոտերի թիվը՝ զրո։

Առաջին խաղարկելի Dev տարբերակը (տեղական փորձի հասցե) ստուգվել է 06:08:15 UTC-ին՝ PID 26168, փաթեթ `e33fba4f…`, DLL `de283902…` և 170 համընկնող ստատիկ ֆայլ։ QA-ի առաջին չափումը նույն 1280×850 սպասման քարտն է և կոճակից իրական R1-ի անցումը։ Dev-ի HTTP ստացական (`../../game/verification/practice-entry/dev/e33fba4f47d1367d8f1bd265fb8c6693c0607195219c7520967039726a94309e/http-5222.json`) · QA-41-ի մատյան (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/observations.json`)։


**Առաջին Dev խաղարկումը։** 5222-ի Q41-PRAC-MOUSE սենյակում սպասող վարողի երկրորդ սեղմումը հասավ մինչև առաջինի հաստատումը։ Ուղարկվեց մեկ հրաման, ստացվեց մեկ սերվերային հաստատում, և սկսվեց մեկ R1՝ մեկ մարդ ու մեկ բոտ կազմով։ Փորձը փակվեց 06:09:25.849 UTC-ին։ Սպասման քարտ՝ 1280×850 (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/dev/Q41-PRAC-MOUSE/host-waiting.png`) · Մեկնարկած խաղ (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/dev/Q41-PRAC-MOUSE/host-playing.png`) · Գործողություն և հաստատում (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/dev/Q41-PRAC-MOUSE/observations.json`)։

<a id="ops-33"></a>

## OPS-33 · Մարզման կոճակի տեղական փաթեթավորում

**OPS-33-ի տեխնիկական հանձնումն ավարտված է։** Միակ կատարողը Cloud-ն է, ընդունողը՝ Ops Lead, համակարգողը՝ PM 03։ 06:06:40.245 UTC-ին Ops Lead-ը ստուգել է, որ `54862`-ում TCP ունկնդիր չկա և պորտը հատկացրել է `practice01`-ին։ Մարզման կոճակի ընդունման հասցեն 54862 (տեղական փորձի հասցե) է, Dev-ի պորտը՝ `5222`։ Համեմատության հիմքը 54861-ի սառեցված խաղն է (տեղական փորձի հասցե)։ 06:06:32.071 UTC-ի ստուգմամբ՝ PID `35612`, payload `00ddb9c7…`, 171/171 համընկնող HTTP հեշ, `/health`՝ `ok`։ Ելակետային չափում (`../../game/verification/practice-entry/ops/zonebot-ops-before.json`)։

**Պաշտոնական գործարկում։** 54862/practice01 (տեղական փորձի հասցե) ծառայությունը սկսել է աշխատել 06:10:05.106 UTC-ին և պատրաստ էր 06:10:05.747 UTC-ին՝ PID `31780`, `/health` HTTP `200/ok`, առանձին `practice01/data/inventory.sqlite` պահոց։ Ստուգվել են 461/461 ZIP անդամ և 171/171 HTTP ուղի։ Payload՝ `e33fba4f47d1367d8f1bd265fb8c6693c0607195219c7520967039726a94309e`, ZIP-ի SHA-256՝ `6f9f1a814a5bff6dd5c97823b403aedf4e22862d9699a201350d1c4ad83d7461`, DLL՝ `de283902…`։ Արմատից փորձված հրամանը՝ `.\game\ops\candidate.ps1 -Release .\game\verification\practice-entry\ops\release.json`։ Cloud-ի հանձնում (`../../game/verification/practice-entry/ops/handoff.json`) · Ops-ի ստուգում (`../../game/verification/practice-entry/ops/ops-acceptance.json`)։

QA-41-ի վերջին սենյակը փակվել է 06:11:04.261 UTC-ին։ QA Lead-ն ընդունել է պաշտոնական արդյունքը 06:11:42.492 UTC-ին, իսկ Ops Lead-ը համադրել է հինգ սենյակների 5/5 մատյաններն ու 12/12 կադրերի հեշերը։ QA Lead-ի ստացական (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/qa-lead-acceptance.json`)։

06:11:59.810 UTC-ին համեմատության `54861` ցուցադրման PID `35612`-ը, գործընթացի մեկնարկն ու 171/171 HTTP հեշերը համընկել են ելակետին, `/health`-ը վերադարձրել է `ok`։ 06:12:13.855 UTC-ին `54862/PID 31780`-ը նույնպես պատասխանել է HTTP `200/ok`։ 54861-ի հետստուգում (`../../game/verification/practice-entry/ops/zonebot-ops-after-qa41.json`) · OPS-33-ի վերջնական ստացական (`../../game/verification/practice-entry/ops/ops-acceptance.json`)։
