# ARDA-ի առաջին վեբ մուտքն ու հին հաշվի վերադարձը

ARDA-WEB-01-ի ու ARDA-WEB-02-ի խաղացողի փորձը վարում է QA-ն։ Հաշվի պայմանագիրը հաստատել է PM 02-ը, արդյունքն ընդունում է QA Lead-ը։ [Product-ի քարտ](../../tasks/engineering/arda-web.md)

| Ստուգում | Սպասվող արդյունք | Դիտարկում |
|---|---|---|
| Մինչփոփոխության վերնագիր | Առաջին ARDA տարբերակի վերնագիրն ու առաջին տեսանելի էջը նշում են ARDA անունը։ | 54893-ի ընդունված փաթեթի վեբ վերնագիրը «Prism Yard — Pulse Arena» էր։ Նոր անվան ստուգումն այստեղ կարմիր է։ Բնօրինակ կադր (`evidence/ARDA-WEB-01/identity/source-before.png`) |
| Հին հաշվով մուտք և գույք | Նոր cookie-ով սովորական մուտքը վերադարձնում է նույն հաստատված պրոֆիլը, խանութի սեփական հաշիվը, գույքի առարկան, դրա ձեռքբերման ստացականն ու ընտրված բնիկը։ Նույն նիստից խաղացողը կարող է մտնել verified սենյակ։ | 54893-ի նախապատրաստման առաջին այցի նոր հաստատված հաշվում կար 0 կրեդիտ։ Tide-ի գինը 180 էր։ Այդ այցին գնում տեղի չունեցավ։ Առաջին այց (`evidence/ARDA-WEB-01/identity/source-setup-attempt.json`) |
| Պատճենման հենակետ | Հին հաշվի սեփական գույքն ընտրված է մինչև պատճենումը։ | 54893/PID 29784-ում տեղական անվճար checkout-ը տվեց 300 փորձնական կրեդիտ։ Հաշիվը գնեց մեկ Tide 180 կրեդիտով և ընտրեց այն երկրորդ բնիկում։ Նորից մուտք գործելուց հետո մնացորդը 120 էր, գույքի յոթ համեմատություններն անցան։ Cloud-ի ընդունած այցը փակվեց 16:16:45.540 UTC-ին։ Գույքի հենակետ (`evidence/ARDA-WEB-01/identity/source-resume.json`) |
| Դուրս գալ և վերադառնալ | Նոր նիստում նույն մարդը տեսնում է նույն գույքը։ | Sign out 204՝ 16:17:30.592 UTC, նոր Sign in 200՝ 16:17:34.784 UTC։ Նույն սեփականատերը, իրի նույն օրինակը, ձեռքբերման ստացականը, երկրորդ բնիկն ու 120 կրեդիտը պահպանվեցին։ Փակում՝ 16:19:02.633 UTC, բաց էջ՝ 0։ Վերամուտքի ստուգում (`evidence/ARDA-WEB-01/identity/source-inventory.json`) |
| Dev-ի անվանում | Առաջին հրապարակված վեբ էջը ցույց է տալիս ARDA անունը։ | Frontend-ի 5245/PID 47428 այցին 16:18:58.298 UTC-ին վերնագիրը «ARDA — Room lobby» էր, տեսանելի անունը՝ «ARDA», մինչև Join խաղային կապ՝ 0։ Dev-ի ստացական (`../../game/verification/arda-web/frontend/name-only/first-arda-5245.json`) · Dev-ի կադր (`../../game/verification/arda-web/frontend/name-only/first-arda-5245.png`) |

## Պաշտոնական ARDA տարբերակը

QA Lead-ն ընդունեց ARDA-WEB-01 և ARDA-WEB-02 տոմսերը՝ 8/8։ 54895/PID 36632-ի առաջին կադրում՝ 16:22:20.834 UTC, ձախ վերևում երևում էր «ARDA», ձևի վերնագիրը «Room lobby» էր, իսկ դիտարկիչի վերնագիրը՝ «ARDA — Room lobby»։ Թարմ էջի HTTP 200 պատասխանի SHA-256-ը համընկավ Ops-ի փաթեթի `index.html`-ին։ Փաթեթ՝ `2476bf4d…`, ZIP՝ `f6fbf15e…`։ Պաշտոնական կադր (`evidence/ARDA-WEB-01/identity/first-arda.png`) · Ops-ի ստացական (`../verification/arda-web/ops/ready.json`) · QA Lead-ի ընդունում (`evidence/ARDA-WEB-01/identity/qa-lead-verification-2476bf4d4c58.json`)

54893-ի պատճենումից հետո խաղացողը 54895-ում բացեց նոր դիտարկիչի նիստ և 16:22:23.467 UTC-ին մուտք գործեց իր հին հաշվով։ Խանութում մնաց մեկ Tide, նույն առարկայի ID-ն, տերը և ձեռքբերման ստացականը։ Ընտրված էր երկրորդ բնիկը, դրամապանակում կար 120 փորձնական կրեդիտ։ Նույն նիստում ARDA-ID-QA-ի մեկ միացումից սերվերը տվեց verified welcome և ցույց տվեց խաղացողին կազմում։ Փակում՝ 16:23:32.027 UTC։ Պաշտոնական այց (`evidence/ARDA-WEB-01/identity/after.json`) · Ապանձնավորված համադրում (`evidence/ARDA-WEB-01/identity/observations.json`)

Cinder-ի լրացուցիչ ստուգման ժամանակ նույն հաշիվը ստացավ verified welcome՝ 16:24:39.526 UTC-ին, `ARDA-ID-CINDER` սենյակում։ Սերվերի աշխարհը `cinder-library` էր, կար մեկ խաղային կապ և նույն պրոֆիլը առաջին կազմում։ Վերջին էջը փակվեց 16:25:18.483 UTC-ին։ Cinder-ի մուտք (`evidence/ARDA-WEB-01/identity/after-cinder.json`)

## Կրկնելու հրամանները

Գործարկել նախագծի արմատից՝ QA-ի տեղական փորձնական պրոֆիլով։ `source` ռեժիմը պատրաստում է մինչփոփոխության հաշիվը, `source-resume`-ը շարունակում է նույն սեփական հաշվով, իսկ `after`-ը ստուգում է հենց Ops-ի մատուցած պատճենը։ Յուրաքանչյուր գործարկման ստացականն արձանագրում է origin-ը, PID-ը, փաթեթը և փակման UTC-ն։ Համեմատության մասնավոր տվյալները պաշտպանված են Windows CurrentUser-ով։

```powershell
node game/qa/evidence/ARDA-WEB-01/identity/identity.cjs source game/verification/cinder-bindery/ops/ops-acceptance.json
node game/qa/evidence/ARDA-WEB-01/identity/identity.cjs source-resume game/verification/cinder-bindery/ops/ops-acceptance.json
node game/qa/evidence/ARDA-WEB-01/identity/identity.cjs source-inventory game/verification/cinder-bindery/ops/ops-acceptance.json
node game/qa/evidence/ARDA-WEB-01/identity/identity.cjs after game/verification/arda-web/ops/ready.json
node game/qa/evidence/ARDA-WEB-01/identity/identity.cjs after-cinder game/verification/arda-web/ops/ready.json
```

## Հյուրի հրավերը՝ 5247 և 5248

| Մուտքի եղանակ | Մինչ Play | Explore, վերադարձ և սերվերի պատասխան |
| --- | --- | --- |
| **5247** · պատճենված հղում · Q-INV-MXJ7H7GV | Հյուրի 1280×720 էջում կազմաձևումը փակ էր։ Ձախում երևում էր «Harbor», աջում՝ «Gun Game · 3v3 · 6 players»։ | Առաջին Explore-ը բացեց Harbor-ը։ Վերադարձի ֆոկուսը Explore-ի վրա էր։ Երկու welcome-ում էլ կար `harbor/gun-game/3/web`։ Փակում՝ 16:34:23.321 UTC։ Կադր (`evidence/ARDA-WEB-01/lobby/dev-5247/03-guest-collapsed-settings.png`) · Արձանագրություն (`evidence/ARDA-WEB-01/lobby/dev-5247/observations.json`) |
| **5248** · ձեռքով մուտքագրված կոդ · Q-INV-MXJ7JTHR | Հյուրը բացեց սովորական էջը և ընտրեց Cinder Library/1v1։ Կոդի մուտքից հետո երևաց «Relay Run · 2v2 · 4 players», հրավերի քարտում՝ «Opal Viaduct»։ | Առաջին Explore-ը բացեց Opal Viaduct-ը։ Exit-ը վերադարձրեց Explore-ի ֆոկուսը։ Մինչ Play՝ 0 խաղային կապ։ Երկու welcome-ում էլ կար `opal-viaduct/relay-run/2/web`։ Փակում՝ 16:36:12.004 UTC։ Առաջին Explore (`evidence/ARDA-WEB-01/lobby/manual-code-5248/02-guest-first-explore.png`) · Արձանագրություն (`evidence/ARDA-WEB-01/lobby/manual-code-5248/observations.json`) |

5247-ի առաջին գրանցիչում երեք սպասում կապվել էր թաքնված ստեղծման դաշտերին կամ աշխարհի անվանը հենց Explore կոճակի վրա։ Բնօրինակ կադրերում հյուրի նախադիտման քարտը և հրավերի տողը ցույց էին տալիս ճիշտ աշխարհն ու թիմաչափը։ Վերանայված 13/13 արդյունքը համադրված է նույն խաղարկման սերվերային պատասխաններին։ Սկզբնական հաշվարկ (`evidence/ARDA-WEB-01/lobby/dev-5247/initial-recorder.json`)

## 54896-ի պաշտոնական խաղարկումներ

Ops-ը 54896/ardaweb02-ը գործարկեց 16:38:56.902 UTC-ին՝ PID 2712, փաթեթ `d617b18d…`, ZIP `67b3a8a3…`։ QA-ի երկու առանձին փորձերի լոբբիի HTTP պատասխանների հեշերը համընկան մատուցված փաթեթին։ Ops READY (`../verification/arda-web/ops/54896/ready.json`)

**Վերադարձող հաշիվ՝ 12/12։** Սովորական մուտքը վերադարձավ 200-ով՝ 16:40:12.572 UTC-ին։ 54895-ի ընդունված այցից պահպանվել էին նույն հաստատված պրոֆիլը, նույն սեփական առարկան և դրա ձեռքբերման ստացականը։ Խանութում երկրորդ բնիկն ընտրելիս երևաց Tide-ը, մնացորդը՝ 120 կրեդիտ։ Նույն նիստի միակ խաղային կապը 16:40:20.608 UTC-ին ստացավ verified welcome՝ `ARDA-ID-CINDER`, `cinder-library`։ Սերվերի առաջին կազմում նույն խաղացողն էր։ Փակում՝ 16:40:32.309 UTC, բաց էջ՝ 0։ Հաշվի արձանագրություն (`evidence/ARDA-WEB-01/identity/official-54896/observations.json`) · Տեսանելի մնացորդ (`evidence/ARDA-WEB-01/identity/official-54896/wallet.png`)

**Ձեռքով կոդ՝ 13/13։** `Q-INV-MXJ7NRHT` սենյակի հյուրը սկսել էր Cinder Library/1v1-ից։ Կոդի մուտքից հետո հրավերի վրա կարդացվում էր «Relay Run · 2v2 · 4 players», իսկ քարտն ու առաջին Explore-ը ցույց տվեցին Opal Viaduct-ը։ Exit-ը ֆոկուսը վերադարձրեց Explore-ին։ Մինչ Play՝ 0 խաղային կապ։ Երկուսն էլ ստացան մեկական welcome՝ նույն աշխարհով, ռեժիմով և թիմի չափով։ Հյուրին հասած welcome՝ 16:39:17.358 UTC։ Երկու խաղացողով 2v2 սենյակը սպասում էր մյուս երկուսին։ Վերահաշվվել են 6/6 կադրերը։ Փակում՝ 16:39:27.485 UTC։ Հրավերի արձանագրություն (`evidence/ARDA-WEB-01/lobby/manual-code-54896/observations.json`) · Առաջին Explore (`evidence/ARDA-WEB-01/lobby/manual-code-54896/02-guest-first-explore.png`)

```powershell
node game/qa/evidence/ARDA-WEB-01/identity/identity.cjs official-54896 game/verification/arda-web/ops/54896/ready.json
node game/qa/evidence/ARDA-WEB-01/lobby/check-invited-world.cjs game/verification/arda-web/ops/54896/ready.json manual-code-54896
```

5246-ի ranked մատյանից հաշվվել է 10 տարբեր հաստատված պրոֆիլ՝ 5 Cyan և 5 Amber։ 54896-ի սկզբնական պատճենը ranked փորձնական հաշիվներից տեղափոխել էր 0-ը։ Տասը տեղական գրանցումը և 5v5 խաղը վարում է Auto-ն։ Նախապատրաստման ստացական (`evidence/ARDA-WEB-01/identity/official-54896/preparation.json`)

**Մեկ խաղացողի Ranked հերթ՝ 8/8։** 54896/PID 2712-ում վերադարձող հաստատված հաշիվը ընտրեց «Ranked 5v5»՝ սենյակի կոդը դատարկ։ Ընտրության կադրում երևացին «5v5 · 10 players» և «Your web rating · 1000»։ Մեկ Play-ից հետո՝ մեկ `/ws/queue/join` կապ և մեկ welcome՝ 16:44:13.492 UTC։ Սերվերը հաստատեց `mode=ranked`, `platform=web`, `teamSize=5`, `rankedStatus=waiting`։ Էկրանին կար «Waiting for players» և «1/10 players», նույն հաստատված խաղացողը՝ Cyan-ում։ «Leave room»-ից կապը փակվեց 16:44:14.059 UTC-ին, լոբբին վերադարձավ 16:44:14.068 UTC-ին, վերջին էջը փակվեց 16:44:17.537 UTC-ին։ Ընտրության կադր (`evidence/ARDA-WEB-01/ranked/official-54896/browser-queue/01-ranked-selected.png`) · Հերթի կադր (`evidence/ARDA-WEB-01/ranked/official-54896/browser-queue/02-ranked-queue.png`) · Ապանձնավորված արձանագրություն (`evidence/ARDA-WEB-01/ranked/official-54896/browser-queue/observations.json`)

## Battle Pass · ARDA-PASS-01

PM 07-ի և Product-ի ընդունված կանոնով նույն վեբ հաշվին ավելանում է 25 XP յուրաքանչյուր եզակի ավարտված վեբ մատչի `matchId`-ով։ Միջանկյալ ռաունդը տալիս է 0 XP։ Երեք մատչից՝ 75 XP և փակ պարգև, չորսից՝ 100 XP, առաջին մակարդակ ու մեկ անվճար ձեռքով Claim՝ Ember-ի համար։ Կրկնվող մատչը կամ Claim-ը և վերամուտքը պետք է պահպանեն մեկ պարգևային itemId-ն, նախորդ գույքն ու դրամապանակը։ Խաղային UI-ի աղբյուրը վարում է Multiplayer QA-ն, քանակական C# ստուգումը՝ Auto-ն։ Սերվերային ստուգման ընթացիկ մատյան (`evidence/ARDA-WEB-01/pass/observations.json`)

Մինչփոփոխության 54893-ում `ArdaPassSession`-ը ստացավ HTTP 404՝ սպասված 401-ի փոխարեն։ 16:20:04.651 UTC-ին մեկուսացված C# և SQLite ստուգումը՝ `dotnet BackendChecks.dll ArdaPassSettlement`, ավարտվեց 0 կոդով։ QA-ն համադրեց հում մատյանն ու դրա SHA-256-ը։ Չորս տարբեր ավարտված մատչերի կրկնումներից հետո կար 25, 50, 75 և 100 XP։ Առաջին երեքում Claim-ը փակ էր։ Չորրորդից հետո վերադարձվեց մեկ Ember ու մեկ ստացական, և վերաբացված պահոցը պահպանեց նույն առարկան ու ստացականը։ Նախկին առարկան և 880 կրեդիտը պահպանվեցին, վճարման պատվեր՝ 0։ C# ստուգիչ (`../checks/development/backend/ArdaPass.cs`) · Գործարկման մատյան (`evidence/ARDA-WEB-01/pass/service-fixture.log`)

Multiplayer QA-ի 5246 Dev այցից QA-ն անկախ համադրեց նույն պրոֆիլով վերամուտքը, մեկ անվճար Ember-ի առարկան և ստացականը։ Սկզբում կար 0 իր և 0 կրեդիտ։ Նոր մուտքից հետո կար մեկ Ember և նույն 0 կրեդիտը։ 75 XP-ի կադրում Claim-ը փակ էր։ 100 XP-ի գրանցված պահին սերվերն արդեն թույլ էր տալիս Claim, իսկ էջի չափված կոճակը դեռ անգործուն էր։ Հետագա Claim-ը ստացավ 200։ Այդ այցի տեսանելի շեմի ստուգումը մնաց բաց, ընդհանուր՝ 5/6։ Պաշտոնական Battle Pass-ի խաղարկումը վարում է Multiplayer QA-ն։ 5246-ի չափում (`evidence/ARDA-WEB-01/pass/web/2026-12-11T16-36-48-736Z/observations.json`) · Խաղային այցերի ցանկ (`evidence/ARDA-WEB-01/pass/web/observations.json`)
