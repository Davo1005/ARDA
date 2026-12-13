# PY-INVITE-PREVIEW-01 · Աշխարհի նախադիտում հրավերով մուտք գործելիս

<a id="product-acceptance"></a>

## Product Lead-ի ընդունում

**Ընդունված է տեղական խաղի համար 2026-12-11 07:09:48.393 UTC-ին։** Բացել 54870 խաղը (տեղական փորձի հասցե) · PID 37056 · փաթեթ `1eb170f7…` · ZIP `3ddfd87e…`։ Cinder Library-ի հրավերում կոճակն ու նախադիտման պատուհանը նշեցին, որ ցուցադրվող Prism Yard-ը նմուշ է։ GET-ը բեռնեց այդ նմուշի `depot` քարտեզը։ Սեփական ազատ կոդով նախադիտվեց ընտրված Opal Viaduct-ը։ Նույն հրավերին վերադառնալիս Opal-ն արդեն նշվեց որպես նմուշ։ Մինչև Join խաղային կապ չբացվեց։ Ձեռքով մեկ Join-ից ստացվեց Cinder-ի welcome՝ 07:08:43.900 UTC-ին, և երկու խաղացողները տեսան նույն R1-ը։ Հրավերի կոճակ (`../../game/qa/evidence/QA-49/Q49-INVITE-PREVIEW-01/official/01-invited-button.png`) · Նմուշ (`../../game/qa/evidence/QA-49/Q49-INVITE-PREVIEW-01/official/01-invited-dialog.png`) · Սեփական Opal (`../../game/qa/evidence/QA-49/Q49-INVITE-PREVIEW-01/official/02-new-opal-dialog.png`) · Իրական Cinder ռաունդ (`../../game/qa/evidence/QA-49/Q49-INVITE-PREVIEW-01/official/04-joined-cinder.png`)։

QA Lead-ն ընդունել է QA-49-ը 07:09:10.281 UTC-ին։ Ստուգվել են 8/8 Dev և 8/8 պաշտոնական կադր, սերվերի մուտքն ու նախասենյակի չորս դաշտի պատասխանը։ QA-ի որոշում՝ eb17eda2… (`../../game/qa/evidence/QA-49/Q49-INVITE-PREVIEW-01/qa-lead-acceptance.json`) · Պաշտոնական խաղարկման մատյան (`../../game/qa/evidence/QA-49/Q49-INVITE-PREVIEW-01/official/observations.json`) · [OPS-41](#ops-41)։

Dev 5230/PID 48056-ում QA-49-ը նախադիտել է գոյություն ունեցող Cinder սենյակի հրավերի նմուշը և սեփական Opal ընտրությունը՝ 9/9 պայման, փակում 07:07:41.371 UTC։ 54870-ի համար ընտրվել է նույն `1eb170f7…` փաթեթը, ֆայլացանկի վերահաշված SHA-256-ը՝ `3de4d2d3040ce7e9957488c3cd349b9a64ca53232e85ce8a2da7571ec7448afe`։ Dev փորձ (`../../game/qa/evidence/QA-49/Q49-INVITE-PREVIEW-01/dev/observations.json`) · Ֆայլացանկ (`../../game/verification/invite-preview/publish/1eb170f7ce47275c67f8dc58f1730a88d83c713208851f203373407a07cf9c8e.json`)։

## INVITE-PREVIEW-F01 · Dev-ի հանձնումը

Առաջին խաղարկումն անցկացվում է 5230-ի տեղական խաղում (տեղական փորձի հասցե)՝ PID 48056։ Հրավերից բացված նախադիտման կոճակն ու պատուհանը ցույց են տալիս նմուշի անունը, նոր սենյակ ստեղծելիս՝ ընտրված աշխարհինը։ Գործող սենյակին միացած խաղացողը ստանում է սերվերի հաստատած աշխարհը։ 54869-ի համեմատ փոխվել է միայն `client.js`-ը՝ `d9cb4c82…`։ Release հավաքումը և սերվերային նախագծի `dotnet test` հրամանն ավարտվել են հաջողությամբ։ Փաթեթի և աղբյուրի SHA-256 (`../../game/verification/invite-preview/dev/1eb170f7ce47275c67f8dc58f1730a88d83c713208851f203373407a07cf9c8e/source-comparison.json`) · 5230-ի HTTP ստուգում (`../../game/verification/invite-preview/dev/1eb170f7ce47275c67f8dc58f1730a88d83c713208851f203373407a07cf9c8e/http-5230.json`)

<a id="ops-41"></a>

## OPS-41 · Հրավերի նախադիտման տեղական գործարկում

**OPS-41 և QA-49 ընդունված են։** `54870`-ի նույն հրավերի էջում կոճակի ու նախադիտման պատուհանի անունները համընկան ցուցադրված քարտեզին՝ սկզբում Prism Yard (Depot), ընտրությունը փոխելուց հետո՝ Opal։ Նախադիտման ժամանակ խաղային կապերի թիվը 0 էր։ Նույն էջից մեկ `Join`-ով հյուրը մտավ Cinder Library, և երկու խաղացողները ստացան նույն առաջին ռաունդը։ Պաշտոնական փորձի 8/8 PNG կադրերը հաստատված են։ Վերջին էջը փակվեց 07:08:44.759 UTC-ին, QA Lead-ն ընդունեց արդյունքը 07:09:10.281 UTC-ին։ QA Lead-ի որոշում (`../../game/qa/evidence/QA-49/Q49-INVITE-PREVIEW-01/qa-lead-acceptance.json`)։

PM 03-ը վերահաշվեց QA ստորագրության SHA-256-ը՝ `eb17eda2f9255412f8c67c2cdc7b9d352ebacff035b8ed8b4ec534fb09a50115`․ այն համընկավ Ops-ի ստացականին։ `54869`-ի 171/171 HTTP հեշերն ու PID `27728`-ը վերահաստատվեցին 07:09:32.077 UTC-ին։ `54870`-ի `/health`-ը 07:09:34.604 UTC-ին տվեց HTTP 200 և `ok`՝ PID `37056`։ OPS-41-ի վերջնական ստացական (`../../game/verification/invite-preview/ops/ops-acceptance.json`) · 54869-ի հետստուգում (`../../game/verification/invite-preview/ops/predecessor-after-qa.json`)։

**QA-49-ի պաշտոնական մեկնարկը տրված է։** Cloud-ի 54870/invitepreview01 (տեղական փորձի հասցե) գործարկումը պատրաստ էր 07:08:10.960 UTC-ին՝ PID `37056`։ Ops Lead-ի 07:08:24.932 UTC-ի ստուգմամբ համընկել են 461/461 ZIP ֆայլերի և 171/171 HTTP պատասխանների հեշերը՝ ներառյալ լոբբին։ Payload-ի SHA-256-ն է `1eb170f7ce47275c67f8dc58f1730a88d83c713208851f203373407a07cf9c8e`, ZIP-ինը՝ `3ddfd87ec834f3ab043a6b8907156fe0ed37c2824ba08f2a88b906ff1ee39a77`։ PM 03-ի 07:08:34.423 UTC-ի ստուգմամբ `/health`-ը վերադարձրել է `ok`, իսկ մատուցված `client.js`-ի հեշը (`d9cb4c82…`) համընկել է manifest-ին։ Գործարկման հանձնում (`../../game/verification/invite-preview/ops/handoff.json`) · OPS-41-ի ստացական (`../../game/verification/invite-preview/ops/ops-acceptance.json`)։

Հիմքը Product Lead-ի 07:04:37.199 UTC-ին ընդունած `54869` խաղն է։ 07:05:05.954 UTC-ին PID `27728`-ից ստացված 171/171 HTTP պատասխանների հեշերը համընկել են։ Ելակետային payload-ի SHA-256-ն է `6cf2e94dde68fe622097b33b4902091519bb85980a341a3ecf4e873876a09be9`, ZIP-ինը՝ `992ab1336e465de9d1f018a41bb51797c7e92ee3ce213c5ab2e2c417d8aec7de`։ [Product-ի որոշում](practice-seat.md#product-acceptance) · 54869-ի չափում (`../../game/verification/invite-preview/ops/predecessor-before.json`)։

Cloud-ը 07:05:36.533 UTC-ին պատրաստել է `invitepreview01`-ի առանձին SQLite պահոցը՝ 0 աղյուսակ, ստուգման արդյունք՝ `ok`։ Արմատից փորձված հրամանը՝ `.\game\ops\candidate.ps1 -Release .\game\verification\invite-preview\ops\release.json`։ Gameplay QA-ն ստացել է պաշտոնական մեկնարկի ազդանշանը։ `5230`-ի Dev էջերը փակելուց հետո վարողը նույն `Q49-INV-PREVIEW` կոդով բացում է պաշտոնական `54870`-ի սենյակը։ Փաթեթի ամրագրում (`../../game/verification/invite-preview/ops/release.json`) · Պահոցի պատրաստման ստացական (`../../game/verification/invite-preview/ops/preparation.json`)։

## Խաղացողի քայլն ու ընդունումը

**Dev և QA։** INVITE-PREVIEW-F01/Web-ն իրականացնում է շտկումը։ QA-49/Q49-INVITE-PREVIEW-01-ի միակ վարողը Gameplay QA-ն է, ընդունողը՝ QA Lead։ Սենյակը՝ `Q49-INV-PREVIEW`։ Հում մատյանի ուղին՝ `game/qa/evidence/QA-49/Q49-INVITE-PREVIEW-01/observations.json`։ QA-49-ի քարտ (`../../game/qa/QA-49-result.md`)։

**Ընտրված է QA-48-ի ընդունումից հետո։** Հիմքը 54869/PID 27728-ի `6cf2e94d…` փաթեթն է։ 54867/PID 24464-ի `be82e971…` տարբերակում PM 06-ը բացել է `IX6-7EA6AE9D` սենյակի հրավերը։ «Explore world»-ը մինչև Join-ը բացեց տեղական ընտրիչում նշված Prism Yard/Depot աշխարհը։ Հետո նույն հրավերով իրական welcome-ը ցույց տվեց ստեղծողի Cinder Library աշխարհը։ Հրավեր (`../../game/verification/full-game/pm06/invite-explore/IX6-7EA6AE9D/01-invite.png`) · Նախադիտում (`../../game/verification/full-game/pm06/invite-explore/IX6-7EA6AE9D/03-preview.png`) · Միացած խաղ (`../../game/verification/full-game/pm06/invite-explore/IX6-7EA6AE9D/04-joined.png`) · Խաղարկման մատյան (`../../game/verification/full-game/pm06/invite-explore/IX6-7EA6AE9D/observations.json`)։

Web-ը միակ ծրագրավորողն է՝ Dev Lead-ի ընդունմամբ։ Գործող սենյակի հրավերում կոճակն ու բացված պատուհանը նշում են, որ ցուցադրվում է նմուշային աշխարհ և ինչ է նրա փաստացի անունը։ Օրինակ՝ «Explore sample world · Prism Yard» և «Sample world · Prism Yard»։ Հյուրի համար սենյակի իրական աշխարհն ու ռեժիմը ցուցադրվում են սովորական welcome-ից։ Սեփական նոր սենյակի նախադիտումը ցույց է տալիս ստեղծողի ընտրած աշխարհի անունը։

Ընդունման փորձում Cinder Library-ի իրական հրավերով խաղացողը նախ դիտում է անվանված նմուշը՝ 0 նախնական խաղային կապ, ապա նույն էջից սովորական Join-ով հասնում է Cinder։ Նոր կոդից գործող սենյակի կոդի, ապա հետ անցնելիս կոճակի և բացվող աշխարհի անունները համընկնում են բովանդակությանը։ `/access`-ի գործող չորս դաշտերը բավարար են։ Նախատեսված են Dev 5230 և Ops 54870 պորտերը։ [Ընդունված հիմք](practice-seat.md#product-acceptance) · [PM հերթ](../README.md#local-game-queue)։
