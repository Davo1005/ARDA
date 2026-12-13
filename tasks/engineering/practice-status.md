# PY-PRACTICE-STATUS-01 · Մարզման մեկնարկի հաստատում

<a id="product-acceptance"></a>

## Product Lead-ի ընդունում

**Ընդունված է տեղական խաղի համար 2026-12-11 06:40:32.414 UTC-ին։** Բացել 54866 խաղը (տեղական փորձի հասցե) · PID 34068 · փաթեթ `cc687a44…` · ZIP `50421103…`։ Կոճակը ուղարկեց մեկ հրաման։ «Practice started with Bot 1.» հաղորդումը երևաց սերվերի կողմից 1 մարդ և Bot 1 հաստատելուց 15.2 մվ հետո, մեկ անգամ՝ 3 վրկ։ Այն մարված էր ռաունդի ավարտին, վերախաղում և դուրս գալուց հետո։ Ձեռքով տրված հրամանի պատասխանը կարդացվում էր ձեռնարկում։ Երկու մարդով փորձում մարզման հաղորդումների թիվը 0 էր։ Կոճակով մեկնարկ (`../../game/qa/evidence/QA-45/Q45-PRACTICE-STATUS-01/official/Q45-STATUS-BTN/A-playing.png`) · Ձեռնարկի պատասխան (`../../game/qa/evidence/QA-45/Q45-PRACTICE-STATUS-01/official/Q45-STATUS-MAN/A-manual-result.png`) · Երկու մարդ (`../../game/qa/evidence/QA-45/Q45-PRACTICE-STATUS-01/official/Q45-STATUS-HUM/A-two-humans.png`)։

QA Lead-ն ընդունել է QA-45-ը 06:40:12.357 UTC-ին՝ 11/11 պաշտոնական կադր, վերջին փակում 06:39:08.533 UTC։ PM-01-ը վերահաշվել է որոշման ամբողջական հեշը՝ `59452ecdc8b3d49d896d209e6c5f92d9f14737907eadc3cef0eda2214c14541e`։ QA-ի ստորագրություն (`../../game/qa/evidence/QA-45/Q45-PRACTICE-STATUS-01/qa-lead-acceptance.json`) · [OPS-37](#ops-37)։

## Dev-ի առաջին խաղը

5226-ի խաղն (տեղական փորձի հասցե) աշխատում է `cc687a4470403ff0d39114508b7e00bfd08a7034bf72e4fec53b74a4ffd7591e` փաթեթով, PID 45144։ Միակ փոփոխված աղբյուրը `wwwroot/client.js` է (SHA-256 `a63d4444d444377a6e4d957c4c87da0f0d84f60243647a85cbfe3d3ccebc7b2b`)։ Կոճակով մեկնարկած մարզման հաղորդումը սպասում է և՛ հաջողված հրամանին, և՛ հակառակորդ բոտով առաջին ռաունդի կազմին։ Փաթեթի 461 ֆայլերն ու 170 ստատիկ HTTP պատասխանները ստուգված են։ Release հավաքումն անցել է 0 սխալով և 0 զգուշացմամբ, `dotnet test`-ը՝ ելք 0։ Սկզբնական տարբերակի համեմատություն (`../../game/verification/practice-status/dev/cc687a4470403ff0d39114508b7e00bfd08a7034bf72e4fec53b74a4ffd7591e/source-comparison.json`) · Մատուցված ֆայլեր (`../../game/verification/practice-status/dev/cc687a4470403ff0d39114508b7e00bfd08a7034bf72e4fec53b74a4ffd7591e/http-5226.json`)։

<a id="ops-37"></a>

## OPS-37 · Տեղական փաթեթ և QA հասցե

**Պաշտոնական հանձնում։** 54866/practicestatus01 (տեղական փորձի հասցե) պատրաստ էր 06:38:16.438 UTC-ին՝ PID `34068`։ 06:38:32.966 UTC-ին Ops Lead-ը հաստատել է 461/461 ZIP անդամի և լոբբին ներառող 171/171 HTTP պատասխանի հեշերը։ Payload-ի SHA-256-ը `cc687a4470403ff0d39114508b7e00bfd08a7034bf72e4fec53b74a4ffd7591e` է, ZIP-ինը՝ `5042110364e927eca3e72381e2863272e1ac99ffc374e94646d6a17153c01cc3`, DLL-ինը՝ `de283902322f9a24d7518d83f1f49743be40fd98e0624643e04c1961484fc5bb`։ PM 03-ի ստուգմամբ `/health`-ը վերադարձրել է `ok`, իսկ մատուցված `client.js`-ի SHA-256-ը համընկել է `5226`-ի `a63d4444…` հեշին։ Արմատից գործարկման հրամանը՝ `.\game\ops\candidate.ps1 -Release .\game\verification\practice-status\ops\release.json`։ QA Lead-ը ստացել է երեք պաշտոնական սենյակների մեկնարկը։ Փաթեթի ամրագրում (`../../game/verification/practice-status/ops/release.json`) · OPS-37-ի ստացական (`../../game/verification/practice-status/ops/ops-acceptance.json`)։

Կատարողը Cloud-ն է, ընդունողը՝ Ops Lead, համակարգողը՝ PM 03։ Cloud-ը գործարկեց `practicestatus01`-ը առանձին QA պահոցով։ Ելակետային `54865`-ը (PID `33880`) չափվել է 06:35:25.951 UTC-ին՝ 171/171 HTTP հեշով։ Ելակետի payload-ի SHA-256-ը `c921165416c7586ad526369ea6ebe99911fdeda3ee1c1bfdd3d52f4645765190` է, ZIP-ինը՝ `9141fa7504585f507895e9f0c8f3f8a885aa2e6c2928827a45f2f90c00907abc`։ Ելակետային չափում (`../../game/verification/practice-status/ops/predecessor-before.json`) · Ելակետային փաթեթ (`../../game/verification/ban-return/ops/release-final.json`)։

## Մարզման հաղորդման ընդունում

54865-ի `Q45-STATUS-BASE` սենյակում QA-ն մեկ կոճակով վերարտադրեց սկզբնական վարքը։ 06:37:05.204 UTC-ին սերվերը հաստատեց միակ հրամանը, իսկ 06:37:05.206-ին նույն առաջին ռաունդում արդեն կային Practice-QA և Bot 1։ Էկրանի ստորին տողում դեռ ցուցադրվում էր հրամանն ու տեխնիկական պատասխանը։ Մինչև փոփոխությունը՝ 8cf13ade… (`../../game/qa/evidence/QA-45/Q45-PRACTICE-STATUS-01/before/Q45-STATUS-BASE/A-playing.png`) · Նույն ռաունդի գրառում (`../../game/qa/evidence/QA-45/Q45-PRACTICE-STATUS-01/before/Q45-STATUS-BASE/observations.json`)։

Product Lead-ն ընտրել է այս փոփոխությունը 54865-ի ընդունումից հետո։ Երբ խաղացողը սպասման քարտում սեղմում է «Practice with a bot», առաջին ռաունդի էկրանին երևում է «Practice-QA · bot add 1 · OK · Bots added: 1.»։ Այս կադրը QA-41-ը գրանցել է 06:10:35.963 UTC-ին։ Փոփոխության հիմքը 54865/PID 33880-ի `c9211654…` փաթեթն է։ Սկզբնական կադր՝ 2dee3529… (`../../game/qa/evidence/QA-41/Q41-PRACTICE-ENTRY-01/official/Q41-PRAC-MOUSE/host-playing.png`) · QA-41 (`../../game/qa/QA-41-result.md`) · Ընդունված հիմք (`ban-return.md`) · [PM հերթ](../README.md#local-game-queue)։

<a id="qa-45"></a>

**Dev և QA։** PRACTICE-STATUS-F01/Web-ն իրականացնում է շտկումը՝ Dev Lead-ի ընդունմամբ։ QA-45/Q45-PRACTICE-STATUS-01-ի միակ վարողը QA-ն է, ընդունողը՝ QA Lead։ Սենյակներն են `Q45-STATUS-BTN`, `Q45-STATUS-MAN` և `Q45-STATUS-HUM`։ Առաջին փորձը նախատեսված է Dev 5226-ում, պաշտոնական փորձը՝ Ops-ի հաստատած տարբերակով։ Հում տվյալների ուղին՝ `game/qa/evidence/QA-45/Q45-PRACTICE-STATUS-01/observations.json`։ QA-45-ի քարտ (`../../game/qa/QA-45-result.md`)։

| Խաղացողի քայլ | Ընդունման չափում |
| --- | --- |
| Միայնակ host-ը սեղմում է մարզման կոճակը | Սերվերի նույն R1-ում մեկ մարդ և մեկ բոտ հաստատվելուց հետո էկրանին երևում է մեկ կարճ հաստատում՝ «Practice started with a bot.» կամ բոտի սերվերային անունով տարբերակը։ Մեկ ակտիվացումից ուղարկվում է մեկ հրաման։ |
| Խաղացողն անցնում է հաջորդ ռաունդի կամ դուրս է գալիս | Նախորդ մարզման մեկնարկի հաղորդումը մարված է։ |
| Host-ը հրամանը ձեռքով է տալիս Field manual-ի console-ում | Հրամանն ու սերվերի պատասխանը ընթեռնելի են ձեռնարկում։ |
| Մարդ մրցակիցն առաջինն է միանում | Առաջին ռաունդում սերվերը հաստատում է երկու մարդու կազմը։ Մարզման մեկնարկների հաղորդումների թիվը 0 է։ |

Միակ ծրագրավորողը Web-ն է՝ Dev Lead-ի ընդունմամբ։ Առաջին Dev փորձը և Ops-ի առանձին պաշտոնական հանձնումը համադրվում են իրենց URL/PID/փաթեթի հեշով։ QA-ի կադրին կից պահվում են նույն շրջանի սերվերային կազմը, հրամանի թիվը և ցուցադրված տեքստը։ Product Lead-ը պաշտոնական հանձնումից հետո որոշումը գրանցում է այս քարտով։
