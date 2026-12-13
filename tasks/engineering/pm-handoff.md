# Prism Yard-ի գործող PM-ները

Գործող են ութ PM՝ հիմնական PM-ը և PM 02–08-ը։ PM 09 և PM 10-ը պահուստում են։ Ընկերության ընդհանուր կազմը՝ 57 գործող և 12 պահուստային դեր։ Հին տեխնիկական տոմսերը շարունակում է ընդունել տվյալ տոմսի լիդը։ CTO-ի որոշում · [Ընդհանուր խաղարկվող արդյունքն ու բոլոր դերերի հերթը](series/mechanics-queue.md)։

| Գործող PM | Պատասխանատվություն | Չատ |
| --- | --- | --- |
| PM | Ընդհանուր ընդունում, կերպարների UX, ընկերության գործող տոմսեր | PM |
| PM 02 | Գործող backend տոմսեր, խաղացողի վիճակ | PM 02 |
| PM 03 | Գործող QA/Ops տոմսեր և նախկինում փոխանցված B05–07 | PM 03 |
| PM 04 | Գործող Data/Sec տոմսեր և նախկինում փոխանցված B08–10 | PM 04 |
| PM 05 | Գործող frontend տոմսեր և մեխանիկների պատկերման ինտեգրում | PM 05 |
| PM 06 | Երկու նոր խաղարկելի աշխարհ և ընտրած աշխարհի ցուցադրում | PM 06 |
| PM 07 | Ընտրելի խաղացողի մոդել, սեփական նախադիտում և հեռավոր խաղացողի տեսք | PM 07 |
| PM 08 | 1v1, 2v2, 3v3 սենյակներ և ստեղծողի ընտրության ժառանգում | PM 08 |

PM 06/07/08-ի նոր երեք հանձնարարությունները հաստատվել են անհատապես՝ 3/3։ Առաջին գործերն ու կատարողների ստացումները՝ [աշխարհներ](series/worlds-pm.md), [ընտրելի կերպարներ](series/models-pm.md), [ճկուն սենյակներ](series/rooms-pm.md)։

## Նախորդ 5/5 փոխանցման պատմություն

**5 գործող PM-ից 5-ը հաստատել են ընդունումը, իսկ պահուստ անցած 5-ից 5-ը՝ հանձնումն ու կանգը։** Հինգ UX/UI մասնագետները շարունակում են աշխատել հիմնական PM-ի հետ։ Հաստատումը վերաբերում է աշխատանքի ստանձնմանը։ Տեխնիկական ընդունման որոշումը նշված է յուրաքանչյուր տոմսի մոտ։ CTO-ի գործող կազմ (`active-roster.md`) · Հիմնադրի որոշում

| Անձնական հաստատում | Կարգավիճակ | Ընդունած կամ փոխանցած պատասխանատվություն |
| --- | --- | --- |
| PM | Գործող · հաստատված | UX-01–05, PY-ACC-01, PY-UX-P1-01, ընկերության ու առևտրային տոմսեր |
| PM 02 | Գործող · հաստատված | B01–04 և API-ի մատյանների շտկում |
| PM 03 | Գործող · հաստատված | B05–07, QA, Ops |
| PM 04 | Գործող · հաստատված | B08–10, Data, Sec |
| PM 05 | Գործող · հաստատված | F01–10 |
| PM 06 | Պահուստ · փոխանցումը հաստատված | F05–07 → PM 05 |
| PM 07 | Պահուստ · փոխանցումը հաստատված | F08–10 → PM 05 |
| PM 08 | Պահուստ · փոխանցումը հաստատված | QA և Ops → PM 03 |
| PM 09 | Պահուստ · փոխանցումը հաստատված | Data և Sec → PM 04 |
| PM 10 | Պահուստ · փոխանցումը հաստատված | UX-02–05 և PY-UX-P1-01 → PM |

## Զարգացման 20 տոմսեր

Գործող կատարողն այն մասնագետն է, որին Dev Lead-ը հանձնել է շարունակությունը։ Հին թեստի կամ կոդի հեղինակը պահպանված է առանձին սյունակում։ Բոլոր զույգերը համադրված են [Dev Lead-ի փոխանցման հետ](dev-handoff.md)։ Վերջին տեխնիկական որոշումը պահվում է [Dev Lead-ի մատյանում](development.md)։

| ID | Գործող PM | Գործող կատարող | Սկզբնական հեղինակ | Ընդունող | Արդյունք | Վիճակ և հաջորդ ստուգում |
| --- | --- | --- | --- | --- | --- | --- |
| PY-DEV-B01 | PM 02 | API | API | Dev Lead | Program.cs (`../../game/PrismYard.Server/Program.cs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-B02 | PM 02 | Backend 02 | Backend 02 | Dev Lead | B02.cs (`../../game/checks/development/backend/B02.cs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-B03 | PM 02 | Backend 03 | Backend 03 | Dev Lead | B03.cs (`../../game/checks/development/backend/B03.cs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-B04 | PM 02 | Backend 04 | Backend 04 | Dev Lead | B04.cs (`../../game/checks/development/backend/B04.cs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-B05 | PM 03 | Backend 05 | Backend 05 | Dev Lead | B05.cs (`../../game/checks/development/backend/B05.cs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-B06 | PM 03 | Backend 05 | Backend 06 | Dev Lead | B06.cs (`../../game/checks/development/backend/B06.cs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-B07 | PM 03 | Backend 04 | Backend 07 | Dev Lead | B07.cs (`../../game/checks/development/backend/B07.cs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-B08 | PM 04 | Backend 03 | Backend 08 | Dev Lead | B08.cs (`../../game/checks/development/backend/B08.cs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-B09 | PM 04 | Backend 04 | Backend 09 | Dev Lead | B09.cs (`../../game/checks/development/backend/B09.cs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-B10 | PM 04 | Backend 02 | Backend 10 | Dev Lead | B10.cs (`../../game/checks/development/backend/B10.cs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-F01 | PM 05 | Web | Web | Dev Lead | index.html (`../../game/PrismYard.Server/wwwroot/index.html`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-F02 | PM 05 | Frontend 02 | Frontend 02 | Dev Lead | F02.mjs (`../../game/checks/development/frontend/F02.mjs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-F03 | PM 05 | Frontend 03 | Frontend 03 | Dev Lead | F03.mjs (`../../game/checks/development/frontend/F03.mjs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-F04 | PM 05 | Frontend 04 | Frontend 04 | Dev Lead | F04.mjs (`../../game/checks/development/frontend/F04.mjs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-F05 | PM 05 | Frontend 05 | Frontend 05 | Dev Lead | F05.mjs (`../../game/checks/development/frontend/F05.mjs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-F06 | PM 05 | Frontend 05 | Frontend 06 | Dev Lead | F06.mjs (`../../game/checks/development/frontend/F06.mjs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-F07 | PM 05 | Frontend 02 | Frontend 07 | Dev Lead | F07.mjs (`../../game/checks/development/frontend/F07.mjs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-F08 | PM 05 | Frontend 04 | Frontend 08 | Dev Lead | F08.mjs (`../../game/checks/development/frontend/F08.mjs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-F09 | PM 05 | Frontend 02 | Frontend 09 | Dev Lead | F09.mjs (`../../game/checks/development/frontend/F09.mjs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |
| PY-DEV-F10 | PM 05 | Frontend 03 | Frontend 10 | Dev Lead | F10.mjs (`../../game/checks/development/frontend/F10.mjs`) | Ընդունված է ըստ Dev Lead-ի գրառման։ |

## Խաղ, UX, QA, Ops, Data և Sec

| Տոմս | Գործող PM | Միակ կատարող | Ընդունող | Արդյունք և շարունակման քայլ |
| --- | --- | --- | --- | --- |
| PY-ACC-01 | PM | PM | Product Lead | [Վեց քայլի փաստացի ընդունում](pm/PM-01.md)՝ ընդունված է նշված տարբերակների համար։ |
| UX-01 | PM | UX | Product Lead | [Մուտք և ազատված տեղում կրկնամուտք](ux/UX-01.md)։ Նյութն ընդունված է։ Հետագա տեխնիկական ստուգումները՝ [Product Lead-ի որոշմամբ](product-lead.md)։ |
| UX-02 | PM | UX/UI 02 | Product Lead | [HUD, երկու կողմի հաշիվ և ժամանակ](ux/UX-02.md)։ Նյութն ընդունված է։ Հետագա տեխնիկական ստուգումները՝ [Product Lead-ի որոշմամբ](product-lead.md)։ |
| UX-03 | PM | UX/UI 03 | Product Lead | [Ստեղնաշար, մկնիկ, Tab և Escape](ux/UX-03.md)։ Նյութն ընդունված է։ Հետագա տեխնիկական ստուգումները՝ [Product Lead-ի որոշմամբ](product-lead.md)։ |
| UX-04 | PM | UX/UI 04 | Product Lead | [Վրիպում, հաստատված դիպչում և մեկ միավոր](ux/UX-04.md)։ Դիզայնն ընդունված է։ Երկու հաճախորդներում ստուգվել են 0–0 վրիպումը և 1–0 դիպչումը։ |
| UX-05 | PM | UX/UI 05 | Product Lead | [Ռաունդի ավարտ, կապի կորուստ և վերադարձ](ux/UX-05.md)։ Նյութն ընդունված է։ Հետագա տեխնիկական ստուգումները՝ [Product Lead-ի որոշմամբ](product-lead.md)։ |
| PY-UX-JOIN-01 | PM | Web | Dev Lead | [UX-ի փաստացի կրկնափորձ](ux/UX-01.md)։ 80b6e530… տարբերակում կրկնակի Enter-ը բացեց մեկ կապ։ Միացման պահին ֆոկուսն անցավ BODY, իսկ երկու էկրանին մեկնարկի հաղորդումը տեսանելի չէր։ Web-ին փոխանցվել է շտկումը Dev Lead-ի միջոցով։ Հաջորդ ստուգումը նույն երեք քայլերն են նոր տարբերակով։ |
| PY-UX-P1-01 | PM | Web | Dev Lead | [Գործող պահանջ և սկզբնական PM 10-ի ապացույց](pm/PM-10.md)։ Վերջնական Edge փորձով (`../../game/verification/development/ux-p1.json`) Tab-ը ազատեց մկնիկը, վերամիացումից առաջ ցուցանակը դարձավ Server online, միայնակ վերախաղում ֆոկուսը տեսանելի Leave կոճակին էր։ Dev Lead-ն ընդունել է տեղական տարբերակի համար։ [Որոշում](development.md)։ |
| QA-01 | PM 03 | QA | QA Lead | Երկու դիտարկիչի ընդունում (`../../game/qa/acceptance.md`)։ Ընդունված է։ |
| QA-02 | PM 03 | Auto | QA Lead | Ութ ռեգրեսիոն ստուգում (`../../game/qa/QA-02-result.md`)։ Ընդունված է։ |
| OPS-01 | PM 03 | Cloud | Ops Lead | Գործարկման և վերականգնման արձանագրություն (`operations.md`)։ Ընդունված է։ |
| OPS-02 | PM 03 | SRE | Ops Lead | Ծառայության պատրաստության արձանագրություն (`operations.md`)։ Ընդունված է։ |
| OPS-03 | PM 03 | Ops Lead | CTO | Տեղական ցուցադրումն ու build-ի նույնացուցիչը (`operations.md`)։ CTO-ն ընդունել է։ |
| DATA-01 | PM 04 | DE | Data Lead | C# ստուգիչի արդյունք (`../../game/verification/data/de/README.md`)։ Ընդունված է։ |
| DATA-02 | PM 04 | BI | Data Lead | Երկու դիտարկիչի 3–1 արդյունք (`../../game/verification/data/bi/live-round.json`)։ Ընդունված է։ |
| SEC-01 | PM 04 | AppSec | Sec Lead | Սերվերի վերահսկողության ստուգում (`security.md`)։ Ընդունված է տեղական ցուցադրման համար։ |
| SEC-02 | PM 04 | IAM | Sec Lead | Սենյակների մեկուսացում (`../../game/verification/security/room-isolation.md`)։ Ընդունված է տեղական ցուցադրման համար։ |
| SEC-03 | PM 04 | AppSec | Sec Lead | Անկախ ստուգում (`security.md`)։ Sec Lead-ն ընդունել ու փակել է ստուգված տեղական Release հավաքման համար։ HTTP 101/400 և փորձի արժեքների 0 համընկնում։ |
| SEC-03-ի API շտկում | PM 02 | API | Dev Lead | [Առանձին զարգացման աշխատանք](pm/PM-02.md)։ Ընդունված ու մերժված միացումներից հետո 36 տողում համընկնումների թիվը 0 է։ Dev Lead-ը ստուգել է շտկումը, իսկ Ops Lead-ը նույն վարքը հաստատել է թարմացված տեղական ցուցադրման համար։ |
| PY-DEV-RATE-01 | PM 02 | API | Dev Lead | Հանրային տեղակայումից առաջ սահմանված պայման (`security.md`)։ Հաջորդ քայլը սովորական խաղային մուտքի հաճախականությունը չափելն է։ Տեղական ցուցադրման ընդունումն ավարտված է։ |

## Ընկերության և առաջին հրավերի աշխատանք

Հիմնական PM-ը վարում է ընկերության ու առևտրային տոմսերը։ Հղված լիդերի մատյաններում պահպանվում են կատարողների անունները և յուրաքանչյուր նյութի ընդունումը։

| Տոմս | Գործող PM | Միակ կատարող | Ընդունող | Արդյունք և շարունակման քայլ |
| --- | --- | --- | --- | --- |
| GAME-PEOPLE-01 | PM | People | Biz Lead | Թիմի կարողությունների քարտեզ (`../company/GAME-PEOPLE-01.md`)։ Համադրել գործող և պահուստային դերերն ու անհատական հաստատումները։ |
| GAME-LEGAL-01-TECH | PM | PM | Product Lead | **Տեխնիկական հանձնումն ընդունված է ընտրված ZIP-ի համար**՝ b75ce7d4271c…, DLL bd8b03ca781a…, client 82c54c0c6379…։ Հաստատվել են 18 ֆայլերի հեշերը, նյութերի ծագումը, փորձնական մատյանում 0 համընկնում և ձեռքով ջնջումը։ Համակարգչի երկրի հաստատումն ու մարդկանց հրավերի որոշումը վարում է իրավական ուղղությունը։ Փաթեթի տոմս (`../company/GAME-LEGAL-01-TECH.md`) · Ծագման հաշվառում (`../../game/verification/development/commercial-zip.json`) · Ops (`operations.md`) · Sec (`security.md`) |
| COM-010 | PM | CRO | CO | Սեսիայի և հրավերի վիճակ (`../commercial/session.md`)։ CO-ն գնահատում է փաթեթը, իրական մասնակիցների հրավերը սպասում է նույն փաթեթի վկայություններին ու իրավական որոշմանը։ |

[COM-001–009-ի կատարողներն ու ընդունումները](../commercial/README.md) · [Ընկերության հինգ սկզբնական տոմսեր](../README.md) · Legal Lead-ի ստուգաթերթի ընդունում (`../company/GAME-LEGAL-01.md`)։
