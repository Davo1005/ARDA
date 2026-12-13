# Prism Yard · Մշակման թիմի փոխանցում

<a id="dec11-dev-team"></a>

## Դեկտեմբերի 11-ի ժողովի համար

Դրությունը՝ 07:58 UTC։ Web-ի վերջին ուղղումն ընդունվել է։ Այս պահին 12 մշակողներից որևէ մեկին հաջորդ տեղական տոմս չի նշանակվել։

| Մշակող | Վերջին ընդունված աշխատանք և ստուգում | Հաջորդ նշանակված գործ |
| --- | --- | --- |
| API | ADMIN-B01 / SEC-28 (`../../game/verification/full-game/moderation/revocation-self-review-7806398f.json`) · Իրավունքը հանելուց հետո նախկին մոդերատորը վերադարձել է խաղացողի դերով։ Նշանակված անկախ վերանայողն ավարտել է գործը։ | Նոր տոմս նշանակված չէ։ |
| Backend 02 | ZONE-WORLD-B02 (`../../game/verification/zone-control/world-geometry-b02.json`) · Opal-ի ու Cinder-ի գոտիները ունեն 3 մ շառավիղ։ 32 մեկնակետերը դրսում են, չորս մուտքերն անցանելի են։ | Նոր տոմս նշանակված չէ։ |
| Backend 03 | ZONE-ROOM-B03 (`../../game/verification/zone-control/room-b03.json`) · Սենյակի ռեժիմը պահպանվել է մուտքի, վերադարձի և նոր ռաունդի ժամանակ։ Zone-ի 10–0 ավարտին հաջորդել է 0–0 մեկնարկ։ | Նոր տոմս նշանակված չէ։ |
| Backend 04 | ZBOT-CHECK-B04 (`../../game/verification/zone-bot/server-contract.json`) · Սերվերի 5/5 փորձն անցել է՝ Opal-ի և Cinder-ի երկու թիմերի բոտերի ուղիները և Classic-ի հսկիչը։ | Նոր տոմս նշանակված չէ։ |
| Backend 05 | EXP-MODEL-B05 (`../../game/qa/QA-37-result.md`) · Երկու դիտողը նույն խաղացողին տեսել է Wayfinder կերպարով նաև վերադարձից հետո։ | Նոր տոմս նշանակված չէ։ |
| Backend 06 | EXP-GEAR-GUIDE-B06 (`../../game/verification/exp-gear-guide/b06/csharp-review.json`) · Ստուգվել են 300 մվ և 6 վ դադարները, հասանելի թիրախի պայմանը և Aegis-ի վահանի գործարկումը թռիչքից հետո։ | Նոր տոմս նշանակված չէ։ |
| Web | REPLAY-ENTER-F01 (`../../game/qa/QA-55-result.md`) · 54876-ում «Use device»-ի վրա պահած Enter-ի վեց հին կրկնությունները և բացթողումը պահպանել են 0–10 արդյունքը։ Նոր Enter-ը սկսել է մեկ երկրորդ ռաունդ։ | Նոր տոմս նշանակված չէ։ |
| Frontend 02 | RETURN-F02 (`../../game/verification/ban-return/frontend/qa44-confirmation.json`) · Արգելքի պահին գործը բացվել է առանց նոր խաղային կապի։ Ժամանակավոր խզումից մեկ Return-ը վերականգնել է նույն նստատեղը։ | Նոր տոմս նշանակված չէ։ |
| Frontend 03 | EXP-AVATAR-F03 (`../../game/verification/full-game/exp-avatar-f03/qa37-wayfinder.json`) · Wayfinder-ը երևացել է լոբբիում և մյուս խաղացողի էկրանին։ Gleam-ի նույն գործողությունը երևացել է երկու դիտակետից։ | Նոր տոմս նշանակված չէ։ |
| Frontend 04 | ADMIN-F04 (`../../game/qa/evidence/QA-36/Q36-FINAL-01/observations.json`) · Դիտորդը զբաղեցրել է զրո խաղային տեղ և գործի նշանակումից հետո տեսել է նույն ռաունդի ազդանշանը։ | Նոր տոմս նշանակված չէ։ |
| Frontend 05 | EXP-AUDIO-F05 (`../../game/qa/evidence/QA-37/Q37-EXPANSION-01/qa-lead-acceptance.json`) · Չորս էջերը նվագարկել են հանդերձանքի երեք հաստատված ձայները։ Team Beacon-ը լսել են երկու թիմակիցները։ | Նոր տոմս նշանակված չէ։ |
| Frontend 06 | ZONE-HUD-F06 / PY-ZONE-GUIDE-01 (`../../game/qa/evidence/QA-42/Q42-ZONE-GUIDE-01/qa-lead-acceptance.json`) · Նույն միավորի պահին գոտու ներսի տերը ստացել է պահելու, դրսի հակառակորդը՝ նրա միավորները կանգնեցնելու հուշում։ | Նոր տոմս նշանակված չէ։ |

Արտաքին հրապարակումը ղեկավարության առանձին որոշմանն է սպասում։ [WEB-REL-01](web-release.md)։

Կրճատման պահին գործում էին 5 backend և 5 frontend մասնագետ։ Պահուստ անցած 10 մասնագետների չատերը, պրոֆիլները և հանձնված ֆայլերը պահպանված են։ Dev Lead-ը կարդացել է բոլոր 20 անձնական հաստատումները գործող չատերում։ Հիմնադրի որոշում · [Տեխնիկական ընդունում](development.md)

## Դեկտեմբերի 10-ի համալրում

Backend 06 և Frontend 06 հաստատել են վերադարձը և հանձնել PY-GEAR-B06 ու PY-GEAR-F06 արդյունքները։ Այժմ զարգացման թիմում գործում են 6 backend ու 6 frontend մասնագետ։ 07–10 չատերը երկու ուղղություններում շարունակում են մնալ պահուստում։ Նախորդ կրճատման հաստատումներն ու հեղինակների պատմությունը ստորև են։ [Նոր տոմսեր և ընդունում](loadout.md)

## Ակտիվ կատարողներ

| Կատարող և հաստատում | Հաստատած տոմսեր և գործող PM | Շարունակման պատասխանատվություն |
| --- | --- | --- |
| API · հաստատել է | PY-DEV-B01 (`../../game/PrismYard.Server/Program.cs`) · PM 02 | Սերվերի միջուկ, SEC-01։ Հանրային տեղակայումից առաջ՝ չափել հրամանների հաճախականությունը և ստուգել սահմանաչափը։ |
| Backend 02 · հաստատել է | PY-DEV-B02 (`../../game/checks/development/backend/B02.cs`) · PM 02<br>PY-DEV-B10 (`../../game/checks/development/backend/B10.cs`) · PM 04 | Առողջություն, քարտեզի պայմանագիր և ժամկետի ավարտ։ |
| Backend 03 · հաստատել է | PY-DEV-B03 (`../../game/checks/development/backend/B03.cs`) · PM 02<br>PY-DEV-B08 (`../../game/checks/development/backend/B08.cs`) · PM 04 | Երկու սենյակների մեկուսացում և ավարտված ռաունդի վերախաղարկում։ |
| Backend 04 · հաստատել է | PY-DEV-B04 (`../../game/checks/development/backend/B04.cs`) · PM 02<br>PY-DEV-B07 (`../../game/checks/development/backend/B07.cs`) · PM 03<br>PY-DEV-B09 (`../../game/checks/development/backend/B09.cs`) · PM 04 | Շարժում, միավորի համընկնում և անջատումից հետո կազմ։ |
| Backend 05 · հաստատել է | PY-DEV-B05 (`../../game/checks/development/backend/B05.cs`) · PM 03<br>PY-DEV-B06 (`../../game/checks/development/backend/B06.cs`) · PM 03 | Արենայի եզրի և քարտեզի խոչընդոտի բախումներ։ |
| Web · հաստատել է | PY-DEV-F01 (`../../game/PrismYard.Server/wwwroot/index.html`) · PM 05 | Խաղային UI և նյութերի ծագում։ PY-UX-P1-01-ի ուղղումները վարում է PM-ը։ |
| Frontend 02 · հաստատել է | PY-DEV-F02 (`../../game/checks/development/frontend/F02.mjs`) · PM 05<br>PY-DEV-F07 (`../../game/checks/development/frontend/F07.mjs`) · PM 05<br>PY-DEV-F09 (`../../game/checks/development/frontend/F09.mjs`) · PM 05 | Մուտքի ձև, երկու էկրանի հաշիվ և desktop HUD։ |
| Frontend 03 · հաստատել է | PY-DEV-F03 (`../../game/checks/development/frontend/F03.mjs`) · PM 05<br>PY-DEV-F10 (`../../game/checks/development/frontend/F10.mjs`) · PM 05 | Սենյակների սպասում, կապի կորուստ և նույն սենյակ վերամիացում։ |
| Frontend 04 · հաստատել է | PY-DEV-F04 (`../../game/checks/development/frontend/F04.mjs`) · PM 05<br>PY-DEV-F08 (`../../game/checks/development/frontend/F08.mjs`) · PM 05 | Շարժման ստեղների կանգ և ռաունդի վերախաղարկում։ |
| Frontend 05 · հաստատել է | PY-DEV-F05 (`../../game/checks/development/frontend/F05.mjs`) · PM 05<br>PY-DEV-F06 (`../../game/checks/development/frontend/F06.mjs`) · PM 05 | Դիտման ուղղություն, թիմերի գույներ և հակառակորդի պատկերում։ |

## Պահուստի հաստատումներ

| Սկզբնական հեղինակ և դադարեցման հաստատում | Պահպանված արդյունք | Ստացողի հաստատում |
| --- | --- | --- |
| Backend 06 · հաստատել է պահուստն ու աշխատանքի դադարեցումը | PY-DEV-B06 (`../../game/checks/development/backend/B06.cs`) | Backend 05 · ստանձնել է |
| Backend 07 · հաստատել է պահուստն ու աշխատանքի դադարեցումը | PY-DEV-B07 (`../../game/checks/development/backend/B07.cs`) | Backend 04 · ստանձնել է |
| Backend 08 · հաստատել է պահուստն ու աշխատանքի դադարեցումը | PY-DEV-B08 (`../../game/checks/development/backend/B08.cs`) | Backend 03 · ստանձնել է |
| Backend 09 · հաստատել է պահուստն ու աշխատանքի դադարեցումը | PY-DEV-B09 (`../../game/checks/development/backend/B09.cs`) | Backend 04 · ստանձնել է |
| Backend 10 · հաստատել է պահուստն ու աշխատանքի դադարեցումը | PY-DEV-B10 (`../../game/checks/development/backend/B10.cs`) | Backend 02 · ստանձնել է |
| Frontend 06 · հաստատել է պահուստն ու աշխատանքի դադարեցումը | PY-DEV-F06 (`../../game/checks/development/frontend/F06.mjs`) | Frontend 05 · ստանձնել է |
| Frontend 07 · հաստատել է պահուստն ու աշխատանքի դադարեցումը | PY-DEV-F07 (`../../game/checks/development/frontend/F07.mjs`) | Frontend 02 · ստանձնել է |
| Frontend 08 · հաստատել է պահուստն ու աշխատանքի դադարեցումը | PY-DEV-F08 (`../../game/checks/development/frontend/F08.mjs`) | Frontend 04 · ստանձնել է |
| Frontend 09 · հաստատել է պահուստն ու աշխատանքի դադարեցումը | PY-DEV-F09 (`../../game/checks/development/frontend/F09.mjs`) | Frontend 02 · ստանձնել է |
| Frontend 10 · հաստատել է պահուստն ու աշխատանքի դադարեցումը | PY-DEV-F10 (`../../game/checks/development/frontend/F10.mjs`) | Frontend 03 · ստանձնել է |

Բոլոր փոխանցումների ընդունող լիդը Dev Lead-ն է։ Նախկին PM 06-ի և PM 07-ի frontend տոմսերի ընթացիկ պատասխանատուն PM 05-ն է։ Սկզբնական PM-ի գրառումներն ու առաջին գործարկումների արդյունքները պահպանված են [տոմսերի մատյանում](development.md)։

Տեղական ցուցադրման B01–B10 և F01–F10 տոմսերն ընդունվել են։ Dev Lead-ն ընդունել է նաև Web-ի PY-UX-P1-01 շտկումները։ Հանրային թողարկման հերթում բաց է PY-DEV-RATE-01-ը՝ միակ կատարող API, գործող PM 02։ API-ն հաստատել է ստանձնումը։ Առաջին քայլը սովորական խաղի ընթացքում մեկ կապի հրամանների հաճախականությունն ու կարճատև պոռթկումները չափելն է։ [PM 02-ի գրառում](pm/PM-02.md)
