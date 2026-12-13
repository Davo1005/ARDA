# PY-INVITE-CREATE-01 · Հրավերով սենյակ ստեղծելու գործողություն

<a id="product-acceptance"></a>

## Product Lead-ի ընդունում

Product Lead-ն ընդունեց տեղական խաղը 2026-12-11 07:31:51.146 UTC-ին։ Պաշտոնական հասցեն 54873 (տեղական փորձի հասցե) է, PID `3276`, փաթեթ `67862a494a2e1fd59d5f7f412736c33798494515111bc8e6743aa0e9a4c99292`, ZIP `e754178c…`։ QA Lead-ը 07:31:14.120 UTC-ին ընդունեց 19/19 պայման և 12/12 բնօրինակ կադր։ QA-52-ի ստացականի SHA-256-ը `6ad6122be359975986b9d503e07fbe1de65a61e1ec99465606b8b5896311f078` է։ QA-ի որոշում (`../../game/qa/evidence/QA-52/Q52-INVITE-CREATE-01/qa-lead-acceptance.json`) · [OPS-44](#ops-44)։

Վերջին խաղացողի ելքից հետո արդեն բաց հրավերը ցույց տվեց «Create room»։ Մեկ Enter-ով այցելուն դարձավ նոր Classic / Prism Yard / 1v1 սենյակի վարող։ Հին հղումը նորից բացած այցելուն մեկ սեղմումով ստեղծեց իր ընտրած Zone Control / Cinder Library / 2v2 սենյակը։ Գործող Harbor սենյակում «Join room»-ը այցելուին միացրեց հյուրի դերով։ Երեք դեպքում էլ մինչև գործողությունը խաղային կապերի թիվը 0 էր, հետո ստացվեց մեկ կապ և մեկ `welcome`։ Բաց հրավերի փոփոխություն (`../../game/qa/evidence/QA-52/Q52-INVITE-CREATE-01/official/Q52-OLD-INVITE/visitor-same-page-room-gone.png`) · Նոր վարող (`../../game/qa/evidence/QA-52/Q52-INVITE-CREATE-01/official/Q52-OLD-INVITE/fresh-create-from-fresh-invite-role.png`) · Հյուրի մուտք (`../../game/qa/evidence/QA-52/Q52-INVITE-CREATE-01/official/Q52-LIVE-INVITE/visitor-join-live-role.png`)։

## Dev Lead-ի ստուգում

5233-ի և 54873-ի ստուգված փաթեթը `67862a494a2e1fd59d5f7f412736c33798494515111bc8e6743aa0e9a4c99292` է։ 54872-ի հիմքից փոխվել են `client.js` և `index.html` ֆայլերը։ C# DLL-ը նույնն է՝ `59740f27…`։ Release հավաքումն անցել է 0 սխալով և 0 զգուշացմամբ, `dotnet test`-ը՝ ելքի 0 կոդով։ Ֆայլերի համեմատություն (`../../game/verification/invite-create/dev/67862a494a2e1fd59d5f7f412736c33798494515111bc8e6743aa0e9a4c99292/source-comparison.json`) · 54873-ի HTTP ստուգում (`../../game/verification/invite-create/dev/67862a494a2e1fd59d5f7f412736c33798494515111bc8e6743aa0e9a4c99292/http-54873.json`)։

Նույն բաց հրավերի երեք պատասխանի հետ կոճակը հերթով ցույց տվեց «Create room», «Join room» և «Create room»։ Մինչև սեղմումը խաղային կապերի թիվը զրո էր։ Enter-ով այցելուն դարձավ նույն կոդի վարող՝ իր էկրանին ընտրված Cinder Library, Zone Control և 2v2 կարգավորումներով։ Հաջորդ այցելուն մեկ սեղմումով միացավ որպես հյուր։ Web-ի իրական երկու էջերի փորձ (`../../game/verification/invite-create/frontend/WIC-327BA1/observations.json`)։

Առաջին խաղարկելի տարբերակը՝ 5233 (տեղական փորձի հասցե), PID 47020, փաթեթ `67862a49…`։ Սերվերի DLL-ը 54872-ի նույն `59740f27…` տարբերակն է։ Dev ֆայլացանկ (`../../game/verification/invite-create/publish/67862a494a2e1fd59d5f7f412736c33798494515111bc8e6743aa0e9a4c99292.json`)։

<a id="ops-44"></a>

## OPS-44 · Տեղական գործարկում և QA-52-ի հանձնում

**OPS-44 և QA-52 ընդունված են։** `54873`-ի պաշտոնական փորձում, երբ վերջին վարողը դուրս եկավ, այցելուի արդեն բաց հրավերի կոճակը «Join room»-ից փոխվեց «Create room»-ի։ Մեկ `Enter`-ով այցելուն նույն կոդով ստեղծեց Classic սենյակ և դարձավ վարող։ Հին հրավերի նոր այցի ժամանակ մեկ սեղմումը ստեղծեց էկրանին ընտրված Cinder Library / Zone Control / 2v2 սենյակը։ Գործող սենյակի հրավերում մեկ «Join room»-ով այցելուն միացավ որպես հյուր, իսկ նախկին վարողը պահպանեց իր դերը։ Երեք դեպքերում էլ մինչև ձեռքով գործողությունը խաղային կապ ու `welcome` չկար, գործողությունից հետո գրանցվեց մեկ կապ և մեկ `welcome`։ Վերջին էջը փակվեց 07:30:14.450 UTC-ին։ QA Lead-ը 07:31:14.120 UTC-ին հաստատեց 19/19 պայման և 12/12 կադր։ QA Lead-ի որոշում (`../../game/qa/evidence/QA-52/Q52-INVITE-CREATE-01/qa-lead-acceptance.json`)։

PM 03-ի վերահաշված ստորագրության SHA-256-ը համընկավ Ops-ի ստացականին (`6ad6122b…`)։ 07:31:34.800 UTC-ին `54872`-ը պահպանել էր PID `41728`-ն ու 171/171 HTTP հեշերը, իսկ 07:31:39.662 UTC-ին `54873`-ի `/health`-ը վերադարձրեց HTTP 200 և `ok`՝ PID `3276`։ OPS-44-ի վերջնական ստացական (`../../game/verification/invite-create/ops/ops-acceptance.json`) · 54872-ի հետստուգում (`../../game/verification/invite-create/ops/predecessor-after-qa.json`)։

**QA-52-ի պաշտոնական մեկնարկը տրված է։** 54873/invitecreate01 (տեղական փորձի հասցե) պատրաստ էր 07:28:53.730 UTC-ին՝ PID `3276`։ Ops Lead-ը 07:29:14.115 UTC-ին հաստատել է ZIP-ի 461/461 ֆայլերի և 171/171 HTTP պատասխանների հեշերը՝ ներառյալ լոբբին։ Payload-ի SHA-256-ն է `67862a494a2e1fd59d5f7f412736c33798494515111bc8e6743aa0e9a4c99292`, ZIP-ինը՝ `e754178c55d3ecf9c7ecca6003e45354315f8578a6a054e41bb6ea59a26c3e0d`։ 07:29:27.728 UTC-ին PM 03-ը ստուգեց `/health` (`ok`), լոբբիի `/` էջը և մատուցված `client.js`-ը (`5487bfe5…`)․ երկուսի հեշերն էլ համընկան manifest-ին։ Գործարկման հանձնում (`../../game/verification/invite-create/ops/handoff.json`) · OPS-44-ի ստացական (`../../game/verification/invite-create/ops/ops-acceptance.json`)։

Ops Lead-ը `54873/invitecreate01`-ը հատկացրել է Cloud-ին։ Միակ կատարողը Cloud-ն է, ընդունողը՝ Ops Lead, համակարգողը՝ PM 03։ `54873` պորտն ազատ էր Ops Lead-ի 07:24:27.459 UTC և PM 03-ի 07:24:53.727 UTC ստուգումների պահին։ 07:25:02.909 UTC-ին փորձնական SQLite պահոցում կար 0 աղյուսակ, ամբողջականության ստուգումը՝ `ok`։ Պատրաստման ստացական (`../../game/verification/invite-create/ops/preparation.json`)։

07:24:27.830 UTC-ին `54872` ելակետի PID-ը `41728` էր, համընկել են բոլոր 171 HTTP հեշերը։ Ելակետի payload-ի SHA-256-ն է `1893a61d7f3f8672c81277808751fcfdf4323106de7e0cf991aed8aecf74815b`, ZIP-ինը՝ `7dae0f530358c0ead27a989b696a02ed2380a3a640ec1ff455c9850233e32ea5`։ Ելակետային չափում (`../../game/verification/invite-create/ops/predecessor-before.json`) · Ընդունված փաթեթ (`../../game/verification/device-ready/ops/release.json`)։

Արմատից փորձված հրամանը՝ `.\game\ops\candidate.ps1 -Release .\game\verification\invite-create\ops\release.json`։ QA-ն ստացել է `Q52-OLD-INVITE` և `Q52-LIVE-INVITE` սենյակների պաշտոնական մեկնարկը՝ `5233`-ի Dev էջերը փակելուց հետո։ Փաթեթի ամրագրում (`../../game/verification/invite-create/ops/release.json`) · QA-52-ի քարտ (`../../game/qa/QA-52-result.md`)։

## Խաղացողի քայլն ու ընդունումը

**Հանձնում։** INVITE-CREATE-F01/Web-ն իրականացնում է շտկումը՝ Dev Lead-ի ընդունմամբ։ QA-52/Q52-INVITE-CREATE-01-ի միակ վարողը QA-ն է, ընդունողը՝ QA Lead։ Երկու սենյակներն են `Q52-OLD-INVITE` և `Q52-LIVE-INVITE`։ Հում մատյանի ուղին՝ `game/qa/evidence/QA-52/Q52-INVITE-CREATE-01/observations.json`։ Նախատեսված պորտեր՝ Dev 5233, Ops 54873։ QA-52-ի քարտ (`../../game/qa/QA-52-result.md`)։

**Ընտրված է QA-51-ի ընդունումից հետո։** Հիմքը՝ 54872/PID 41728/`1893a61d…`։ Աշխատանքը վերաբերում է LOBBY-ENTRY-F01-ի գործող լոբբիի ձևին։ [Գործող մուտքի քարտ](lobby-entry.md#old-invite) · [Ընդունված հիմք](device-ready.md#product-acceptance) · [PM հերթ](../README.md#local-game-queue)։

| Սկզբնական քայլ · 54869 | Ինչ տեսավ հրավեր ստացողը |
| --- | --- |
| Վերջին խաղացողների ելքից հետո բացել `OLD8-9F6EFDB9` հրավերը | Սենյակի ստուգման `exists:false` պատասխանից հետո կոճակը դեռ «Join room» էր։ Անվան մուտքից և մեկ սեղմումից այցելուն ստեղծեց նույն կոդով նոր սենյակ ու ստացավ վարողի դեր։ Մինչև սեղմում (`../../game/verification/invite-preview/pm08/OLD8-9F6EFDB9/visitor-invite-before-name.png`) · Նոր վարող (`../../game/verification/invite-preview/pm08/OLD8-9F6EFDB9/visitor-host-role.png`) · Մատյան (`../../game/verification/invite-preview/pm08/OLD8-9F6EFDB9/observations.json`)։ |
| Բացել `LIVE8-3B56156A` հրավերը, ապա ստեղծողը սեղմում է Leave | Առաջին ստուգմամբ գործող սենյակի կոճակը «Join room» էր։ Նույն բաց էջում սենյակի բացակայությունը հաստատող հաջորդ պատասխանից հետո գործողության անունը կրկին «Join room» էր։ Մինչև ելք (`../../game/verification/invite-preview/pm08/LIVE8-3B56156A/visitor-while-creator-here.png`) · Ելքից հետո (`../../game/verification/invite-preview/pm08/LIVE8-3B56156A/visitor-after-creator-left.png`) · Մատյան (`../../game/verification/invite-preview/pm08/LIVE8-3B56156A/observations.json`)։ |

Առաջին Dev և պաշտոնական խաղարկումները ներառում են երկու քայլերը։ Գործող սենյակի դեպքում գործողությունը հայտնում է միանալը։ Եթե նույն կոդի համար հաստատված պատասխանը `exists:false` է, գործողությունը հասկանալի է դարձնում, որ ձեռքով սեղմելը ստեղծելու է նոր սենյակ։ QA-ն կապում է նույն կոդի պատասխանը, գործողության մատուցված անունը, ֆոկուսը և խաղացողի հաջորդ իրական դերը։ Մինչև խաղացողի գործողությունը նոր խաղային կապ՝ 0։
