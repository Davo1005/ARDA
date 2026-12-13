# PY-HUD-ACTION-01 · Խաղի կառավարումը HUD կոճակներից հետո

<a id="product-acceptance"></a>

## Product Lead-ի ընդունում

**Ընդունված է տեղական խաղի համար 2026-12-11 06:46:40.910 UTC-ին։** Բացել 54867 խաղը (տեղական փորձի հասցե) · PID 24464 · փաթեթ `be82e971…` · ZIP `6a26475f…`։ Opal-ի Zone Control-ում մեկ «Use device»-ից կամ «Team Beacon»-ից հետո խաղադաշտը մնաց տեսանելի ու ֆոկուսի մեջ։ Առաջին W-ն երկու դիտորդի մոտ տվեց համապատասխանաբար 2.155 մ և 2.159 մ։ Classic խաղում անցան մկնիկն ու ստեղնաշարը, կրկնակի գործադրման դադարը, սարքի ընտրությունն ու Help/Escape-ը։ QA Lead-ն ընդունել է QA-46-ը 06:46:28.558 UTC-ին՝ երեք այցերի 48/48 կադր և 6/6 խաղային հոսք։ Zone Control · Use (`../../game/qa/evidence/QA-46/Q46-HUD-ACTION-01/zone-54867-1/use-mouse-after-A.png`) · Zone Control · Beacon (`../../game/qa/evidence/QA-46/Q46-HUD-ACTION-01/zone-54867-1/beacon-mouse-after-A.png`) · QA-ի որոշում՝ 0f4a15f3… (`../../game/qa/evidence/QA-46/Q46-HUD-ACTION-01/qa-lead-acceptance.json`) · [OPS-38](#ops-38)։

## Dev-ի առաջին տարբերակը

5227-ի խաղը (տեղական փորձի հասցե) հանձնվել է QA-46-ին՝ PID 28824, փաթեթ `be82e9715789b431bc1384bd86d08c9149316a679224e4622b5d5c6b348dd5c9`։ Միակ փոփոխված աղբյուրը `wwwroot/client.js` է։ Երկու կոճակների սովորական ակտիվացումը մեկ անգամ կիրառում է ընտրված գործողությունը և անմիջապես վերադարձնում ստեղնաշարի ֆոկուսը խաղադաշտին։ Սերվերի DLL-ի SHA-256-ը `de283902…` է։ Release հավաքումն ավարտվել է 0 սխալով և 0 զգուշացմամբ, `dotnet test`-ը՝ ելք 0։ Ստուգվել են փաթեթի 461 ֆայլ և 170 ստատիկ HTTP պատասխան։ Փոփոխության հեշը (`../../game/verification/hud-action/dev/be82e9715789b431bc1384bd86d08c9149316a679224e4622b5d5c6b348dd5c9/source-comparison.json`) · Մատուցված ֆայլերը (`../../game/verification/hud-action/dev/be82e9715789b431bc1384bd86d08c9149316a679224e4622b5d5c6b348dd5c9/http-5227.json`)։

<a id="ops-38"></a>

## OPS-38 · Պաշտոնական տեղական գործարկում

**OPS-38 և QA-46 ընդունված են։** Վերջին խաղային էջը փակվեց 06:45:44.393 UTC-ին, QA Lead-ն ընդունեց արդյունքը 06:46:28.558 UTC-ին։ Opal Zone Control-ում երկու էջերում էլ առաջին `W`-ից տեղաշարժը «Use device»-ից հետո 2.155 մ էր, իսկ «Team Beacon»-ից հետո՝ 2.159 մ։ Classic-ում անցան մկնիկով և ստեղնաշարով չորս ակտիվացումները, սարքի ընտրության, կրկնակի կիրառման դադարի, Help-ի և Escape-ի ստուգումները։ PM 03-ը վերահաշվեց QA Lead-ի ստացականի SHA-256-ը՝ `0f4a15f35dcd3cca178c2cc11b2df6ddec7e8c2bbcfca22288d05d1db014c22f`։ Այն համընկավ Ops-ի ստացականում նշված արժեքին։ 06:46:57.242 UTC-ին նույն PID `24464`-ի `/health`-ը վերադարձրել է HTTP 200 և `ok`։ QA Lead-ի որոշում (`../../game/qa/evidence/QA-46/Q46-HUD-ACTION-01/qa-lead-acceptance.json`) · OPS-38-ի վերջնական ստացական (`../../game/verification/hud-action/ops/ops-acceptance.json`)։

**QA-46-ի պաշտոնական մեկնարկը տրված է։** 54867/hudaction01 (տեղական փորձի հասցե) պատրաստ էր 06:42:19.646 UTC-ին՝ PID `24464`։ Ops Lead-ը 06:42:33.659 UTC-ին հաստատել է 461/461 ZIP անդամ և 171/171 HTTP պատասխան՝ լոբբին ներառյալ։ Payload-ի SHA-256-ն է `be82e9715789b431bc1384bd86d08c9149316a679224e4622b5d5c6b348dd5c9`, ZIP-ինը՝ `6a26475ffe8f617c500c452b1fb70ec7507748f5afdba27a799dbc94b3e6313f`։ 06:42:42.422 UTC-ին PM 03-ը ստուգեց `/health` (`ok`) և վերահաշվեց մատուցված `client.js`-ի հեշը՝ `ca8f9e20…`, որը համընկավ manifest-ին։ Gameplay QA-ին հանձնվել է `Q46-HUD-ACTION` երկէջ փորձը՝ `5227`-ի Dev էջերը փակելուց հետո։ Գործարկման հանձնում (`../../game/verification/hud-action/ops/handoff.json`) · OPS-38-ի ընդունման ստացական (`../../game/verification/hud-action/ops/ops-acceptance.json`)։

Cloud-ը 06:41:32.886 UTC-ին պատրաստել է առանձին SQLite պահոցը և մատյանների պանակը՝ 0 աղյուսակ, 0 մատյանի ֆայլ, SQLite-ի ստուգումը՝ `ok`։ Ընդունողը Ops Lead-ն է, համակարգողը՝ PM 03։ Պատրաստման ստացական (`../../game/verification/hud-action/ops/preparation.json`)։

Ելակետային `54866`-ի PID-ը `34068` էր։ 06:41:09.553 UTC-ին ստուգվեցին 171 HTTP ուղիները։ Ընդունված payload-ի SHA-256-ն է `cc687a4470403ff0d39114508b7e00bfd08a7034bf72e4fec53b74a4ffd7591e`, ZIP-ինը՝ `5042110364e927eca3e72381e2863272e1ac99ffc374e94646d6a17153c01cc3`։ Ելակետային չափում (`../../game/verification/hud-action/ops/predecessor-before.json`) · OPS-37-ի ընդունում և 54865-ի հետստուգում (`../../game/verification/practice-status/ops/ops-acceptance.json`)։

Արմատից փորձված գործարկման հրամանը՝ `.\game\ops\candidate.ps1 -Release .\game\verification\hud-action\ops\release.json`։ Փաթեթի ամրագրում (`../../game/verification/hud-action/ops/release.json`)։

## Խաղացողի քայլն ու ընդունումը

Opal-ում «Use device» կոճակով մեկ կիրառումից հետո «Controls released» քարտը ծածկեց կենտրոնը։ Առաջին W-ը 16 սերվերային վիճակների ընթացքում տվեց 0 մ, իսկ «Resume controls»-ից հետո նույն W-ը՝ 2.799 մ։ Նույնը նկատվեց Team Beacon-ի մեկ սեղմումից հետո․ նշանն առաքվեց, բայց շարժումը վերսկսելու համար պահանջվեց երկրորդ գործողություն։ Երկու դիտարկումն արվել է 54864-ում։ Փոփոխության հիմքը Product-ի ընդունած 54866/PID 34068/`cc687a44…` տարբերակն է։ Use-ի կադր (`../../game/verification/help-return/pm07/PM7-C7A17D/use.png`) · Սարքից հետո առաջին W (`../../game/verification/help-return/pm07/W7-912E7888/observations.json`) · Նշումից հետո առաջին W (`../../game/verification/help-return/pm08/PM8-B23C28B9/observations.json`) · [Ընդունված հիմք](practice-status.md#product-acceptance) · [PM հերթ](../README.md#local-game-queue)։

HUD-ACTION-F01-ի միակ ծրագրավորողը Web-ն է՝ `client.js`-ի համար, ընդունողը՝ Dev Lead։ QA Lead-ի նշանակած միակ վարողը Gameplay QA-ն է՝ QA-46/Q46-HUD-ACTION-01։ Առաջին փորձը՝ Dev 5227-ի, պաշտոնականը՝ Ops 54867-ի փաստացի հանձնումից հետո։ Երկու խաղացողը միանում են `Q46-HUD-ACTION` սենյակին։ Հում մատյանի ուղին է `game/qa/evidence/QA-46/Q46-HUD-ACTION-01/observations.json`։ QA-46-ի քարտ (`../../game/qa/QA-46-result.md`)։

| Գործողություն | Սովորական խաղով ընդունման չափում |
| --- | --- |
| «Use device» կամ «Team Beacon» | Մկնիկի մեկ սեղմումից կամ կոճակի բնական ստեղնաշարային ակտիվացումից սերվերը գրանցում է մեկ համապատասխան կիրառում կամ նշում։ Ընտրված սարքն ու կրկնակի կիրառման գործող սահմանները պահպանվում են։ |
| Առաջին W | Կոճակից հետո խաղադաշտի կենտրոնը տեսանելի է, ֆոկուսը՝ `arena-view`, մկնիկն ազատ է։ Առաջին W-ն նույն ռաունդում շարժում է նույն խաղացողին։ Երկրորդ էջի ստացված վիճակում երևում է նույն տեղաշարժը։ |
| Գիտակցված դադար | Escape-ով խաղացողը ազատում է կառավարումը, բաց ձեռնարկը պահում է իր ֆոկուսը։ |

54867-ի պաշտոնական **Classic** R1-ում յուրաքանչյուր ակտիվացումից եղավ ճիշտ մեկ ելքային գործողություն։ Առաջին W-ի դիրքերը երկու էջում համընկան բոլոր չորս փորձում։

| HUD կոճակ | Մկնիկից հետո W | Ստեղնաշարից հետո W |
| --- | ---: | ---: |
| Use device | 2.102 մ | 1.990 մ |
| Team Beacon | 2.156 մ | 2.096 մ |

Սկզբնական երկու խնդիրների **Zone Control** ռեժիմը նույն փաթեթով ստուգվեց `Q46-HUD-ZONE` սենյակում։ «Use device»-ի մկնիկի մեկ սեղմումից հետո W-ն երկու էջում տվեց 2.155 մ, «Team Beacon»-ից հետո՝ 2.159 մ։ Երկու դեպքերում սերվերին ուղարկվեց մեկ համապատասխան գործողություն։ Վերջին էջը փակվել է 06:45:44.393 UTC-ին։ Zone Control · Use (`../../game/qa/evidence/QA-46/Q46-HUD-ACTION-01/zone-54867-1/use-mouse-after-A.png`) · Zone Control · Team Beacon (`../../game/qa/evidence/QA-46/Q46-HUD-ACTION-01/zone-54867-1/beacon-mouse-after-A.png`) · Zone Control-ի երկու դիտորդ (`../../game/qa/evidence/QA-46/Q46-HUD-ACTION-01/zone-54867-1/observations.json`)։

Use-ի պաշտոնական կադր (`../../game/qa/evidence/QA-46/Q46-HUD-ACTION-01/official-54867-1/use-mouse-after-A.png`) · Team Beacon-ի պաշտոնական կադր (`../../game/qa/evidence/QA-46/Q46-HUD-ACTION-01/official-54867-1/beacon-keyboard-after-A.png`) · Երկու դիտորդի դիրքեր՝ 7272340b… (`../../game/qa/evidence/QA-46/Q46-HUD-ACTION-01/official-54867-1/observations.json`)։

Առաջին Dev տարբերակը մատուցվել է 5227-ում (տեղական փորձի հասցե)՝ PID 28824, փաթեթ `be82e971…`, նույն `de283902…` DLL։ 54866-ի համեմատ փոխվել է միայն `client.js`-ը՝ `ca8f9e20…`։ Համեմատություն (`../../game/verification/hud-action/dev/be82e9715789b431bc1384bd86d08c9149316a679224e4622b5d5c6b348dd5c9/source-comparison.json`) · 170 HTTP պատասխանի ստացական (`../../game/verification/hud-action/dev/be82e9715789b431bc1384bd86d08c9149316a679224e4622b5d5c6b348dd5c9/http-5227.json`)։

PM-01-ը կապում է առաջին և պաշտոնական խաղարկման կադրերը յուրաքանչյուր հասցեի ու հեշի հետ։ Product Lead-ը որոշում է ընդունումը QA Lead-ի ստորագրությունից հետո։
