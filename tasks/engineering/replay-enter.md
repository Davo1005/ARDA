# PY-REPLAY-ENTER-01 · Խաղում պահած Enter-ը ռաունդի ավարտին

## Dev-ի հանձնում

Product Lead-ն ընդունել է 54876-ի `f2597465…` տարբերակը 07:57:49.442 UTC-ին։ Պաշտոնական փորձում արդյունքի կոճակին հասել է վեց կրկնվող Enter, և նախկին սեղմումից չի սկսվել նոր ռաունդ։ QA-55 ստորագրության SHA-256-ն է `2083d8c6b306e291ac1ef1b0376a994fb99d1e6c64f48e16d7fbacd0f57d8ff0`։ QA Lead-ի ընդունում (`../../game/qa/evidence/QA-55/Q55-REPLAY-ENTER-01/qa-lead-acceptance.json`)։

54876/PID 8064-ի պաշտոնական խաղում «Use device»-ի Enter-ը մեկ անգամ գործադրել է Long-ը։ Արդյունքի կոճակի վրա նախկին Enter-ի կրկնություններից և բացթողումից հետո 0–10 հաշիվն ու ֆոկուսը պահպանվել են։ Նոր Enter-ն առաջացրել է մեկ սեղմում և մեկ նոր ռաունդ։ Web-ը նույն բայթերով չորս ավարտում ստուգել է նաև նախկին Space-ի և նոր մկնիկի սեղմման վարքը։ Պաշտոնական սովորական խաղ (`../../game/qa/evidence/QA-55/Q55-REPLAY-ENTER-01/official/observations.json`) · Web-ի չորս ավարտ (`../../game/verification/replay-enter/frontend/WRE-2137FC/observations.json`) · Մատուցված 54876-ի համադրում (`../../game/verification/replay-enter/dev/f2597465f213a623c6b0a70b1dbc5c419319aa8371140830dbae90b980b3b785/http-54876.json`)։

5236/PID 2732-ը մատուցում է `f2597465f213a623c6b0a70b1dbc5c419319aa8371140830dbae90b980b3b785` փաթեթը։ 54875-ի հիմքից փոխվել է միայն `wwwroot/client.js`-ը։ Կոճակը տարանջատում է թարմ Space, Enter և NumpadEnter ստեղների իրադարձությունը նախկինում սկսված պահումից։ Ժամային շեմ չի կիրառվում։ Release հավաքումը՝ 0 սխալ և 0 զգուշացում, `dotnet test`՝ ելքի 0 կոդ։ Ֆայլերի համեմատություն (`../../game/verification/replay-enter/dev/f2597465f213a623c6b0a70b1dbc5c419319aa8371140830dbae90b980b3b785/source-comparison.json`) · Մատուցված բայթեր (`../../game/verification/replay-enter/dev/f2597465f213a623c6b0a70b1dbc5c419319aa8371140830dbae90b980b3b785/http-5236.json`)։

<a id="product-acceptance"></a>

## Product Lead-ի ընդունում

Product Lead-ն ընդունեց շտկումը 2026-12-11 07:57:49.442 UTC-ին։ Պաշտոնական խաղը (տեղական փորձի հասցե)՝ PID `8064`, փաթեթ `f2597465f213a623c6b0a70b1dbc5c419319aa8371140830dbae90b980b3b785`, ZIP `91746401c837c9e655b66af73f2bf3073c6a5b66fdbca104797bb1f3ec9b5bb6`։ QA Lead-ի ընդունումը՝ 07:57:31.668 UTC, ստորագրության SHA-256՝ `2083d8c6b306e291ac1ef1b0376a994fb99d1e6c64f48e16d7fbacd0f57d8ff0`։ Dev և պաշտոնական խաղերի 8/8 կադրերը վերահաշվել է QA Lead-ը։ Պաշտոնական 4/4 կադրերի հեշերը համընկան նաև PM-01-ի ստուգմամբ։ QA-55-ի որոշում (`../../game/qa/evidence/QA-55/Q55-REPLAY-ENTER-01/qa-lead-acceptance.json`) · [OPS-47](#ops-47)։

0–9 հաշվին «Use device»-ի Enter-ը գործադրեց մեկ Long։ Amber-ի 10–0 հաղթանակից հետո նույն R1-ում հին Enter-ի վեց կրկնություն ու բացթողում տվեցին 0 `click` և 0 `restart`։ Էկրանին մնաց հաղթողը։ 07:57:03.736 UTC-ին նոր Enter-ը տվեց մեկ վերախաղարկում, R2՝ 0–0, նույն կապով։ Նույն վերջնական հաճախորդով Web-ը ստուգեց նաև պահած Space-ի դեպքը։ Հաղթողը բացթողումից հետո (`../../game/qa/evidence/QA-55/Q55-REPLAY-ENTER-01/official/02-after-release.png`) · Նոր Enter-ից հետո (`../../game/qa/evidence/QA-55/Q55-REPLAY-ENTER-01/official/03-fresh-enter-round-two.png`) · Պաշտոնական մատյան (`../../game/qa/evidence/QA-55/Q55-REPLAY-ENTER-01/official/observations.json`)։

Կոդի միակ կատարողը Web-ն էր, տեխնիկական ընդունողը՝ Dev Lead, QA-55-ի վարողը՝ Gameplay QA։ [54875-ի Space ընդունում](replay-input.md#product-acceptance) · [PM հերթ](../README.md#local-game-queue)։

## Ինչ տեղի ունեցավ խաղում

54875 / `494baa60…` տարբերակի `ENTER7-93FECD` սենյակում խաղացողը Tab-ով ընտրեց «Use device»-ը։ 0–9 հաշվին Enter-ի առաջին սեղմումը խաղում գործադրեց մեկ Long և բարձրացրեց սեփական `pulseSequence`-ը 0-ից 1։ Ռաունդի 0–10 ավարտին «Next round»-ը ստացավ ֆոկուս 07:52:17.810 UTC-ին։ Նույն պահած ստեղնի կրկնությունը .815-ին ակտիվացրեց կոճակը։ .828-ին խաղացողն արդեն նոր 0–0 ռաունդում էր։ Enter-ը բաց թողեց 07:52:18.447-ին։ Բացթողումից առաջ արդյունքի էջում նոր սեղմում չէր կատարվել։ Կոճակի ֆոկուս (`../../game/verification/replay-input/pm07/ENTER7-93FECD/01-keyboard-focus-use-device.png`) · Ակամա բացված նոր ռաունդ (`../../game/verification/replay-input/pm07/ENTER7-93FECD/02-after-single-release.png`) · Իրադարձությունների մատյան (`../../game/verification/replay-input/pm07/ENTER7-93FECD/observations.json`)։

## Ընդունման պայման

Առաջին QA-55 Dev խաղը փակվեց 07:55:47.032 UTC-ին՝ 9/9 պայման։ Սեփական մեկ Long գործադրումից հետո հին Enter-ի հինգ կրկնություն ու բացթողում տվեցին 0 `click` և 0 `restart`, իսկ նոր Enter-ը սկսեց մեկ R2՝ 0–0։ Նույն բայթերով Web-ը ստուգեց չորս բնական ավարտ՝ երեքը պահած Enter-ով և մեկը՝ պահած Space-ով։ QA-55-ի առաջին խաղ (`../../game/qa/evidence/QA-55/Q55-REPLAY-ENTER-01/dev/observations.json`) · Web-ի Enter և Space խաղարկումներ (`../../game/verification/replay-enter/frontend/WRE-2137FC/observations.json`)։

Առաջին մատուցված Dev-ն է 5236 (տեղական փորձի հասցե)՝ PID `2732`, փաթեթ `f2597465f213a623c6b0a70b1dbc5c419319aa8371140830dbae90b980b3b785`։ Փոխված ֆայլը `client.js`-ն է՝ `0ea03f04…`, սերվերի DLL-ը նույն `ae2b400c…` տարբերակն է։ Այս փաթեթով կանչվել են QA-55-ի Enter խաղը և Web-ի Space հսկիչը։ Փաթեթի ֆայլացանկ (`../../game/verification/replay-enter/publish/f2597465f213a623c6b0a70b1dbc5c419319aa8371140830dbae90b980b3b785.json`)։

QA-55-ի խաղարկման քարտ (`../../game/qa/QA-55-result.md`) · [OPS-47-ի տեղական հանձնում](#ops-47)։

<a id="ops-47"></a>

### OPS-47 · Տեղական գործարկում

Cloud-ը պատրաստում է 54876 պորտի `replayenter01` առանձին օրինակը։ Ընդունողը Ops Lead-ն է, տոմսին հետևում է PM 03-ը։ 07:53:21.175 UTC-ին Ops Lead-ը գրանցեց ազատ պորտը, 07:53:51.933 UTC-ին PM 03-ը վերահաստատեց՝ 0 լսող կապ։ 07:53:25.724 UTC-ին 54875-ի ելակետը պատասխանեց `/health=ok`՝ PID `47896`, փաթեթ `494baa60…`, ստուգված 171/171 HTTP հեշ։ Cloud-ը Dev Lead-ի 5236 տարբերակի փաթեթով QA Lead-ին հանձնում է 54876-ի ստուգված ֆայլերը, իրական PID-ը և գործարկման հրամանը։ 54875-ի ելակետային ստուգում (`../../game/verification/replay-enter/ops/predecessor-before.json`)։

Cloud-ը գործարկեց 54876-ի պաշտոնական խաղը (տեղական փորձի հասցե) 07:56:15.263 UTC-ին՝ PID `8064`, փաթեթ `f2597465f213a623c6b0a70b1dbc5c419319aa8371140830dbae90b980b3b785`, ZIP `91746401c837c9e655b66af73f2bf3073c6a5b66fdbca104797bb1f3ec9b5bb6`, DLL `ae2b400c…`։ 07:56:27.149 UTC-ին Ops Lead-ը ստուգեց ZIP-ի 461/461 անդամն ու լոբբին ներառող 171/171 HTTP պատասխանը։ PM 03-ի առանձին հարցումներով `/health`-ը վերադարձրեց `ok`, իսկ լոբբիի `fce14114…` և `client.js`-ի `0ea03f04…` հեշերը համընկան ֆայլացանկին։ Գործարկման հրամանը՝ `.\game\ops\candidate.ps1 -Release .\game\verification\replay-enter\ops\release.json`։ Ops Lead-ը QA-55-ի մեկնարկը փոխանցել է Gameplay QA-ին։ Գործարկման ստացական (`../../game/verification/replay-enter/ops/handoff.json`) · Ops-ի ստուգում (`../../game/verification/replay-enter/ops/ops-acceptance.json`)։

**OPS-47-ն ընդունված է։** Պաշտոնական էջը փակվեց 07:57:04.832 UTC-ին։ QA Lead-ն ընդունեց 07:57:31.668 UTC-ին, Product Lead-ը՝ 07:57:49.442 UTC-ին։ PM 03-ը վերահաշվեց QA ստորագրության հեշը՝ `2083d8c6…`, որը համընկավ Ops-ի ստացականին։ 07:57:50.656 UTC-ին 54876-ի `/health`-ը պատասխանեց HTTP 200/ok նույն PID `8064`-ով։ 54875-ի 171/171 HTTP հեշերն ու PID `47896`-ը պահպանվել էին 07:57:47.905 UTC-ի ստուգմամբ։ QA ստորագրություն (`../../game/qa/evidence/QA-55/Q55-REPLAY-ENTER-01/qa-lead-acceptance.json`) · OPS-47 ընդունում (`../../game/verification/replay-enter/ops/ops-acceptance.json`) · 54875-ի հետստուգում (`../../game/verification/replay-enter/ops/predecessor-after-qa.json`)։

08:00 UTC-ի դրությամբ 54876-ը վերջին ընդունված տարբերակն էր։ Ժամկետից հետո PM-01-ը 08:00:03.810 UTC-ին ստացավ `/health` HTTP 200/ok, իսկ Ops Lead-ը 08:00:07.736 UTC-ին կրկնեց գործարկումը՝ ելքի կոդ 0, նույն PID `8064`, նույն `f2597465…` փաթեթ և գլխավոր էջի նույն հեշ։ Երևանի 12:00-ի ստացական (`../../game/verification/replay-enter/ops/noon-status.json`) · [PM-01-ի ամփոփում](../README.md#local-game-queue)։

<a id="qa-55"></a>

### QA-55 · Enter-ի կրկնություն և նոր ռաունդ

Գործող իրականացման տոմսը REPLAY-ENTER-F01 է՝ Web, առաջին Dev հասցեն՝ 5236։ Տեղական տեղակայումը և QA-55-ի պաշտոնական խաղը՝ 54876։

`Q55-REPLAY-ENTER` սենյակում մեկ մարդը խաղում է մեկ բոտի դեմ։ Սովորական Tab և պահած Enter՝ մեկ իրական Long գործադրում մինչև 0–10 ավարտը։ Հին Enter-ի կրկնություններն ու բացթողումը «Next round»-ի ֆոկուսի ժամանակ պետք է տան 0 `click` և 0 `restart`։ Խաղացողը տեսնում է հաղթողին նույն R1-ում։ Ապա մեկ նոր Enter-ը պետք է տա մեկ `click`, մեկ `restart` և 0–0 հաշվով նոր R2։ Առաջին Dev և պաշտոնական փորձերը համադրում են ֆոկուսը, ստեղների ժամանակները, ռաունդի ID-ն, սերվերի գործադրումը և կադրերը։ Նախորդ Space ուղղումը ստուգվում է վերջնական բայթերով։ Սպասվող հում մատյանը՝ `game/qa/evidence/QA-55/Q55-REPLAY-ENTER-01/observations.json`։
