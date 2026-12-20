# ARDA · Հանձնում հաջորդ Codex-ին

## Սկսել ուրիշ համակարգչում

Տեղադրիր Git, .NET 10 **SDK** և Python 3։ Windows-ում բացիր PowerShell-ը այն պանակում, որտեղ ուզում ես պահել նախագիծը։ Առաջին անգամ գործարկիր հետևյալ հրամանները։

```powershell
git clone --branch main https://github.com/Davo1005/ARDA.git
Set-Location ARDA
python tools/run_local.py --port 5081
```

Եթե պահոցն արդեն կա, դրա արմատից ստուգիր `git status --short --branch`։ Մաքուր `main` ճյուղում գործարկիր `git pull --ff-only origin main`, հետո վերևի վերջին հրամանը։ Պահպանիր չհանձնված փոփոխությունները։ Linux-ում պետք է նաև համակարգային SQLite 3 գրադարանը։ Օգտագործիր `cd ARDA` և `python3 tools/run_local.py --port 5081`։

**2026 թ. դեկտեմբերի 20 · Punchmark**։ [Բացիր «Վերջին տոմսը»](../game/verification/arda-worlds/punchmark/index.html) ներբեռնած պահոցից։ Համեմատի՛ր տրամվայի երկու կողմերի 80 զույգ կադրերը։ Տեսարանների առաջին ութ դիրքում կարելի է փոխել նաև պատկերման եղանակը։ Էջում ընտրիր բոտի երեք մեկնարկներից մեկը՝ տեսնելու հաշվարկի համար պահանջված հիշողությունը։

1. [Ink Junction-ում](http://127.0.0.1:5081/?world=melbourne) ընտրիր **Skip trailer → Explore world → Book walk**։ Գրքերի կետից հասիր կանաչ տրամվայի կանգառին ու նայիր դեպի արևելք։ Կարմիր գծերի արանքում արևաթռչունն է։ Թևի չորս անցքերը կրկնում են սուրհանդակի տոմսի դակվածքը։ Մեկ քայլ հետ գնա ու ընտրիր 1×, որ տեսնես ամբողջ տոմսը։
2. Նրբանցքի փետուրները պահպանվել են։ [Գետնի ներկն այլևս չի ծածկում կոշիկները](../game/verification/arda-worlds/punchmark/checks/README.md) ստուգված դիրքերում։ WebGL-ի բոլոր 621 փոխված ուրվագծերը համընկան նախքան ներկելը եղած տարբերակի հետ։ Canvas-ի 336 փորձերում նույնպես կորուստ չկար։
3. [Coalclay-ի բոտի](../game/verification/arda-worlds/punchmark/routes/README.md) երթուղու հաշվարկն ու առաջին քայլը միասին երեք մեկնարկներից յուրաքանչյուրում պահանջեցին 840 բայթ՝ նախկին 2 600, 5 480 և 6 120 բայթի փոխարեն։ Բոտերը նույն տեղերով են անցնում։

Ընդհանուր պատկերման կոդի պատճառով [բոլոր 24 տարբերակների համարներն են թարմացել](../game/verification/arda-worlds/punchmark/release.json)։ Նոր նկարազարդումը միայն Ink Junction-ում է՝ `b101f661`։ Ատլասի 72 ընթացիկ լուսանկարները չեն փոխվել։ Մյուս համակարգչում թարմացրու նաև սերվերը։

**2026 թ. դեկտեմբերի 20 · Quillbend**։ Բացիր [«Փետուրի հետքով» համեմատությունը](../game/verification/arda-worlds/quillbend/index.html) հենց պահոցից։ Էջն աշխատում է առանց սերվերի։ **Դիտել** կոճակը ցույց է տալիս խաղացողի անցած ուղին նույն մեկնարկից։ **Համադրել** կոճակով համեմատիր հին ու նոր կադրերը։

1. [Ink Junction-ում](http://127.0.0.1:5081/?world=melbourne) ընտրիր **Skip trailer → Explore world → Book walk**։ Կազմարարի արհեստանոցից վերադարձիր խոհանոցով ու հետևիր սլաքին։ Այն հիմա թողնում է, որ անցնես բազրիքի ծայրը, հետո է ցույց տալիս շրջադարձը։
2. Սպիտակ փետուրի մոտ թեքվիր աջ՝ դեպի գրքերը։ Հետդարձին ոսկեգույն փետուրի մոտ թեքվիր ձախ՝ դեպի արհեստանոց։ Երկու նշաններն էլ ամբողջությամբ երևում են 1× տեսքով։ Հենց շրջադարձին կանգնած՝ 2× խոշորացմամբ նշանը կադրից դուրս է մնում։
3. [Երթուղու ստուգման](../game/verification/arda-worlds/quillbend/routes/README.md) 4 125 փորձերն անցել են։ Հին տարբերակում դրանցից 414-ում խաղացողը կանգ էր առնում։ Բոլոր երեք կանգառները, պահված առաջընթացն ու խաղի կանոնները պահպանվել են։

[Թողարկման ցուցակում](../game/verification/arda-worlds/quillbend/release.json) փոխվել է միայն Ink Junction-ի տարբերակը՝ `b8a91a20`։ Խաղի հին հղման բանալին շարունակում է լինել `melbourne`։ [24 քարտեզների ստուգումը](../game/verification/arda-worlds/quillbend/checks/README.md) ներառում է երկու թիմերը, բոտերն ու ձայնի կարգավորումները։ Հպումը ստուգվել է Chrome-ի նմանակմամբ։

**2026 թ. դեկտեմբերի 20 · Imprint**։ [Փորձիր մամլիչն ու համեմատիր բոտի շրջադարձը](../game/verification/arda-worlds/imprint/index.html)։ Պահոցը ներբեռնելուց հետո բացիր այդ էջը դիտարկիչում։ Այն առանց սերվերի էլ աշխատում է և թույլ է տալիս պահել պատրաստի բացիկը։

1. [Ink Junction-ում](http://127.0.0.1:5081/?world=melbourne) ընտրիր **Skip trailer → Explore world → Find the bird**։ Գնա **South face → Left sheet** կամ **North face → Right sheet**։
2. Շարունակիր **See mark → Three → On air → Hand press**։ ԱԲ-ն հեռացրել է արևի գույնը։ Հպվիր ոսկեգույն ներկին ու քաշիր աջ լծակը կամ սեղմիր **3**, հետո **1**։ **Save postcard**-ը պահում է **Sunbird print** բացիկը։ **Again**-ով նորից տպիր, **Ink**-ով փոխիր ներկը։ Շարժումը նվազեցրած ռեժիմում անմիջապես կտեսնես պատրաստի թերթը։
3. [Coalclay-ի բոտը](../game/verification/arda-worlds/imprint/routes/README.md) հարավից մոտենալիս արդեն առանց կանգնելու շրջանցում է կուժերով մեքենան։ Նույն նշումով այն ստուգման գծին հասավ 1,30 վրկ շուտ։ [Բոլոր 24 քարտեզների](../game/verification/arda-worlds/imprint/checks/README.md) 2 368 այցելություններն ու 3 072 մեկնարկները համընկան նախորդ տարբերակի հետ։

Քարտեզներից միայն Ink Junction-ի տարբերակն է փոխվել՝ `ef3c98fd`։ Բոտի ուղղումը սերվերում է։ Մյուս համակարգչում վերագործարկիր խաղը թարմացված կոդից։ [Թողարկման ցուցակում](../game/verification/arda-worlds/imprint/release.json) `BotRoute.cs`-ի SHA-256-ը սկսվում է `ac3d462b`-ով։

**2026 թ. դեկտեմբերի 20 · Clasp**։ [Բացիր բրուտների մեքենայի 52 զույգ լուսանկարները](../game/verification/arda-worlds/clasp/index.html)։ Էջն աշխատում է առանց սերվերի։ Սեղմիր **Փորձել 2 սմ քայլը**։ Հետո **Քայլ դեպի ներս** կոճակով նայիր՝ երբ է պղնձե անկյունը փակում կրակագիծը։ Փորձիր նաև կքանստած կամ հակառակ կողմից։

- [Coalclay-ում](http://127.0.0.1:5081/?world=gyumri) բրուտներն ԱԲ-ի վնասված սարքի պատյանը դարձրել են սալիկների արկղ։ Երկու հին անտեսանելի հարվածները մեքենայի քթի մոտ էին։ Առջևի և հետևի նոր հենակները տեսանելի են դարձնում պատսպարանի սահմանները։
- [220 կրակոցի](../game/verification/arda-worlds/clasp/routes/README.md) արդյունքները նույնն են։ Նախկինում 32 կրակոց կանգնում էր առանց համապատասխան մակերեսի։ Հիմա ստուգված բոլոր 140 կասեցված կրակոցների ճանապարհին տեսանելի պատնեշ կա։ [24 քարտեզի ստուգումները](../game/verification/arda-worlds/clasp/README.md) ներառում են երկու թիմերը, 22 քայլարշավը, ձայնի պահված ընտրանքներն ու կադրերի արագությունը։
- Միայն Coalclay-ի տարբերակն է փոխվել՝ `28a01e92`։ Թարմացվել են մեքենայի և նորոգված կուժի լուսանկարները։ [Ատլասի մյուս 142 կադրերը](../game/verification/arda-worlds/clasp/atlas.json) պահպանվել են։

**2026 թ. դեկտեմբերի 20 · Sunplume**։ [Coalclay-ի բրուտները](http://127.0.0.1:5081/?world=gyumri) հոսանք ունեն միայն մեկ վառարանի համար։ Բացիր ԱԲ-ի փակած փեղկերը և գտիր սալիկի հոպոպի կորած փետուրը։ Կարող ես նաև [փորձել գլուխկոտրուկն ու համեմատել 48 զույգ լուսանկարները](../game/verification/arda-worlds/sunplume/index.html)՝ ֆայլն անմիջապես բացելով դիտարկիչում։

1. Ընտրիր **Skip trailer → Explore world → Light a kiln → Find key → Trace power → Follow reel → Feather → Right kiln → Turn key → Tile**։
2. Հպվիր կարմիր աչքին կամ սեղմիր **Open**։ Կուժի վրայի երեք պղնձե կարերը կրկնվում են մեջտեղի փետուրին։ Ընտրիր **Middle** կամ սեղմիր **2**։ Սխալվելու դեպքում **Retry**-ով նորից փորձիր։ Շարժումը նվազեցնելու դեպքում միանգամից կտեսնես վերականգնված սալիկը։
3. **Save postcard**-ով պահիր **Sunbird tile** բացիկը։ **Replay**-ով կրկնիր թևի շարժումը։ **Rack**-ով վերադարձիր դարակի մոտ, **Kiln → Close vents**-ով մարիր կրակը։ Քայլելիս դարպասի երկու ցուցանակները ցույց են տալիս դեպի փետուրն ու ոսկե թասը տանող ճանապարհները։

[Ստուգման արդյունքները](../game/verification/arda-worlds/sunplume/README.md) ներառում են բոլոր 24 քարտեզները։ Միայն Coalclay-ի տարբերակն է փոխվել՝ `ddb361ae`։ Երկու թիմերն էլ անցել են ճանապարհը կանգնած ու կքանստած։ Ֆոնն ու քայլերը սկզբում լուռ են։ Խաղը պահպանում է խաղացողի ընտրած կարգավորումները։

**2026 թ. դեկտեմբերի 20 · Detent**։ [Համեմատիր Աղի արխիվի ինը կադրերը](../game/verification/arda-worlds/detent/index.html)։ Էջը կարող ես բացել մյուս համակարգչում՝ առանց սերվերի։ [Տեղական խաղում](http://127.0.0.1:5081/?world=salt-archive) նոր հանդերձանքի առաջին ցուցադրման ժամանակ կերպարի մոդելը պատրաստվում է անմիջապես վերջնական բուֆերում։

- Նույն հանդիպումը երկու տարբերակով 12 անգամ կրկնելիս 78-րդ կադրի միջնարժեքը 5,80 մվ-ից իջավ 2,95 մվ, իսկ 83-րդինը՝ 8,80-ից 3,85 մվ։ 58-րդի արդյունքը կախված էր փորձարկման հերթից։ 94 կադրերի ընդհանուր միջնարժեքը մնաց 1 մվ։ Սա նոր մոդելի պատրաստման արդյունքն է։ Սկզբնական խաղի գրանցման նույն պահերին կտրուկ դանդաղում չի եղել։
- [Բոլոր 4 548 համադրությունների](../game/verification/arda-worlds/detent/rigs/README.md) մոդելները և [24 քարտեզների ստուգված տեսարանները](../game/verification/arda-worlds/detent/checks/README.md) համընկան։ Աշխարհների դասավորության, խաղի կանոնների ու ձայնի փոփոխություն չկա։
- Հին 13 քարտեզի տարբերակի համարը չի փոխվում ընդհանուր գծագրման կոդի հետ։ Մյուս 11-ի համարը փոխվել է։ Մյուս համակարգչում համեմատիր [թողարկման ցուցակի](../game/verification/arda-worlds/detent/release.json) `world-renderer.js` ֆայլի SHA-256-ը։ Սկիզբը՝ `e1e7d97b`։

**2026 թ. դեկտեմբերի 20 · Pinion**։ [Rosevault-ի կայարանում](http://127.0.0.1:5081/?world=yerevan) ժամագործի թռչունը կօգնի գտնել բրուտների նրբանցքը։ [Բացիր նկարներն ու թռիչքը](../game/verification/arda-worlds/pinion/index.html) նաև առանց սերվերի։ Պահոցը ներբեռնելուց հետո բացիր այդ HTML ֆայլը դիտարկիչում։

1. Ընտրիր **Skip trailer → Explore world → Follow thread → Gold → Two → Train → Two → Star → Clock**։
2. Երեք անգամ հպվիր աստղաձև բանալուն կամ սեղմիր **Wind**։ **Fly**-ով բաց թող թռչունը։ Կարող ես նաև չորս անգամ սեղմել **1**։ **Replay**-ը կրկնում է թռիչքը։ Շարժումը նվազեցնելու դեպքում միանգամից կտեսնես վերջնական դիրքը։
3. Հպվիր հայելու տակի սալիկներին կամ ընտրիր **Tiles → Look back**։ Կուժի կողքի պատին ժամացույցն ու սլաքը ցույց են տալիս կայարանի ճանապարհը։ **Save postcard**-ով պահիր **Clockwork bird** և **Way home** բացիկները համապատասխան կանգառներում։ **Station walk**-ը վերադառնում է քայլարշավին։

[Երկու թիմերի երթուղիներն ու ծածկոցները](../game/verification/arda-worlds/pinion/routes/README.md) պահպանվել են։ Ժամագործի թռչունը երևում է միայն ուսումնասիրելիս։ Նոր ցուցանակը երևում է նաև խաղի ժամանակ։ [Համեմատության էջում](../game/verification/arda-worlds/pinion/index.html) ընտրիր «Ճանապարհ» և քաշիր բաժանարարը։ Հեռվից նախ սլաքն է երևում։ Սյունը մասամբ փակում է ժամացույցը։

[Ստուգել ենք 24 քարտեզները](../game/verification/arda-worlds/pinion/checks/README.md)։ 22 քայլարշավները, 150 պատսպարաններն ու բոտերի 2 368 այցելությունները պահպանվել են։ Ֆոնն ու քայլերը սկզբում լուռ են։ Խաղացողի ընտրած ձայնային կարգավորումները պահպանվում են։ Կենտրոնի կրակոցների խիստ ստուգման նույն 456 դեպքերում A7-ի ուղղությամբ արձակված կրակոցը հասնում է A3-ին։ Նոր դեպք չկա։ Հեռախոսի հպումները փորձարկվել են դիտարկչի նմանակմամբ։

**2026 թ. դեկտեմբերի 20 · Homewake**։ [Saffron Tideworks-ում](http://127.0.0.1:5081/?world=saffron-tideworks) բուժակներն արդեն ստացել են բեռը։ Մթնելուց հետո պետք է նավակը վերադարձնես փարոսի մոտ, մինչև ԱԲ-ն կնկատի այն։ [Փորձիր ազդանշանը և համեմատիր նավամատույցի կադրերը](../game/verification/arda-worlds/homewake/index.html)։ Այս էջն աշխատում է նաև առանց սերվերի։

1. Ընտրիր **Skip trailer → Explore world → Deliver case → Middle → Shutter → Sail**։ Կլինիկայի մոտ կարող ես լուսանկարել ցերեկային տեսարանը։ **Replay**-ը կրկնում է առաքումը, **Again**-ը վերադարձնում է արկղերի մոտ։
2. Սեղմիր **Signal**։ Արկղի երկու սպիտակ շերտերը հուշում են ճիշտ պատասխանը։ Հպվիր միջին անջատիչին կամ սեղմիր **2**։ Փարոսը կպատասխանի երկու փայլով։
3. Սեղմիր նավակի առջևի լույսը կամ **Go dark**։ Վառ լույսով մեկնելու դեպքում ԱԲ-ն նկատում է նավակը։ **Retry**-ով նորից փորձիր։ Փարոսի մոտ պահիր **Home port** բացիկը։ Շարժումը նվազեցնելու դեպքում միանգամից կտեսնես վերջնական կադրը։

«Տեսադաշտը» բաժնում ընտրիր **+35 սմ**։ Երբ A7-ը կանգնած է, թիմակից A5-ն ամբողջությամբ փակում է C5-ի մարմինը։ Կքանստելիս A7-ը տեսնում է C5-ին։ Հակառակ կողմից C5-ը տեսնում է A7-ին, բայց կրակոցը հասնում է A5-ին։ [Երկու տարբերակներում էլ արդյունքը նույնն է](../game/verification/arda-worlds/homewake/sight/README.md)։

**Աղի արխիվի երկար ստուգումը։** [Համեմատիր կադրերը](../game/verification/arda-worlds/homewake/timing/index.html)։ Վեց կրկնությունից հետո նույն պահերին չափված կադրերի 95-րդ պերսենտիլը Drawell-ում 0,10–0,11 մվ բարձր էր։ Նույն Drawell-ը երկու անգամ չափելիս տարբերությունը 0,57 մվ էր։ Բոլոր ութ շարքերում ամենաերկարը տևել են 58-րդ, 78-րդ և 83-րդ կադրերը։ Ստուգիր այդ կադրերը հարևանների հետ՝ նախքան գրաֆիկայի փոփոխությունը։

**2026 թ. դեկտեմբերի 20 · Underleaf**։ [Անձրևի այգիներում](http://127.0.0.1:5081/?world=rain-gardens) ԱԲ-ն ութ լույս է հաշվում։ Այգեպանները կտորի տակ իններորդ մարգն են թաքցրել։ [Փորձիր կողպեքը և համեմատիր մարտի կադրերը](../game/verification/arda-worlds/underleaf/index.html)։ Այս էջն աշխատում է նաև առանց սերվերի։

1. Ընտրիր **Skip trailer → Explore world → Divert rain → Cross → Right → Water → Pink**։ Սեղմիր երեք տարբեր ծաղիկ կամ ստեղնաշարի թվերը, օրինակ՝ **3 → 1 → 5**։
2. Բացիր **Tray → Lift cloth → Bed 9** և կրկնիր քո ընտրած հերթականությունը։ Եթե կտորն ավելի շուտ ես բարձրացրել, **Flowers**-ով վերադարձիր ծաղիկների մոտ։ **Reset**-ը մաքրում է փորձը՝ պահպանելով հերթականությունը։
3. Թիթեռը կնստի վերջին ընտրածդ ծաղկին։ Պահիր **Ninth bed** բացիկը կամ սեղմիր **Replay**։ Շարժումը նվազեցնելու դեպքում միանգամից կտեսնես բացված մարգը։

Համեմատության էջի «Անկյան փորձը» բաժնում նայիր A7-ի տեսանկյունից։ 360 × 204 չափով և 20 Հց հարթեցմամբ 11-րդ քայլում կրակոցն արդեն վնաս է հասցնում, 14-րդում փոխվում է միայն կոշիկի ստվերը, իսկ 15-րդում երևում է C6-ի մարմնի առաջին հատվածը։ Երկու տարբերակներում պատկերը նույնն է։ [Չափումները](../game/verification/arda-worlds/underleaf/sight/README.md) չեն որոշում, թե մարդը որ պահին կճանաչի հակառակորդին։

**2026 թ. դեկտեմբերի 20 · Drawell**։ [Աղի արխիվում](http://127.0.0.1:5081/?world=salt-archive) գյուղացիները գտել են ջրհորը, բայց ԱԲ-ն կողպել է սերմերի պահոցը։ [Դիտիր բալենու աճն ու մարտի համեմատությունը](../game/verification/arda-worlds/drawell/index.html)։ Էջն աշխատում է նաև առանց սերվերի։

1. Ընտրիր **Skip trailer → Explore world → Mark well → Right → Seeds**։ Հաշվիր թղթե աղվեսի բանալու կետերը։ Նույն երկու կետերը բալի փաթեթի վրա են։
2. Սեղմիր բալերին կամ ընտրիր **Cherry → Draw water**։ Ձախ կողմի ջրանիվը նույնպես աշխատում է հպումով։ Դիտիր առաջին բերքը և պահիր բացիկը։ Շարժումը նվազեցնելու դեպքում ծառը միանգամից է ծաղկում։
3. **Replay**-ով կրկնիր աճը, **Again**-ով վերադարձիր սերմերի մոտ, **Map**-ով բացիր ջրհորի քարտեզը։ **Return to start**-ը վերականգնում է սկզբնական դիրքն ու խոշորացումը։

Համեմատության էջում բացիր «Դարակի մոտ» բաժինը։ 312-րդ քայլում A2-ը տեսնում է երկու կերպարներին էլ, բայց կրակոցը հասնում է ավելի հեռու կանգնած C7-ին։ Դարակը փակում է դեպի C5-ի իրանը տանող գիծը։ Ստեղնը բաց թողնելուց հետո կերպարն անցնում է ևս 30 սմ։ Այդ դեպքում C5-ի ուղղությունը բացվում է 313-րդ քայլում, իսկ դիրքն անմիջապես սառեցնելու դեպքում՝ 314-րդում։ Խաղի կանոնները պահպանվել են։

**2026 թ. դեկտեմբերի 20 · Frond**։ [Cloudbell-ի ջերմոցում](http://127.0.0.1:5081/?world=cloudbell-conservatory) այգեպանները պտերներով նշել են դեպի ձեռքի պոմպը տանող ճանապարհը։ Արևելյան կամարից անցիր պահարանի կողքով մինչև հատակի ոսկեգույն շեղանկյունը՝ (8, 3)։ Այնտեղ շրջվիր դեպի կենտրոն ու հետևիր երկրորդ պտերին։ Օդափոխությունը վերականգնելու համար **Skip trailer → Explore world → Pump air** բաժնում երեք անգամ սեղմիր **Pump**, հետո **Lock**։

[Համեմատիր ջերմոցի երեք տարբերակները](../game/verification/arda-worlds/frond/index.html)։ Էջն աշխատում է նաև առանց սերվերի։ Ընտրիր «Դրսի անցուղի» և 2×, հետո «Դեպի ելք» և 1×։ Վերադառնալիս 2× խոշորացման դեպքում շեմի նշանը մնում է կադրից ներքև։ [Չափումներն ու վերարտադրման քայլերը](../game/verification/arda-worlds/frond/README.md) պահված են նկարների կողքին։

**2026 թ. դեկտեմբերի 20 · Haulback**։ [Քեսթրելի ճոպանուղում](http://127.0.0.1:5081/?world=kestrel-cableway) ընտրիր **Skip trailer → Explore world → Signal car**։ Փրկարարները լեռներում մնացած ուղևորից լույսի երեք ազդանշան են ստացել։ [Դիտել վերադարձը և համեմատել նկարները](../game/verification/arda-worlds/haulback/index.html)։ Համեմատության էջն աշխատում է նաև առանց սերվերի։

1. Գտիր ուղևորին՝ **Read lamp → Find cases → Check lens → Twin peaks**։ Պատասխանիր **Short → Long → Short → Check car**։ Մնում են հասանելի նաև **Send again** ու **New watch** կոճակները։
2. Սեղմիր **Bring home**։ Սեղմիր խցիկի պատուհանին, որ լամպը կրկնի ազդանշանը։ **Back to brake**-ից հետո հավաքիր **Short → Long → Short**։ Սխալվելիս ընտրիր **Reset brake**։
3. Երբ ԱԲ-ի սկաների աչքը փակվի, սեղմիր կարմիր ճախարակին կամ ընտրիր **Winch in**։ Հարթակի լույսերը կկանաչեն։ **Replay**-ը կրկնում է շարժումը։ **Again**-ով սկսում ես արգելակից, **Return to start**-ով վերականգնում ես դիտակետն ու խոշորացումը։ Երբ սարքում շարժումը նվազեցված է, խցիկն անմիջապես հայտնվում է հարթակի մոտ։

[Խցիկի վերադարձը](../game/verification/arda-worlds/haulback/film/haulback.webp) · [Փոքր էկրան](../game/verification/arda-worlds/haulback/controls/webgl-320-still-home.jpg) · [Բացիկ](../game/verification/arda-worlds/haulback/controls/webgl-1120-motion-postcard.png) · [Չափումներ և սահմանափակումներ](../game/verification/arda-worlds/haulback/README.md)

**2026 թ. դեկտեմբերի 20 · Wayfern**։ Առանց սերվերի կարող ես դիտարկիչով բացել [«Մինչև» ու «Հետո» էջը](../game/verification/arda-worlds/wayfern/index.html)։ Ընտրիր երեք վայրերից մեկը, փոխիր դիտակետը և քաշիր բաժանարարը։ Էջն ունի 64 զույգ լուսանկար։

[Cloudbell-ի ջերմոցում](http://127.0.0.1:5081/?world=cloudbell-conservatory) արևելյան կամարից քայլիր հատակի պտերների երկայնքով։ 19-րդ պահարանի մոտ՝ ոսկեգույն շեղանկյան վրա, թեքվիր դեպի կենտրոն։ [Ուղին վերևից](../game/verification/arda-worlds/fernspring/route.html)։ Ուղիղ քայլելիս դեռ հնարավոր է դիպչել պահարանին։ Նշանը հուշում է շրջադարձը, խաղացողն ինքն է փոխում ուղղությունը։

[Saffron-ի նավամատույցում](http://127.0.0.1:5081/?world=saffron-tideworks) բուժկետի զույգ գծերը շարունակվում են երկու պահարանների անկյուններին։ Հյուսիսում կանաչ նշանները բարձրանում են, հարավում կապույտներն իջնում են։ Պատսպարանների չափերը, կրակագծերն ու ձայնի կարգավորումները պահպանվել են։ [Փորձերի արդյունքներն ու բաց խնդիրները](../game/verification/arda-worlds/wayfern/README.md)։

**2026 թ. դեկտեմբերի 20 · Fernspring**։ Շարունակիր GitHub-ի `main` ճյուղից։ [Cloudbell Conservatory-ում](http://127.0.0.1:5081/?world=cloudbell-conservatory) ընտրիր **Skip trailer → Explore world → Pump air**։ ԱԲ-ն փակել է ջերմոցի օդանցքը։ Ձախ կողմում պոմպն է, մեջտեղում՝ անիվը, աջում՝ ճնշման սանդղակը։ [Տեսնել հին ու նոր տեսարանները](../game/verification/arda-worlds/fernspring/index.html)։ Բացիր տեղական պատճենը դիտարկիչով։

Սեղմիր **Pump** երեք անգամ։ Երբ սլաքը հասնի ոսկեգույն **III** նշագծին, ընտրիր **Lock**։ Եթե ճնշումը շատ բարձր է, սեղմիր **Bleed**։ Կարող ես սեղմել հենց սարքերին կամ օգտագործել **1**, **2**, **3** ստեղները։ **Replay**-ը կրկնում է օդանցքի բացվելը, **Again**-ը զրոյացնում է ճնշումը, **Return to start**-ը վերականգնում է սկզբնական դիրքն ու խոշորացումը։ [Տեսագրություն](../game/verification/arda-worlds/fernspring/replay/unfurl.webp) · [Փոքր էկրան](../game/verification/arda-worlds/fernspring/story/webgl-320-still-gold.jpg) · [Բացիկ](../game/verification/arda-worlds/fernspring/story/webgl-1120-motion-postcard.png)

Հին ճանապարհը՝ **Free the vent → Wall → Gate → Two → Dials → Blue → Wheel → Three → Wind → Pump air**։ Արևելյան կամարի մոտ ստեղնաշարով քայլելիս կարող ես դիպչել պահարանին։ Անցիր դրա հյուսիսային եզրով, հետո թեքվիր դեպի կենտրոն։ [Համեմատել երկու ուղիները](../game/verification/arda-worlds/fernspring/route.html) · [Ստուգումները](../game/verification/arda-worlds/fernspring/README.md) · [Պահարանների եզրերի փորձերը](../game/verification/arda-worlds/fernspring/edges/README.md)

**Moonwake**։ [Reedline Conservatory-ում](http://127.0.0.1:5081/?world=reedline-conservatory) ընտրիր **Skip trailer → Explore world → Guide moth**։ Այգեպանները փրկել են սերմերը։ Այժմ ցեցը պիտի հասնի ծաղկին, իսկ սերմերի պահոցի կանաչ նշանը պիտի չկարմրի։ [Համեմատել նկարը և դիտել թռիչքը](../game/verification/arda-worlds/moonwake/index.html)։ Բացիր տեղական պատճենը դիտարկիչով։

Փեղկերը թեքիր ներքև՝ **Down**։ Գտիր ցեցի թևերի պես երկու կապույտ կետ ունեցող ծաղիկը։ Սեղմիր ծաղկին կամ ընտրիր **Right** կամ **3**։ **Replay**-ով կրկնիր թռիչքը, **Again**-ով սկսիր սկզբից։ Հին ճանապարհն էլ է բաց՝ **Save a bloom → Notice → Pipe → Wings → Two → Bells → Vault → Light → Guide moth**։ **Return to start**-ը վերադարձնում է սկզբնական դիրքն ու խոշորացումը։ [Փոքր էկրան](../game/verification/arda-worlds/moonwake/story/webgl-320-still-shade.jpg) · [Թռիչք](../game/verification/arda-worlds/moonwake/replay/flight.webp) · [Բացիկ](../game/verification/arda-worlds/moonwake/story/webgl-1120-motion-postcard.png) · [Ստուգումներ](../game/verification/arda-worlds/moonwake/README.md)

[Cinder Library-ի ութ խոցումները](../game/verification/arda-worlds/moonwake/cinder/index.html)։ Տեսանելի դիրքը հետ էր մնում երեք քայլով՝ 15 սմ։ Երբ ցուցադրումը հավասարեցրինք խաղի հաշվարկին, ութ դեպքից վեցում երևաց կերպարի գոնե մի մասը։ Մյուս երկուսում մարմինը դեռ ծածկված էր։ Խաղի ցանցային ռեժիմն ու խոցման կանոնները պահել ենք նույնը։

**Bookcloth**։ [Գրադարանի](http://127.0.0.1:5081/?world=cinder-library) դարակի եզրին ավելացել են ոսկե բանալին ու կարերը։ [Նավահանգստի](http://127.0.0.1:5081/?world=saffron-tideworks) երկու պահարաններն ունեն պղնձե կապեր ու կլինիկայի երկու սպիտակ գծով նշանը։ [Համեմատել 48 նկարները](../game/verification/arda-worlds/bookcloth/index.html)։ Բացիր տեղական պատճենը դիտարկիչով և շարժիր բաժանարար գիծը։

Նախկին ստուգման 22 բացերը ծածկվել են։ Մեկ միլիմետր քայլով ավելի խիտ ստուգումը դեռ ցույց է տալիս 36 բաց գրադարանում ու 374-ը նավահանգստում։ Դրանք նույն եզրերի տարբեր դիրքերն են։ [Արդյունքները](../game/verification/arda-worlds/bookcloth/README.md) ներառում են նաև շարժվող կերպարի ուրվագծի փոքր փոփոխությունները։ Խաղի կանոններն ու պատսպարանների չափերը պահպանվել են։

**Nightfold**։ [Cinder Library-ում](http://127.0.0.1:5081/?world=cinder-library) ընտրիր **Skip trailer → Explore world → Fold moth**։ Գրքի թղթից ծալիր երկու ոսկե աստղով ցեցը, մանուշակագույն ապակիով շեղիր ԱԲ-ի ճառագայթն ու թռցրու ցեցին։ Հաշվիր տանիքների կլոր ոսկեգույն լապտերները։ [Գիրքը](../game/verification/arda-worlds/nightfold/story/after-wings.webp) · [Դիտել թռիչքը](../game/verification/arda-worlds/nightfold/replay/flight.webp) · [Պատասխանը](../game/verification/arda-worlds/nightfold/story/after-sent.webp)

Լուծումը՝ **Middle → Tilt glass → Fly → Three**։ Թևերը կարող ես ընտրել նաև հպումով կամ **1**, **2**, **3** ստեղներով։ Հին ուղին՝ **Find book five → Shelf → Four → Ring → Signal → Window → Send → Fold moth**։ Կրկնիր թռիչքը **Replay** կոճակով։ **Return to start**-ը վերադարձնում է սկզբնական դիրքն ու խոշորացումը։ [Փոքր էկրան](../game/verification/arda-worlds/nightfold/story/webgl-320-still-lanterns.jpg) · [Ստուգումներ](../game/verification/arda-worlds/nightfold/README.md)

**Skiff**։ [Saffron Tideworks-ում](http://127.0.0.1:5081/?world=saffron-tideworks) ընտրիր **Skip trailer → Explore world → Deliver case**։ Կլինիկայի բեռը պետք է նավակով հասցնես մյուս ափը։ Գտիր երկու սպիտակ գծով արկղը։ Սեղմիր դրա վրա կամ ընտրիր **1**, **2**, **3** ստեղներով։ Կռունկը բեռը կտեղափոխի նավակ։ Մինչև մեկնելը փակիր ԱԲ-ի տեսախցիկը։ [Ափը](../game/verification/arda-worlds/skiff/story/before-room.webp) · [Արկղերը](../game/verification/arda-worlds/skiff/story/after-skiff.webp) · [Դիտել առաքումը](../game/verification/arda-worlds/skiff/replay/crossing.webp)

Լուծումը՝ **Middle → Shutter → Sail**։ Եթե սկաները նկատի նավակը, ընտրիր **Shutter → Sail**։ **Replay** կոճակով կրկնիր անցումը, **Again**-ով սկսիր սկզբից։ Շարժումը նվազեցնելու դեպքում միանգամից կտեսնես յուրաքանչյուր քայլի ավարտը։ Հին ճանապարհն էլ բաց է՝ **Free the case → Locker → Badge → Two → Middle → Vane → Unlatch → Deliver case**։ **Return to start**-ը վերականգնում է սկզբնական դիրքն ու խոշորացումը։ [Փոքր էկրանի տեսքը](../game/verification/arda-worlds/skiff/story/webgl-320-still-cargo.jpg) · [Բացիկը](../game/verification/arda-worlds/skiff/story/webgl-1120-motion-postcard.png) · [Ստուգումները](../game/verification/arda-worlds/skiff/README.md)

**Wellmark**։ [Salt Archive-ում](http://127.0.0.1:5081/?world=salt-archive) ընտրիր **Skip trailer → Explore world → Mark well**։ ԱԲ-ն քարտեզից ջնջել է գյուղի ջրհորը։ Հետևիր տներից սկիզբ առնող ժանգագույն ջրանցքին։ Սեղմիր երեք օղակներից մեկի վրա կամ ընտրիր **1**, **2**, **3**։ Եթե կարմիր խաչ հայտնվի, սեղմիր **Retry**։ [Մինչև](../game/verification/arda-worlds/wellmark/story/before-room.webp) · [Քարտեզը](../game/verification/arda-worlds/wellmark/story/after-survey.webp) · [Ջրի վերադարձը](../game/verification/arda-worlds/wellmark/replay/village.webp)

Լուծումը աջ օղակն է՝ **Right** կամ **3**։ Ջուրը հասնում է գյուղ։ **Replay** կոճակով կրկնիր տեսարանը, **Again**-ով նորից ընտրիր օղակը, **Save postcard**-ով պահպանիր բացիկը։ Շարժումը նվազեցնելու դեպքում անմիջապես կտեսնես ավարտը։ **Return to start**-ը վերականգնում է սկզբնական դիրքն ու խոշորացումը։ Քարտեզին կարելի է հասնել նաև հին պատմությամբ՝ **Find the well → Wall → Fox → Case → Three → Rust → Mark well**։ [Փոքր էկրանի տեսքը](../game/verification/arda-worlds/wellmark/story/webgl-320-still-map.jpg) · [Բացիկը](../game/verification/arda-worlds/wellmark/story/webgl-1120-motion-postcard.png) · [Ստուգումները](../game/verification/arda-worlds/wellmark/README.md)

**Sunshower**։ [Rain Gardens-ում](http://127.0.0.1:5081/?world=rain-gardens) ընտրիր **Skip trailer → Explore world → Divert rain → Cross → Right → Water → Pink**։ Այգեպանները ձեռքի պոմպով ջուրը հասցրել են տնկարան։ Սեղմիր երեք տարբեր ծաղկի վրա կամ ստեղնաշարով ընտրիր համարները՝ օրինակ **3, 1, 5**։ Թիթեռը թռչում է ծաղկից ծաղիկ, իսկ այցելած ծաղիկների թվերը ոսկեգույն են դառնում։ [Մինչև](../game/verification/arda-worlds/sunshower/story/webgl-1120-before.jpg) · [Թռիչքը](../game/verification/arda-worlds/sunshower/story/webgl-1120-flight.jpg) · [Հետո](../game/verification/arda-worlds/sunshower/story/webgl-1120-complete.jpg)

**Replay → Pink**-ով նորից սկսիր։ Շարժումը նվազեցնելու դեպքում միանգամից կտեսնես թիթեռը ընտրված ծաղկի վրա։ Ցանկացած պահին կարող ես անցնել **Tray → Lift cloth** կամ վերադառնալ **Return to start**-ով։ Այս խաղը բացվում է միայն հետազոտման ռեժիմում։ [Փոքր էկրան](../game/verification/arda-worlds/sunshower/story/webgl-320-complete.jpg) · [Ստուգումները](../game/verification/arda-worlds/sunshower/README.md)

**Scallop**։ [Opal Viaduct-ում](http://127.0.0.1:5081/?world=opal-viaduct) սեղմիր **Skip trailer → Explore world → Light span**։ ԱԲ-ի ցուցանակին երկաթգիծն ամբողջական է։ Շրջվիր ու նայիր անձնակազմի նկարին։ **Turn → Cradle → Right → Three** ճանապարհով մետաղալարի վրայի ծիծեռնակը հերթով վառում է կամրջի երեք լապտերները։ [Մինչև](../game/verification/arda-worlds/scallop/story/lanterns-before.webp) · [Ընթացքում](../game/verification/arda-worlds/scallop/story/wire-after.webp) · [Հետո](../game/verification/arda-worlds/scallop/story/lanterns-after.webp)

Եթե հակառակ ուղղությամբ քաշես, սեղմիր **Retry → Right**։ **Replay**-ով կրկնիր անցումը։ Շարժումը նվազեցնելու դեպքում միանգամից կտեսնես վերջնական պատկերը։ **Return to start**-ով վերադարձիր սկզբնական դիրքին ու խոշորացմանը։ **Light span**-ը բացվում է նաև **Fly signal**-ի ավարտին։ [Փոքր էկրանի տեսքը](../game/verification/arda-worlds/scallop/kite/safe-320.jpg) · [Ստուգումները](../game/verification/arda-worlds/scallop/README.md)

**Afterrain**։ [Rain Gardens-ում](http://127.0.0.1:5081/?world=rain-gardens) ընտրիր **Skip trailer → Explore world → Divert rain**։ ԱԲ-ն ջուրն անջատել է, իսկ այգեպանները ձեռքի պոմպ են տեղադրել։ Գտիր փակ ելքը, պտտիր անիվը ոսկեգույն սլաքի ուղղությամբ և ջուրն ուղարկիր տնկարան։ Լուծումը՝ **Cross → Right → Water → Pink → Tray → Lift cloth**։ [Պոմպը](../game/verification/arda-worlds/afterrain/story/pump-after.webp) · [Ծաղկած տնկարանը](../game/verification/arda-worlds/afterrain/story/webgl-1120-motion-water.jpg) · [Ստուգումները](../game/verification/arda-worlds/afterrain/README.md)

Եթե անիվը սխալ ուղղությամբ պտտես, փորձիր **Retry → Right**։ **Replay**-ով կրկնիր ծաղկելու պահը։ Շարժումը նվազեցնելու դեպքում միանգամից կտեսնես վերջնական պատկերը։ **Return to start**-ով վերականգնիր դիրքդ ու խոշորացումը։ Նախորդ ուղին էլ բաց է՝ **Find tray nine → Lens → Wall → Low → Lift cloth**։ [Հին ուղու նկարները](../game/verification/arda-worlds/rainfold/art/index.html)։

**Sector atlas**։ Բոլոր 24 աշխարհներում խաղի օրագրից կարող ես համեմատել դեկտեմբերի 18-ի և նոր տեսարանները։ Յուրաքանչյուր աշխարհ ունի երեք դիտակետ։ [Ատլասի օրինակ](../game/verification/arda-worlds/glint/atlas/1120-opal-viaduct-front.jpg) · [Արդյունքներ](../game/verification/arda-worlds/glint/README.md)

Տերմինալը բաց պահիր ու բացիր [Saffron Tideworks-ը](http://127.0.0.1:5081/?world=saffron-tideworks)։ Առանց հաշվի ընտրիր **Skip trailer → Explore world → Field journal → Sector atlas**։ Ընտրիր աշխարհը և **Front line**, **Crew** կամ **AI**։ Տեղափոխիր բաժանիչը կամ սեղմիր **Then / Split / Now**։ **Visit view**-ով գնա նկարի դիտակետը։ Նույն աշխարհում վերադարձիր **Back to my spot**-ով, իսկ ուրիշ աշխարհ անցնելուց հետո՝ նախորդ աշխարհի անունով կոճակով։ Դիտակետերը հասանելի են նաև [փոքր էկրանին](../game/verification/arda-worlds/glint/atlas/320-rosevault.jpg)։

Օդապարիկը գտնելու համար նորից բացիր Opal Viaduct-ը և ընտրիր **Skip trailer → Explore world → Find the kite → Gate**։ **Z**-ով վերադարձիր 1× տեսքին։ **D**-ով շարժվիր աջ մինչև պատի ծայրը, հետո **W**-ով մոտեցիր [վահանակին](../game/verification/arda-worlds/rivetline/cabinet.jpg)։ **F**-ով մեծացրու պատկերը։ Շրջանցիր վահանակը՝ հակառակ երեսը տեսնելու համար։

Օդապարիկի պատմության համար ընտրիր **Return to start → Fly signal**։ Գտիր կոճի երկու անցքերին համապատասխան նշանը, նայիր քամու սլաքին ու ճանաչիր առագաստի պատկերը։ Լուծումը՝ **Gold → Vane → Fly → Right → Star**։ Եթե ձախ քաշես, պարանը կթուլանա։ Փորձիր նորից **Right**-ով։ **Return to start**-ը վերականգնում է սկզբնական դիրքն ու խոշորացումը։ **Fly signal**-ը հասանելի է նաև **Find the kite**-ի ավարտին։

Առանց սերվերի բացիր [ինտերակտիվ պատմությունը](../game/verification/arda-worlds/kitewire/index.html), [թռիչքի կադրերը](../game/verification/arda-worlds/kitewire/index.html#reply) կամ [հեռվից երևացող նշանները](../game/verification/arda-worlds/kitewire/index.html#controls)։ Խաղասենյակ մտնելու համար [գրանցվիր կամ մուտք գործիր](http://127.0.0.1:5081/account/?view=login)։ Հաստատման նամակը բացվում է տեղական փոստարկղից։ Սերվերը կանգնեցնելու համար սեղմիր **Ctrl+C**։

Այս էջի հղումները բացվում են 5081 պորտով։ Առանց `--port` նշելու գործարկիչն ընտրում է 5080-ը։ Եթե 5081-ն արդեն զբաղված է, ստուգիր [սերվերի վիճակը](http://127.0.0.1:5081/health) և [քարտեզների ցանկը](http://127.0.0.1:5081/api/worlds)։ Այլ պորտ ընտրելիս փոխիր նաև հղման պորտը։

**Տեղական տվյալներ։** GitHub-ից ստանում ես կոդը, նյութերը, թիմի դերերը, փաստաթղթերն ու ստուգումների արդյունքները։ Նախկին համակարգչի հաշիվները, խաղային առաջընթացը, բրաուզերի կարգավորումները, Codex-ի չատերն ու ավտոմատ առաջադրանքները պահոցի մաս չեն։ Windows-ում Python գործարկիչը պահում է տվյալները `%LOCALAPPDATA%\ARDA\local-game` պանակում, իսկ անմիջական .NET գործարկումը սովորաբար օգտագործում է `%LOCALAPPDATA%\PrismYard\full-game` պանակը։ Նույն տեղական պրոֆիլը պահելու համար շարունակիր նույն գործարկման եղանակով։ [Այլ տարբերակներ և ստուգումներ](TECHNICAL.md#verify-a-checkout)։

## Շարունակել աշխատանքը Codex-ում

Բացիր **ARDA** պանակը, որտեղ գտնվում են `AGENTS.md` և `tools`։ Նոր չատում կարող ես ուղարկել այս տեքստը։

> Կարդա AGENTS.md-ն, context/START-HERE.md-ն, context/DECISIONS.md-ի դեկտեմբերի 18-ի բաժինը և tasks/engineering/city-exploration.md-ի «Next in line» բաժինը։ Համադրիր Git-ն ու տեղական խաղը։ Սկսիր FROSTWHEEL-REPAIR-ից՝ հեծանիվների արհեստանոցից։ Հետո անցիր FROSTWHEEL-YARD-ին՝ դեպի բեռնաբակ։ Պահպանիր խաղի կանոնները, 24 աշխարհների պատմությունները, 22 քայլարշավները և ատլասի դիտակետերը։ Նոր նյութերում օգտագործիր հորինված տեղանուններ։ Ֆոնն ու քայլերը լուռ պահիր մինչև խաղացողը միացնի և հարգիր պահպանված կարգավորումները։ Ստուգիր երկու թիմերի հասանելիությունը, պատսպարումը, տեսանելիությունը, բոտերի երթուղիները և կատարողականը։ Նկարիր մինչ փոփոխությունն ու դրանից հետո։ Ստուգված խաղն ու կոնտեքստը միասին ուղարկիր GitHub։ Համակարգիր թիմը որպես CO և ամփոփիր հայերեն միայն այս չատում։

**Հաջորդ գործը։** Սկսիր **FROSTWHEEL-REPAIR**-ից։ [Արհեստանոցի մուտքից](../game/verification/arda-worlds/punchmark/workshop/entry.webp) կարմիր հեծանիվը լավ է երևում, իսկ [երրորդ կանգառից](../game/verification/arda-worlds/punchmark/workshop/turn.webp) այն գրեթե ծայրից է երևում։ Պատի վրա ցույց տուր՝ ինչպես են մարդիկ ԱԲ-ի արտադրամասից փրկված անվաճաղերով նորոգում բուժակների հեծանիվը։ **FROSTWHEEL-YARD**-ով շարունակիր դեպի [բեռնաբակը](../game/verification/arda-worlds/punchmark/workshop/exit.webp)։ Պահպանիր չորս կանգառները, աշխատասեղանի տեսարանը, շտապօգնության ոսկեգույն անիվն ու ձյան միջով անցնող ուղին։

**Saffron Tideworks-ի անկյունները։** [Մեկ միլիմետր քայլով ստուգումը](../game/verification/arda-worlds/homewake/edges/README.md) հաստատեց 374 դիրք մի ուղղությամբ և ևս 190՝ հակառակ կողմից։ Այդտեղ կրակոցը կանգնում է պատսպարանի սահմանին՝ առանց պատկերված մակերեսը հատելու։ Սերվերը բոլոր այդ դեպքերում կանխում է վնասը։ Ապագա փոփոխության ժամանակ ստուգիր բոլոր 6 874 բաց գծերն ու C8-ի 34 հարվածները։

**Salt Archive-ի շարժումը։** [C5-ի ու A2-ի փորձերում](../game/verification/arda-worlds/wellmark/README.md#movement) A2-ը շարունակելիս ուղին բացվում է 268-րդ քայլում։ Շարժման կոճակը 239-րդ քայլում բաց թողնելուց հետո կերպարն անցնում է ևս 30 սմ։ Այդ դեպքում ուղին բացվում է 313-րդ քայլում, իսկ կերպարը միանգամից կանգնեցնելու դեպքում՝ 314-րդում։

**Rain Gardens-ի տեսանելիությունը։** [Շարժման կադրերը](../game/verification/arda-worlds/sunshower/art/index.html) բացիր պահոցի տեղական պատճենից։ Երբ A7-ն ու C6-ը միասին են շարժվում, հարվածը գրանցվում է 11-րդ քայլում։ Fitter-ի մարմինը դիրքերի ուղիղ պատկերմամբ երևում է 12–13-րդ, իսկ շարժման հարթեցմամբ՝ 14–15-րդ քայլում՝ փորձարկված 101 ուղղությամբ։ [Համեմատություն](../game/verification/arda-worlds/sunshower/motion/sunshower-sight.json)։

**Opal Viaduct-ի եզրերը։** [Շարժման 56 նկարներում](../game/verification/arda-worlds/scallop/art/index.html) համեմատիր կերպարն ու նրա ձեռքի առարկան։ 27-րդ վահանակի 3 մմ փորձնական շերտը փոխել էր մարմնի ուրվագիծը 30 համեմատության ժամանակ։ Այն հանվել է։ [Բոլոր 91 կրակոցները](../game/verification/arda-worlds/scallop/native/after/room.json) պահպանել են նախկին արդյունքը։

**Rain Gardens-ի ստուգումը։** [92 կրակոցների ժամանակ](../game/verification/arda-worlds/afterrain/art/index.html) A6-ից C4-ին ծածկում են թիմակից A3-ն ու դարակը։ Կրակոցը թիմակցին անտեսում է։ A7-ից C6-ի դեպքում փոքր էկրանին տեսանելիությունը կախված է նաև կերպարից։ Պատսպարանի եզրը 10 մմ փոխելը Fitter-ի խնդիրը չլուծեց։ [Չափումները և սահմանափակումները](../game/verification/arda-worlds/afterrain/README.md)։ Խաղի կանոններն ու պատսպարանների չափերը պահպանվել են։

**Ստուգում նոր համակարգչում։** [Ատլասի վերջին ցուցակում](../game/verification/arda-worlds/bookcloth/atlas.json) կան 72 դիտակետ և 144 լուսանկարների SHA-256 արժեքները։ Nightfold-ից հետո երկու քարտեզ է փոխվել։ Cinder Library-ի `mapRevision`-ը սկսվում է `f1e6029f`-ով, իսկ Saffron Tideworks-ինը՝ `bacaa483`-ով։ Եթե հին տեսքն ես տեսնում, համեմատիր `git rev-parse HEAD origin/main` արդյունքները, ստուգիր `git status --short --branch`-ը և վերագործարկիր խաղը թարմացված պանակից։ Տեղական հաշիվներն ու դիտարկիչի կարգավորումները Git-ով չեն փոխանցվում։

**[Վեց պատսպարանների եզրերը](../game/verification/arda-worlds/rivetline/README.md)։** Հաստ ամրակները փորձի ժամանակ ծածկել էին հակառակորդին։ Լույսն ընդգծում է նախկին 135 գծերը՝ պահպանելով բոլոր 86 116 բաց գծերը և 20 148 ստուգված ուրվագծերը։ Այս նշումները չեն փոխում ֆիզիկան։

**[Opal Viaduct-ի նշանները](../game/verification/arda-worlds/kitewire/index.html#controls)։** Մոտ 37 մետրից ոսկեգույնն ու փիրուզագույնը տարբերվել են բոլոր 36 ստուգումներում։ 360 պիքսել լայնությամբ պատկերի վրա անցքերի քանակը հեռվից դեռ հուսալիորեն չի երևում։ Իրական հեռախոսով փորձարկումն առանձին է։

**[Cerulean Lift-ի լուսասյունը](../game/verification/arda-worlds/wickglass/index.html#controls)։** Նշվել է 44 սմ լայնությամբ հիմքը։ 10.5 սմ լայնությամբ սյունը նեղ է իր խաղային սահմաններից։ 36–39-րդ տակտերին A6-ի տեսադաշտում C8-ին ծածկում է A3-ը։ [Հաշվետվություն](../game/verification/arda-worlds/wickglass/README.md) · [Հրամաններ](TECHNICAL.md#wickglass-checks)։

**[Gull Hall](../game/verification/arda-worlds/gullwing/index.html)։** Փեղկերի մոտ 13 զույգի համար երկու ռեժիմներից յուրաքանչյուրում վերացվել է 128 խոչընդոտ։ [Չափումները](../game/verification/arda-worlds/gullwing/native/gullwing-navigation.json) պահում են նաև հին տարբերակի տվյալները։ [Նավակի պատմությունը](../game/verification/arda-worlds/breakline/index.html) առանձին է բացվում։

**[Rosevault-ի կարմիր թելը](../game/verification/arda-worlds/waymark/index.html)։** [Կայարանում](http://127.0.0.1:5081/?world=yerevan) ընտրիր **Explore world → Follow thread → Gold → Two → Train → Two → Star**։ **Station walk**-ով ժամագործի մոտով հասնում ես բրուտների նրբանցք։

**[Վերջին գնացքը](../game/verification/arda-worlds/bellflower/index.html)։** Ընտրիր **Call train → Four → Four → Orange → Board → Call box**։ **Send 3 → Turn → Turn** ուղին ցույց է տալիս, թե ԱԲ-ն որ ազդանշանն է ջնջել։ **Send 4 → 17** ընտրելուց հետո գնացքը պատասխանում է։ Այդտեղից նույնպես կարող ես ընտրել **Follow thread**։

**[Coil Market-ի նամակը](http://127.0.0.1:5081/?world=tokyo)։** Ընտրիր **Carry mail → 07 → Down → Left → Wings → Post → Umbrellas**։ [Պահարանի երեք անկյունները](../game/verification/arda-worlds/rivet/index.html#trace) համեմատիր երկու թիմերի տեսանկյուններից 36-րդ ու 37-րդ տակտերին։

**[Spindle Quay-ի պատմությունը](http://127.0.0.1:5081/?world=cape-town)։** Ընտրիր **Pass the scan → Sails → Canvas → Boat → Three → North → Right → Water**։ [Նավահանգստի նկարները](../game/verification/arda-worlds/tidemark/index.html) պահված են նախագծում։

**[Spindle Quay-ի ընդունիչը](../game/verification/arda-worlds/breakline/index.html#inspect)։** [Արևմտյան հենակից](../game/verification/arda-worlds/fender/index.html#trace) հետո մնացած 2 455 բացերը փակվել են։ Շարժման երկու տարբերակներից յուրաքանչյուրում 59 676 բաց կրակագծերը պահպանվել են։ Հին հենակի ռետինե շերտը 398-րդ տակտին եզրից 9 մմ ներս է։

**[Rime Ferry-ի ջրանցքը](../game/verification/arda-worlds/icewire/index.html)։** Դիտիչը բացվում է նաև առանց սերվերի։ Ընտրիր երկու ափերից մեկը կամ խաղացողի դիրքը, շարժիր բաժանարարը և համեմատիր մինչև ու հետո։ Երկու թիմերի դիրքերը, տեսանելիությունն ու ոտքերի տակ հատակի բարձրությունը պահպանվել են։ [Ստուգման հրամանները](TECHNICAL.md#icewire-checks) և [արդյունքները](../game/verification/arda-worlds/icewire/README.md) պահոցում են։

**[Լաստանավի բեռը](../game/verification/arda-worlds/seedwake/index.html#transmit)։** Դիտիչն աշխատում է նաև առանց սերվերի։ Համեմատիր բեռնման երկու հերթականությունները, կռունկը և անձնակազմի երեք լույսերը։ [Ստուգման հրամանները](TECHNICAL.md#seedwake-checks) ներառում են երկու թիմերի շարժումը, բոտերը և պատսպարումը։

**[Switchyard-ի զանգը](../game/verification/arda-worlds/bellcord/index.html#transmit)։** Դիտիչում առանց սերվերի կարող ես քաշել պարանը և տեսնել երեք պատասխանները։ [Cyan 7-ի և Amber 2-ի](../game/verification/arda-worlds/bellcord/ramps.html#72) թիրախները տեղերով փոխելիս առաջին տեսանելիության պահը 514-րդ քայլից տեղափոխվում է 121-րդը։ Եթե Amber 2-ը հարթակին հասնելուն պես կանգնի, այդ ուղղությամբ տեսագիծը կբացվի 515-րդ քայլին։

**[Parallax-ի նամակը](../game/verification/arda-worlds/sunletter/index.html#transmit)։** Դիտիչում առանց սերվերի կարող ես փորձել բոլոր 12 դիրքերը և համեմատել նախորդ ու նոր տեսքերը։ [Շարժման փորձի](../game/verification/arda-worlds/sunletter/ramps.html#74) ժամանակ Amber 4-ը հասնում է հարթակին 125-րդ քայլին։ Եթե շարունակի շարժվել, դեպի Cyan 7-ը տեսագիծը բացվում է 594-րդ քայլին, իսկ կանգնելու դեպքում՝ 597-րդին։

**[Kestrel-ի ազդանշանը](../game/verification/arda-worlds/highbeam/index.html#transmit)։** Կարող ես բոլոր ութ պատասխաններն էլ փորձել առանց սերվերի։ [Խոշորացված կադրերը](../game/verification/arda-worlds/highbeam/ramps.html#flash) ցույց են տալիս, թե ինչու է Cyan 7-ը տեսնում մեկ պիքսել երրորդ քայլին, իսկ ուղիղ տեսագիծը բացվում է յոթերորդին։ [Ստուգումների հրամանները](TECHNICAL.md#highbeam-checks)։ Հպումը փորձարկվել է Chrome-ի նմանակմամբ։ Իրական հեռախոսով ու արտաքին ցանցով դեռ պետք է ստուգել։

**[Tideglass-ի երկու երթուղիները](../game/verification/arda-worlds/ferryman/ramps.html#53)։** Cyan 5-ը դեպի B անցնում է 39 սմ ավելի երկար ճանապարհ, բայց տեղ է հասնում 2,12 վրկ շուտ։ [Անիվի մոտ](../game/verification/arda-worlds/ferryman/index.html#wheel) 11-րդ քայլին մարմնի կենտրոնն արդեն ծածկված է, ուրվագիծը մասամբ երևում է մինչև 14-րդ քայլը։ [Ստուգումների հրամանները](TECHNICAL.md#ferryman-checks)։ Հպումը փորձարկվել է Chrome-ի նմանակմամբ։ Իրական հեռախոսով ու արտաքին ցանցով դեռ պետք է ստուգել։

**[Coalclay-ի երկու թեքահարթակները](../game/verification/arda-worlds/rekindle/step.html)։** Ընտրիր **Amber shortcut**։ Cyan 5-ի դեմ Amber 7-ն արևելքից տեղ է հասնում 0.72 վրկ շուտ, իսկ խաղացողներն իրար տեսնում են 2.10 վրկ ուշ։ [Վառարանի համեմատություն](../game/verification/arda-worlds/rekindle/index.html#burn) և [ստուգումների հրամաններ](TECHNICAL.md#rekindle-checks)։ Հպումը փորձարկվել է Chrome-ի նմանակմամբ։ Իրական հեռախոսով ու արտաքին ցանցով դեռ պետք է ստուգել։

**[Breakwater-ի պահարանի եզրը](../game/verification/arda-worlds/sounding/step.html)։** 5-րդ քայլին A3-ը նշան է բռնում C2-ին, բայց հարվածը ստանում է պահարանի հետևի C1-ը։ 29-րդ քայլին հակառակ ուղղությամբ C1-ը փակում է իր թիմակցի տեսադաշտը։ Ընտրիր **Reverse → Without C1** և համեմատիր տեսարանները։ [Ութ քարտեզի համեմատություն](../game/verification/arda-worlds/sounding/visibility.html) և [ստուգումների հրամաններ](TECHNICAL.md#sounding-checks)։ Հպումը փորձարկվել է Chrome-ի նմանակմամբ։ Իրական հեռախոսով ու արտաքին ցանցով դեռ պետք է ստուգել։

**[Handline-ի առաջին վայրկյանը](../game/verification/arda-worlds/handline/step.html#sight)։** Ընտրիր C8 և A6 զույգը։ 28-րդ ու 36–38-րդ քայլերին C8-ի հարվածը ստանում է A3-ը։ Հակառակ ուղղությամբ 36–39-րդ քայլերին A3-ը փակում է թիմակից A6-ի տեսադաշտը, բայց հարվածը հասնում է C8-ին։ Երկու տարբերակներում էլ արդյունքը նույնն է։ [Ստուգումների հրամաններ](TECHNICAL.md#handline-checks)։ Հպումը փորձարկվել է Chrome-ի նմանակմամբ։ Իրական հեռախոսով ու արտաքին ցանցով դեռ պետք է ստուգել։

**[Goldleaf-ի առաջին վայրկյանը](../game/verification/arda-worlds/goldleaf/step.html#sight)։** Ընտրիր C1 և A6 զույգը։ 29–38-րդ քայլերին լիքը սենյակում հարվածը ստանում է A2-ը, որը 29-րդ քայլին դեռ չի երևում։ Նույնը եղել է նախորդ տարբերակում։ Պատն ու խաղի ֆիզիկան պահպանվել են։ [Յոթ քարտեզի համեմատություն](../game/verification/arda-worlds/goldleaf/README.md#recipient-visibility-across-maps) և [ստուգումների հրամաններ](TECHNICAL.md#goldleaf-checks)։ Հպումը փորձարկվել է Chrome-ի նմանակմամբ։ Իրական հեռախոսով ստուգումը դեռ բաց է։

**[Downbeat-ի առաջին վայրկյանը](../game/verification/arda-worlds/downbeat/step.html)։** Երկու դիրքից էլ նույն պատն է ծածկում հակառակորդին։ Cyan 6-ը և Amber 1-ը կարողանում են իրար դիպչել 13-րդ քայլից, Cyan 2-ը և Amber 1-ը՝ 14-րդից։ [Ստուգումների հրամանները](TECHNICAL.md#downbeat-checks)։ Հպումը ստուգվել է Chrome-ի նմանակմամբ։ Իրական հեռախոսով ստուգումը դեռ բաց է։

**[Quill-ի առաջին վայրկյանը](../game/verification/arda-worlds/quill/step.html#sight)։** Ընտրիր 5-րդ զույգը։ Նշանակետերը փոխելիս առաջին դիպչելու պահը 23-րդ քայլից անցնում է 47-րդին։ 6-րդ զույգի դեպքում խաղացողները կարող են իրար տեսնել հենց սկզբից, իսկ առաջին անգամ իրար դիպչում են միայն 11-րդ քայլին։ [Ստուգումների հրամանները](TECHNICAL.md#quill-checks)։ Սենսորային էկրանը փորձարկվել է Chrome-ի նմանակմամբ։ Իրական հեռախոսով ստուգումը բաց է։

**[Watchglass-ի առաջին վայրկյանը](../game/verification/arda-worlds/watchglass/step.html#sight)։** 5-րդ քայլին Amber 3-ը տեսնում է Cyan 2-ին, բայց կրակոցը դիպչում է պահարանի հետևում ամբողջովին թաքնված Cyan 1-ին։ Նախորդ տարբերակում էլ է այդպես։ Դիտիր տեսարանը պահարանով և առանց դրա։ [Ստուգումների հրամանները](TECHNICAL.md#watchglass-checks)։ Փոքր էկրանը ստուգվել է Chrome-ի նմանակմամբ։ Իրական հեռախոսով ստուգումը բաց է։

**[Watermark-ի առաջին վայրկյանը](../game/verification/arda-worlds/watermark/step.html#sight)։** Բացիր տեղական պատճենից։ Ընտրիր **Cyan 7**, 11-րդ քայլն ու **Without Cyan 4**։ Առանց թիմակցի Amber 2-ը կրկին երևում է։ Հակառակ ուղղությամբ Amber 2-ը նշան է բռնում Cyan 7-ին, բայց դիպչում է ավելի մոտ գտնվող Cyan 4-ին։ Այս վարքը երկու տարբերակում էլ նույնն է։ [Ստուգումների հրամանները](TECHNICAL.md#watermark-checks)։ Փոքր էկրանը ստուգվել է Chrome-ի նմանակմամբ։ Իրական հեռախոսով ստուգումը բաց է։

**[Splice-ի առաջին վայրկյանը](../game/verification/arda-worlds/splice/step.html#sight)։** Բացիր տեղական պատճենից։ Ընտրիր 3-րդ ու 4-րդ, հետո 45-րդ ու 46-րդ քայլերը։ Առաջին պահարանի մոտ կրակագիծը բացվում է, երկրորդի մոտ՝ փակվում։ Երկու թիմերի 32 երթուղիներն ու 3 904 կրակոցների արդյունքները նույնն են մնացել։ [Վերարտադրման հրամանները](TECHNICAL.md#splice-checks)։ Փոքր էկրանը ստուգվել է Chrome-ի նմանակմամբ։ Իրական հեռախոսով ստուգումը բաց է։

**[Fourfold-ի առաջին վայրկյանը](../game/verification/arda-worlds/fourfold/step.html#sight)։** Բացիր տեղական պատճենից։ Ընտրիր **Cyan 5**, հետո համեմատիր **Full room** և **Remove Cyan 1** տեսքերը։ Թիմակիցը ծածկում է Amber 3-ին, իսկ կրակոցը հասնում է նրան։ Կենտրոնի խիստ ստուգումը դեռ ցույց է տալիս նախկին 456 դիպուկ կրակոցը։ Արևմտյան անցման վրա դիպուկ կրակոց չկա։ [Ստուգման հրամանները](TECHNICAL.md#fourfold-checks)։ Իրական հեռախոսով ստուգումը դեռ բաց է։

**[Broadsheet-ի լուսանկարներն ու մեկնարկները](../game/verification/arda-worlds/broadsheet/index.html)։** Բացիր տեղական պատճենից։ Ընտրիր քարտեզը, բացիր **First clear line** աղյուսակն ու սեղմիր զույգի վանդակը։ [Առաջին վայրկյանի դիտարկման էջում](../game/verification/arda-worlds/broadsheet/step.html#sight) կարող ես հերթով կանգնեցնել խաղացողներից մեկին։ Երբ միայն Amber 7-ն է շարժվում, կրակի ուղին բացվում է 2-րդ քայլին, իսկ միայն Cyan 5-ի դեպքում՝ 22-րդին։ [Ստուգման հրամանները](TECHNICAL.md#broadsheet-checks)։ Իրական հեռախոսով ստուգումը դեռ բաց է։

**[Lampline-ի երթուղիներն ու կադրերը](../game/verification/arda-worlds/lampline/step.html)։** Բացիր տեղական պատճենից։ **Direction** ընտրացանկով փոխիր դիտման ուղղությունը։ Միմյանց նայելիս Cyan 7-ը հակառակորդին մասամբ տեսնում է 3-րդ քայլին, իսկ Amber 6-ը՝ սկզբից։ Կրակի ուղին բացվում է 7-րդ քայլին։ Բոլոր 5 244 համեմատություններում խաղացողների ուրվագծերը պահպանվել են։ [Ստուգման հրամանները](TECHNICAL.md#lampline-checks)։ Իրական հեռախոսով ստուգումը դեռ բաց է։

**[Flaskline-ի երթուղիներն ու կադրերը](../game/verification/arda-worlds/flaskline/step.html)։** Բացիր տեղական պատճենից։ 1,625 վայրկյան տարբերությունից 1,496-ը բացատրվում է միջանկյալ կետերի մոտ դանդաղելով։ Երկու թիմերի միջև ուղիղ տեսանելիությունը ստուգիր 13-րդ և 14-րդ կադրերում։ Ուղղված պարանը չի ծածկում խաղացողին։ 12 կադրում գունային հակադրությունը փոխվել է 0,92%-ից պակաս։ [Ստուգման հրամանները](TECHNICAL.md#flaskline-checks)։ Իրական հեռախոսով ստուգումը դեռ բաց է։

**[Eastwind-ի երկու ճանապարհները](../game/verification/arda-worlds/eastwind/step.html)։** Բացիր տեղական պատճենից, ընտրիր **Start → Play**։ Նույն մեկնարկից կապույտ գիծը ցույց է տալիս բոտի ընտրած ճանապարհը, դեղինը՝ արևելյան մուտքով տարբերակը։ Երկու կողմն էլ անցանելի են։ 32 փորձից 25-ում արևմտյան ուղու հաշվարկային արժեքն ավելի փոքր էր, յոթում՝ հավասար։ Բոտերի կանոնները պահպանվել են։ [Ստուգումների հրամանները](TECHNICAL.md#eastwind-checks)։ Ֆիզիկական հեռախոսով դեռ պետք է ստուգել։

**[Kilnthread-ի ստուգումները](TECHNICAL.md#kilnthread-checks)։** [128 մեկնարկից](../game/verification/arda-worlds/kilnthread/index.html#27) 78-ում առաջինը հասավ Amber-ը, 49-ում՝ Cyan-ը, մեկում՝ միաժամանակ։ Սա քայլքի ստուգում է։ 4 464 համեմատությունում ուրվագիծը պահպանվեց։ Փոքր էկրանի հարթեցումը միացնելիս երկու կադրում եզրի մեկական պիքսելի գունային տարբերությունը վերացավ։ Ֆիզիկական հեռախոսով դեռ պետք է ստուգել։

**[Switchyard-ի առաջին չորս կադրերը](../game/verification/arda-worlds/signalcord/step.html)։** Դիտիր երկու ուղղությունները 360, 378 և 432 մմ դիրքերում։ 360 մմ-ի մեկնարկը փակ է։ Մյուս երկուսում հարվածն անցնում է պաշտպանիչ վահանի կողքով ու հասնում սերվերի հաշվարկային շրջանին՝ առանց մոդելին դիպչելու։ Պահպանիր պողպատե եզրը և կրակոցի գործող կանոնները։ [Կրկնելու քայլերը](TECHNICAL.md#signalcord-checks)։

**[Rosevault-ի երկու շարժվող խաղացողները](../game/verification/arda-worlds/postbell/step.html)։** Երբ C5-ը կքանստած է, իսկ C1-ը շարժվում է աջ, A3-ի առաջին գույնը երևում է 5-րդ կադրում։ Մեկ թարմացման ուշացման դեպքում այն երևում է 10-րդ, բաց թողնելու դեպքում՝ 7-րդ կադրում։ Երեք դեպքում էլ 10-րդ կադրից տեսանելիությունը կայուն է։ Ամբողջ սենյակի թարմացումը բաց թողնելիս C3-ի երևացող դիրքը մինչև 30 սմ շեղվում է։ Հարվածը 0-րդ կադրից հասնում է A3-ին։ [Փորձը կրկնելու քայլերը](TECHNICAL.md#postbell-checks)։

**[Coil Market-ի առաջին 46 կադրերը](../game/verification/arda-worlds/hemside/step.html)։** Երկու խաղացողներն էլ կքանստած են։ +380 մմ դիրքում փոքր էկրանին հարթեցումը միացրած 14-րդ կադրում երևում է չորս թույլ պիքսել։ Հարթեցումն անջատած՝ այդ կադրում թիրախը չի երևում։ 16–39-րդ կադրերում թիրախը տեսանելի է երկու կարգավորումներով։ 36-րդ կադրից պահարանը փակում է հարվածի ճանապարհը։ Պահպանիր պողպատե եզրերն ու ռետինե հիմքը։ [Կրկնելու քայլերը](TECHNICAL.md#hemside-checks)։

**[Switchyard-ի առաջին քայլը](../game/verification/arda-worlds/twinfare/step.html)։** Պողպատե շերտով փակեցինք կռունկի ու ընթերցիչի միջև եղած նեղ բացվածքը։ C5-ից +432 մմ ուղղությամբ առաջին կադրի փայլն այլևս չկա։ Հակառակ կողմից թիրախը շարունակում է երևալ։ Առաջին երեք կադրերում C5-ից հնարավոր է հարվածել A5-ին, մինչդեռ վերջինս դեռ չի երևում։ Սա առանձին բաց խնդիր է։ [Ստուգման քայլերը](TECHNICAL.md#twinfare-checks)։

**[Coil Market-ի պահարանի եզրը](../game/verification/arda-worlds/foldline/step.html)։** Արևմուտք շարժվելիս բոլոր 31 դիրքերից C8-ը գոնե մի պահ երևում է։ Արևելք շարժվելիս մինչև 15-րդ կադրը չի երևում։ Պահարանի մետաղե պատի և ռետինե հիմքի միջով տեսանելիություն չենք գտել։ Տեսանելի եզրն ու բախման սահմանը փոքր տարբերություն ունեն։ Պահպանիր արևմտյան նեղ անցուղին, պաշտպանիչ եզրերը և +410 մմ ստուգիչ դիրքը։ [Ստուգման քայլերը](TECHNICAL.md#foldline-checks)։

**[Rosevault-ի ուշացած թարմացումները](../game/verification/arda-worlds/lastpost/step.html)։** C1-ի դիրքի մեկ թարմացումն ուշացրել ենք երկու կադրով, առանձին փորձով էլ բաց ենք թողել։ A3-ի պատկերը կայուն է դարձել մինչև երկու կադր ավելի ուշ։ Բոլոր 248 կենտրոնական կրակոցների ժամանակ հարվածը ստացել է A3-ը։ [Ստուգման քայլերը](TECHNICAL.md#lastpost-checks)։

**[Switchyard-ի արդյունքը](../game/verification/arda-worlds/flagman/step.html)։** Երկու տարբերակներում էլ A5-ը C5-ին տեսնում է սկզբից։ Հակառակ ուղղությամբ 432 մմ շեղման դեպքում փոքր էկրանին պատկերը երկու կադրով կորչում է և երրորդից կայուն է։ 360 մմ շեղման դեպքում մեկնարկային դիրքից հարվածը փակ է, բայց արևելք շարժվելու առաջին իսկ քայլից բացվում է։ [Փորձարկման քայլերը](TECHNICAL.md#flagman-checks)։

**[Rosevault-ի նոր չափումը](../game/verification/arda-worlds/sidelight/step.html)** ցույց է տալիս, թե երբ է A3-ը երևում C5-ին, երբ C1-ը մի կողմ է քայլում։ Երկու ուղղությամբ 248 փորձից յուրաքանչյուրում հարվածը ստացել է A3-ը։ Նրա տեսանելիությունը փոխվել է շարժման ընթացքում։ [Լուսանկարներում](../game/verification/arda-worlds/sidelight/index.html) համեմատիր տոմսի կնիքն ու սկաների երկու կողմերը։

**[Switchyard-ի արևելյան պատնեշը](../game/verification/arda-worlds/turnback/README.md)** երկու ծայրից երկարել է 5-ական սմ։ Երկու ուղղությամբ փակվել է 360 մմ շեղմամբ կրակագիծը։ 378 ու 432 մմ շեղումներով կրակոցները դեռ հասնում են հակառակորդին։ Պահպանվել են բոլոր 32 մոտեցումները, 68 վերադարձներն ու երկու պարեկների տասներորդ հատվածի 494 տակտը։ [Երկու մասով տարբերակը](../game/verification/arda-worlds/turnback/switchyard-alternatives.json) այդ հատվածը կրճատում էր 27 տակտով։

**[Rosevault-ի չվացուցակի մոտ](../game/verification/arda-worlds/bobbin/README.md)** երկու կողմն էլ փորձարկվել է ստեղնաշարով և հպումների նմանակմամբ։ Բացիր [դիրքերի համեմատությունը](../game/verification/arda-worlds/bobbin/centre.html) ու հերթով հեռացրու C1 և A3 խաղացողներին։ Կենտրոնի ութ կրակոցը դեռ դիպչում է A3-ին։ C5-ից նրան ծածկում է C1-ը։ Լրացուցիչ պատնեշը կխանգարի տան անցմանը, մեկնարկային դիրքին կամ C5-ի ճանապարհին։ Իրական հեռախոսով ստուգումը դեռ բաց է։

**[Coil Market-ի պահարանի մոտ](../game/verification/arda-worlds/sightglass/README.md)** առաքիչի կողմը նշված է բանալիով, ԱԲ-ի կողմը՝ աչքով։ 54 կրակոցը դեռ կարող է դիպչել չերևացող C8 խաղացողին։ 23 դիրքում A1 խաղացողին հեռացնելիս թիրախի մի մասը երևում է, իսկ մյուս 31-ում այն ծածկում է պահարանը։ Միայն ներկը հանելը չօգնեց։ Հիմքը հանելիս որոշ դեպքերում երևում է միայն ստվերը։ Պահպանիր արևմտյան նեղ անցման 0,4 մմ ազատ տարածքն ու 44 մմ պաշտպանիչ եզրը։ [Տեսանելիության ստուգում](../game/verification/arda-worlds/sightglass/corner.json)։ Իրական հեռախոսով ստուգումը դեռ բաց է։

**[Rime Ferry-ի բեռնատեղերում](../game/verification/arda-worlds/catkin/README.md)** մեկ ու երկու սպիտակ գծերը նույնն են, ինչ տնկարանի սկուտեղներին և ձեռքի լծակի կողքին։ [Համեմատիր նկարները](../game/verification/arda-worlds/catkin/index.html)։ Բարձր տերևներով տարբերակը ծածկում էր խաղացողին, դրա համար նշանները դրել ենք սկուտեղների երեսներին։ Կամրջի կենտրոնից դեղին սյունը փակում է ընդունիչը։ Կես մետր կողքից երևում են բոլոր երեք ազդանշանները։ Փորձարկվել են համակարգիչը և փոքր էկրանի հպումների նմանակումը։

**[Glaze Circuit-ի վեց կանգառներում](../game/verification/arda-worlds/seedling/README.md)** հետևիր նույն ճաքած ամանին՝ մեքենայի կարմիր խաչից մինչև կանաչ ծիլերը։ [Համեմատիր հին ու նոր պատկերները](../game/verification/arda-worlds/seedling/index.html)։ Երկու թիմերը կանգնած ու կքանստած անցել են ուղին երկու ուղղությամբ։ Արհեստանոցի դռան մոտ փորձարկման ծրագրի [նույն շրջանցումը](../game/verification/arda-worlds/seedling/glaze-return.json) պահպանվել է։ Իրական հեռախոսով ստուգումը դեռ բաց է։

**[Resonance-ի նոր շրջայցում](../game/verification/arda-worlds/backbeat/README.md)** երաժիշտների ռադիոն հինգ նոտա է փոխանցում, իսկ մեքենան հաշվում է միայն չորսը։ Լարը շրջանցում է սեղմակը և հինգերորդ զարկը հասցնում ալեհավաքին։ Նավի վրա նորից տեսանելի են բոլոր հինգ նշանները։ [Համեմատիր լուսանկարները](../game/verification/arda-worlds/backbeat/index.html)։ Մեկնարկային չորս ուղղությամբ հակառակորդին դեռ հնարավոր է դիպչել։ [Դեպքերը նույնն են, ինչ նախորդ տարբերակում](../game/verification/arda-worlds/backbeat/resonance-opening-damage.json)։

**[Frostwheel-ի նոր շրջայցում](../game/verification/arda-worlds/snowline/README.md)** բուժկետի անիվը փողոցով գնալիս կորում է տեսադաշտից։ Երեք սպիտակ խաչերն ու ոսկեգույն սլաքները ցույց են տալիս ճանապարհը։ Շուկայի մուտքի մի կողմում բուժաշխատողների հեծանիվն է, մյուսում՝ խցանված մամլիչը։ [Տես լուսանկարները](../game/verification/arda-worlds/snowline/index.html)։ [Երթուղու 24 փորձերում](../game/verification/arda-worlds/snowline/trail.json) շուկայի և արհեստանոցի դռները, ինչպես նաև առաջին տասը աստիճաններն անցանելի են երկու ուղղությամբ։

**[Dyer’s Cut-ի նոր շրջայցում](../game/verification/arda-worlds/indigo/README.md)** տառեղի ոտքերի տակ երեք կանաչ շեղանկյուն կա։ Նույն զարդանախշով կտորը ծածկում է երրորդ կժի կնիքը։ Դրա համար հաշվիչը միայն երկու կաթիլ է գրանցում։ [Համեմատիր լուսանկարները](../game/verification/arda-worlds/indigo/index.html)։ Երկու թիմերի համար ստուգվել են տների մուտքերը, թաքստոցն ու անցումը։ Մեկնարկային որոշ դիրքերից դեռ հնարավոր է դիպչել հակառակորդին։ [Նախորդ տարբերակի համեմատ նոր դեպքեր չկան](../game/verification/arda-worlds/indigo/damage.json)։

**[Cerulean Lift-ի նոր շրջայցը](../game/verification/arda-worlds/switchback/README.md)** սկսվում է օգնության արկղից։ Շուկայի երկու նկարազարդ սալիկներից հետո երևում է վերելակի արգելակը։ Երեք ոսկեգույն նշաններով ճանապարհը տանում է դեպի հրապարակ։ [Սանդուղքի 18 փորձերը](../game/verification/arda-worlds/switchback/stairs.json) անցել են նույն հետագծով, ինչ նախկին տարբերակում։ Աջ եզրին լապտերն է։ Միջին ուղով կարելի է անարգել բարձրանալ ու իջնել։

**[Breakwater-ի նոր շրջայցը](../game/verification/arda-worlds/keel/README.md)** նավամատույցի շենքի չորս նշաններով ցույց է տալիս, թե ինչպես են նավավարները խմելու ջուր հասցնում՝ շեղելով սկաները։ Պահպանել ենք նախկին պատսպարումն ու երկու թիմերի ուղիները։

**[Coil Market-ի 54 հարվածները](../game/verification/arda-worlds/pinwheel/remaining.json) դեռ բաց են։** [Ամրակի երկայնական փորձերից](../game/verification/arda-worlds/keel/coil-trials.json) անցումը պահպանող տարբերակը ոչ մի նոր հարված չփակեց։ Մեկ լրացուցիչ հարված փակող տարբերակները փոխեցին չորս երթուղի։ Մի երկարացրու ամրակը նույն ուղղությամբ։ [Pinwheel-ի նկարներն ու ստուգումները](../game/verification/arda-worlds/pinwheel/README.md)։

**[Coil Market-ի նախորդ՝ Winder ստուգումը](../game/verification/arda-worlds/winder/README.md)։** Պահարանի 44 մմ լայնությամբ հենակը փակեց A2-ից կքանստած C2 ուղղությամբ 12 հարված։ [Նոր նկարները](../game/verification/arda-worlds/winder/index.html) բացիր նաև առանց համացանցի։ Լիքը սենյակում երկու չափերով էլ թիրախը չէր երևում մնացած 90 հարվածի դեպքում։ A8 → C8 ուղղությամբ 56 դեպքից 19-ում միայն A1 թիմակցին հեռացնելը բավարար էր տեսանելիությունը գոնե մեկ չափով վերականգնելու համար։ [Փոքր պահարանի 33 փորձերը](../game/verification/arda-worlds/winder/pilot.json) փոխեցին անցման ճանապարհները։ Պահպանիր առկա չափերը, մինչև նոր տարբերակը անցնի շարժման ստուգումները։

**[Ink Junction-ի արդյունքները](../game/verification/arda-worlds/carbonleaf/README.md)։** Հարթեցումը միացնելիս 360 × 204 չափով բոլոր [25 խնդրահարույց դիրքերում](../game/verification/arda-worlds/carbonleaf/ink-sightlines.json) թիրախի գոնե մեկ պիքսել երևում է։ Որոշ տարբերություններ աչքով դժվար է նկատել։ Հարթեցումը լռելյայն անջատված է։ Ուղղահայաց դիրքում այս քարտեզը պահպանում է սկզբնական պատկերը։ [Խաղի ընթացքում էկրանը շրջելու ստուգումը](../game/verification/arda-worlds/carbonleaf/ink-match.json) կատարվել է բոտի հետ։

**[Reedline-ի շրջադարձի ստուգումն ավարտված է](../game/verification/arda-worlds/brinefall/reedline-contact.json)։** Ճանապարհի ուղղությամբ նայելիս երկու խաղացողներն էլ հին տարբերակի 20 կադրի ընթացքում չէին տեսնում հակառակորդին։ 63 մմ փորձնական թիթեղը վերադարձրեց ընդամենը երկու կադր։ Պահել ենք ջրահեռացման խողովակը։ [Համեմատական նկարներ](../game/verification/arda-worlds/brinefall/reedline-contact.jpg)։

**[Saffron Tideworks և Cinder Library](../game/verification/arda-worlds/loomlight/README.md)։** Հարթեցումը սկզբում անջատված է։ WebGL-ի դեպքում այն գործում է մինչև 480 × 1024 խաղային պիքսել չափով։ 360 × 204 չափով Saffron-ում պիքսելներ վերադարձան 35 բացակայող թիրախից 25-ի դեպքում։ [Մնացած 10-ը](../game/verification/arda-worlds/loomlight/colour-a7-c5.png) A7 → C5 ուղղությամբ են։ Cinder-ում 540 փորձից թիրախը երևաց բոլորում։ Որոշ ուրվագծեր թույլ են, իսկ լրացուցիչ մշակումը ժամանակ է պահանջում։ Իրական հեռախոսով ստուգումը դեռ առջևում է։ Ֆոնն ու քայլերը լռելյայն անջատված են։

**[Breakwater-ի ամրակի 29 դիրքերը](../game/verification/arda-worlds/keel/fin-trials.json)** փոխեցին բոտերի առնվազն երկու մոտեցում։ Նախկին պատսպարմամբ [յոթ նեղ տեսագծերում](../game/verification/arda-worlds/keel/quay-pixels.json) պահպանվել է թիրախի վերջին պիքսելը։

**[Switchyard-ի արևելյան կողմը](../game/verification/arda-worlds/fenders/east.json) դեռ խոցելի է։** Փորձնական երկարացումն ամեն ծայրից 5 սմ ավելացնելով փակեց 88 հարված, բայց 37,8 և 43,2 սմ շեղումները դեռ բաց են։ Երկու մասից պատնեշը փակեց բացվածքը, սակայն երկու թիմերի բոտերի 10-րդ հատվածը կրճատվեց 494 քայլից մինչև 467։ Խաղում մնացել է նախորդ տարբերակը։ Պահպանիր 32 մոտեցումները, 68 վերադարձներն ու հակառակ ուղղությամբ քայլքի ճշգրիտ ուղին։

**Rosevault-ում ութ ուղիղ հարված դեռ հասնում է սաթագույն 3-րդին։** [Թիմակիցն է ծածկում տեսադաշտը](../game/verification/arda-worlds/waybill/after-centre-controls.jpg)։ Երկնագույն 1-ինին հանելիս 3-րդը երևում է, իսկ ստացած վնասը մնում է նույնը։ Նրան կես մետր տեղափոխելու փորձը 64 կրակոց փոխանցեց սաթագույն 7-րդին։ Մեկնարկները մնացին տեղում։ Անփոփոխ պահիր ժամագործի մոտով դեպի բրուտների նրբանցք տանող ուղին, տան երկու մուտքերն ու խաղացողի ընտրած ձայնը։

[Հիմնադրի որոշումներ](DECISIONS.md) · [Աշխատանքների հերթ](../tasks/engineering/city-exploration.md#next-in-line) · [Թիմի դերեր](../tasks/engineering/active-roster.md) · [Team Desk](../plugins/team-desk/skills/team-desk/SKILL.md) · [Երկու խաղացողի փորձեր](RESIDENTIAL-MULTIPLAYER.md) · [Քաղաքների ուղեցույց](CITIES.md)։

## Խաղի կառավարումը

Լոբբիում և ռաունդում հասանելի են հիմնադրի ընտրած 17 հրազենն ու չորս Chroma դանակները։ Մեկնարկային զենքը M4A4-ն է։ **Open loadout** ընտրացանկից կարելի է վերցնել նաև AWP-ն ու AK-47-ը։ AWP-ով մկնիկի աջ կոճակը պահելիս միանում է 3× նշանոցը։ WASD-ով շարժվելիս պահիր **Shift**՝ վազելու համար, կամ **Ctrl / C**՝ կքանստելու համար։ **K**-ն ընտրում է Chroma Crescent-ը։ Դանակը մեծացնում է շարժման արագությունը 18 տոկոսով։ Միջավայրի ձայնն ու քայլերը լռելյայն անջատված են։ [Երկու խաղացողի կադրեր](../game/verification/arda-web/equipment-and-movement/player-views.jpg) · [Չափումներ](../game/verification/arda-web/equipment-and-movement/yerevan.json)։

Լոբբիի հղման վերջում `?world=` պարամետրով կարելի է անմիջապես ընտրել 24 աշխարհներից ցանկացածը։ [Երևան](http://127.0.0.1:5081/?world=yerevan) · [Քեյփ Թաուն](http://127.0.0.1:5081/?world=cape-town) · [Kiln Arcade](http://127.0.0.1:5081/?world=kiln-arcade)։

## Frontlines · 24 մարտական քարտեզ

Բացիր [լոբբին](http://127.0.0.1:5081/), ընտրիր քարտեզ, ապա **Explore world → Visit front line → Visit crossing**։ Անցման մոտ քայլիր ուղիղ կամ **Other side**-ով անցիր մյուս ծայրը։ **First side**-ը վերադարձնում է սկզբնական կողմը։ **Visit machine** կամ **Visit outpost** կոճակը տանում է երրորդ կանգառ։ **Return to start** կոճակով վերադառնում ես նույն դիրքին, դիտանկյանն ու խոշորացմանը։ Կանգառների միջև ակնթարթային տեղափոխումը գործում է միայն շրջայցի ժամանակ։ Մարտական ընտրացանկի ու նոր շրջայցերի 24 անունները հորինված են։ Հին ցուցանակները, օրագիրն ու նախկին հղումները պահպանված են։ **Settings** բաժնում առանձին միացվում են միջավայրի ձայներն ու սեփական քայլերը։ Սկզբում երկուսն էլ անջատված են։ Անցման երկու կողմերից **Cover view** կոճակը տանում է տվյալ քարտեզի պատսպարանի մոտ։ Յուրաքանչյուր կանգառից **District view** կոճակով անցիր լայն դիտակետին։ **Back to route**-ը վերականգնում է դիրքը, խոշորացումն ու հուշումը։

24 քարտեզներում կա պատսպարման 149 հատված։ Յուրաքանչյուր քարտեզ ունի մեկ բարձր անցում, երկու թեքահարթակ և գետնով շրջանցիկ ուղի։ [Wayfinder-ի 12 288 ուղիղ կրակոցներից](../game/verification/arda-worlds/winder/edge-survey.json) ոչ մեկը չդիպավ ընտրված թիրախին, բայց ութը Rosevault-ում վնասեցին մեկ այլ հակառակորդի։ Ստուգիր բոլոր մասնակիցների առողջությունն ու զրահը։ Կողքից խոցելի դիրքեր դեռ կան։

**Saffron Tideworks**-ում բուժկետի ճախարակը ծածկում է երկու նախկինում տեսանելի մեկնարկային զույգերը։ **Kiln Arcade**-ի ձուլարանի սայլակը կանգնած է կենտրոնական ուղուց դուրս։ Այն փոխում է շարժվելիս առաջին հանդիպման պահը։ Երկու մեկնարկային զույգերը շարունակում են տեսնել իրար։

**Salt Archive**-ում արևային վահանակների նոր դասավորությունը նույն 20 կադրում գրաֆիկական քարտին ուղարկվող գագաթների թիվը կրճատեց 960-ով, իսկ առանց multi-draw-ի՝ 23 808-ով։ Քարտեզի եզրերից արված լրացուցիչ կադրերում այդ թիվն աճել է։

**Crew mark** կոճակը մարդկանց հենակետում ցույց է տալիս հենց այդ վայրի նշանը։ 12 քարտեզում այն առաջին կանգառում է, մյուս 12-ում՝ երրորդ։ **2×** կոճակով մոտիկից նայիր նշանին։ **Save postcard** կոճակով պահիր նկարը։ **Back to route** կոճակով վերադարձիր հին դիրքին։ [Kiln Arcade-ի սայլակի բաց սալիկները](../game/verification/arda-worlds/enamel/kiln-contrast-north.jpg) երկու կողմերից ավելի տեսանելի են դարձրել առջևում կանգնած ու կքանստած խաղացողներին։

**Machine log** կոճակը մեքենայի մոտ բացում է այդ քարտեզի սարքի ցուցմունքն ու պատմությունը։ Մեքենան ու մարդկանց հենակետը շրջայցի տարբեր ծայրերում են։ **2×** կոճակը մոտեցնում է վահանակը։ **Back to route** կոճակը վերադարձնում է սկզբնական դիրքը, խոշորացումն ու հուշումը։

**Switchyard**-ում երկու պատնեշները 20 սմ լայնացել են դեպի ռելսը։ Չորս զույգերը սկզբում տեսնում են իրար, բայց շարժման ութ փորձերում անընդհատ տեսանելի մնալու ընդհանուր ժամանակը կրճատվեց 17,7 տոկոսով։ Երկու թիմերից յուրաքանչյուրն առաջինը հասավ անցմանը 128 փորձից 64-ում։ **Breakwater**-ում քարշակի կողքին սանդուղքի նոր կափարիչ կա։ **Coil Market**-ի մեքենայի ներսից հեռացվել է 67 չերևացող մակերես։

**Rosevault**-ում կայարանի յոթ պատնեշները տարբեր են։ **Cover view** կոճակով կտեսնես չորսին կանգ առած ժամացույցն ու պղնձալարով միացված ռադիոն։ Նախկին պատսպարումների սահմանները պահպանվել են։ **Opal Viaduct**-ում կամրջի տակ նոր պահարան է տեղադրված։ Կենտրոնական անցումն ազատ է։ Նշված երթով շարժվող առաջին զույգն իրար տեսնում է 0,47 վայրկյան՝ նախկին 2,28-ի փոխարեն։ Մեկնարկին նրանք դեռ տեսնում են իրար։

**Կայարանի շրջայց։** Rosevault-ի ցուցանակը կարդացվում է երկու ուղղությունից։ **Cover view** կոճակից հետո **Next sign** կոճակով անցիր ժամացույցից դեպի ցուցանակ, չվացուցակ, փոխարկիչներ, ճամպրուկներ, տոմսարկղ, դակիչ ու տեսախցիկ։ **Clock relay** կոճակը վերադարձնում է ժամացույցի մոտ։ **Back to route** կոճակը պահպանում է նախորդ դիրքն ու խոշորացումը։ Հակառակ կողմից դիտելու համար նախ ընտրիր **Other side**, ապա՝ **Cover view**։ Սրանք միայն ազատ շրջայցի կանգառներ են։

**Լաստանավի ազդանշանը։** Սածիլները մնացել են ջերմամեկուսացված երկու արկղերում։ Ընդունիչից հետևիր երեք սաթագույն գծերին։ ԱԲ-ն փակել է ջրարգելակը։ Նավամատույցից երևում է սպասող նավը՝ երկու ոսկեգույն ծխնելույզներով։ **Back to route** կոճակը վերականգնում է անցման ընտրված կողմն ու խոշորացումը։

**Նավամատույցն ու վառարանները։** [Rime Ferry](http://127.0.0.1:5081/?world=stockholm) քարտեզում անցումից ընտրիր **Visit outpost → Crew mark → Both banks**։ Սածիլների հետևում երևում է մյուս ափի ընդունիչը։ **Winter ferry** կոճակով վերադարձիր նախկին դիրքին։ [Coalclay](http://127.0.0.1:5081/?world=gyumri) քարտեզում կավե անոթները բրուտների մեքենայի մեջ են։ Անցումից ընտրիր **Visit machine → Machine log → Cold kilns**։ Կամրջից 2× խոշորացմամբ էլ երևում են երեք կողպված դռները։ **Power diversion** կոճակը վերադարձնում է հոսանքի վահանակի մոտ ու վերականգնում խոշորացումը։

**Տպամամուլն ու հաղորդիչը։** [Ink Junction](http://127.0.0.1:5081/?world=melbourne) քարտեզում **Visit front line**-ից ընտրիր **Machine log → On air**։ Ժամացույցի տակ երևում են ԱԲ-ի երկու բարձրախոսներն ու լուսատախտակը։ **Print embargo** կոճակով վերադարձիր վահանակին։ Անցումից այն կողմ՝ **Visit outpost → Crew mark → Delivery lane** ճանապարհով, կտեսնես ձեռքի տպամամուլը։ Փնտրիր նույն կարմիր շեղանկյունը թերթի և պատի երեք հայտարարությունների վրա։ Երկու դիտակետերն էլ պահպանում են նախկին դիրքն ու խոշորացումը։

**Սայլագործի բակի շրջադարձը։** Coalclay-ի դարպասի մոտ կանգ առնողը փորձարկման ծրագիրն էր։ Միջանկյալ կետերին 6 մմ ազատ տեղ թողնելը լուծեց խնդիրը։ Խաղի բոտերի բոլոր 12 փորձերն ավարտվեցին։ Շարժման ֆիզիկան չի փոխվել։ [Փորձերի արդյունքները](../game/verification/arda-worlds/carbon/coalclay-turn.json)։

**Շուկայի բուժկետը։** [Frostwheel-ում](http://127.0.0.1:5081/?world=montreal) շուկայի տանիքի անիվն ու բուժարկղի փականն ունեն նույն ոսկեգույն անվաճաղերը։ **Market stoops** դիրքից 1× խոշորացմամբ երկուսն էլ երևում են։ Մյուս կողմից մոտեցիր **Visit front line → Visit crossing → Visit machine → Machine log → Rescue steps** ճանապարհով։ Մամլիչի խցանված գլխիկի տակ մնացել են չորս դատարկ կաղապարներ։ **Press cycle** կոճակը վերականգնում է դիրքն ու խոշորացումը։

Մամլիչից մինչև բուժկետ տանող 59 մետրն անցել ենք երկու ուղղությամբ, երկու թիմով, կանգնած ու կքանստած։ Բոլոր ութ դռներն անցանելի են։ Բեռնման 04 կետը խաղադաշտի սահմանից դուրս է։ Բուժարկղի կապը կարճացնելուց հետո խաղացողի տեսանելի ուրվագիծը համընկավ բոլոր 72 ստուգումներում։ [Երթուղիները](../game/verification/arda-worlds/spindle/frostwheel-return.json)։

**Հինգ զարկ ու չորս ազդակ։** [Resonance-ում](http://127.0.0.1:5081/?world=rio-de-janeiro) երաժիշտների ռադիոյի հինգ ոսկեգույն նշանները կրկնվում են աշտարակի և ծովում կանգնած նավի վրա։ ԱԲ-ի պատասխանը չորս նույնական ազդակ է։ Երեք բարձրախոսից միայն միջինի ցուցիչն է վառվում։ Տարբերությունը երևում է նաև անջատված ձայնով։

**Visit front line → Machine log → Centre strip** ճանապարհով տեսնում ես բարձրախոսները։ Առաջին կանգառից ընտրիր **Visit crossing → Visit outpost → Crew mark → Radio lane**։ 1× դիրքից երևում են աշտարակն ու ռադիոն միասին։ 2× դիրքից երևում են հինգ ստեղները։ Նավը տեսնելու համար ափապատի մոտից նայիր դեպի ծովը։ Նավը խաղային սահմանից դուրս է։ [Երթուղիները](../game/verification/arda-worlds/cadence/resonance-return.json)։

**Կանգնած վերելակը։** [Cerulean Lift-ում](http://127.0.0.1:5081/?world=lisbon) ԱԲ-ի կարմիր արգելակը սեղմել է ճոպանը։ Բեռնակիրները բուժկետի իրերը տանում են աստիճաններով։ Կարմիր խաչի տակ երեք ոսկեգույն աստիճան կա։ Նույն նշանը փնտրիր վիրակապերի վրա։

**Visit front line → Machine log → Brake drum** կետից նայիր թմբուկին։ Վերադարձիր **Lift brake → Back to route** ճանապարհով։ Առաջին կանգառից ընտրիր **Visit crossing → Visit outpost → Crew mark → Clinic pulleys**։ 2× դիրքում բարձրանում է միայն տեսախցիկը։ **Lift steps** կոճակը վերադարձնում է նախորդ կետին։ [Երթուղիները](../game/verification/arda-worlds/hoist/cerulean-return.json)։

Dyer’s Cut-ի երկու տարբերակում նույն ժամանակային քայլերով ստացանք նույն արդյունքը։ Չորս փորձից երկուսում կրակեցին երեք բոտերն էլ, մյուս երկուսում՝ երկուսը։ Հին խաղի ժամանակային քայլերը չեն գրանցվել։ Բոտերի վարքը չենք փոխել։

**Երկրորդ կյանք՝ ճաքած թասին։** [Glaze Circuit-ում](http://127.0.0.1:5081/?world=seoul) ԱԲ-ի տեսակավորող սարքը մերժում է կապույտ եզրով թասը։ Աճեցնողները ոսկեգույն կարով վերականգնել են թասը ու դրա մեջ բույս են աճեցնում։ Նախկին ներկատան պատին սածիլներով պատուհաններ են բացվել։

**Visit front line → Crew mark → Seed tray** կետում 2× դիրքով երկու կապույտ շեղանկյունների միջև երևում է ոսկեգույն կարը։ Ընտրիր **Sprouting bowl → Back to route**։ Ապա անցիր **Visit crossing → Visit machine → Machine log → Sorting belt** ճանապարհով։ Կարմիր X-ի տակ փնտրիր մուգ ճաքը։ **Reject lane** կոճակով վերադարձիր նախորդ կետին։

[Չորս շրջայցերից](../game/verification/arda-worlds/sprout/glaze-return.json) երկուսում կքանստած շարժման փորձարկիչը ստուդիայի հյուսիսային դռան մոտ մեկ անգամ վերահաշվեց ճանապարհը։ Խաղի բոտերն անցան դռնով երկու ուղղությամբ առանց վերահաշվարկի։ Cerulean Lift-ում հեռացրինք պատի ներսում մնացած ութ մակերես։ [Համեմատությունը](../game/verification/arda-worlds/sprout/clinic-cost.json)։

**Ոսկեկնիք նամակը։** [Coil Market-ում](http://127.0.0.1:5081/?world=tokyo) երկու կապույտ ազդանշանների միջև կարմիր բռնակները պահում են նամակը։ Սուրհանդակները նամակն առձեռն հասցնելու համար ոսկեգույն կնիք են դնում։ Նույն կնիքը երևում է բեռնատարի ու երկու պահարաններից մեկի վրա։ Երկաթուղու տակ դարպասի 07 համարը հիմա ճիշտ է կարդացվում երկու կողմից։

**Visit front line → Crew mark → Locker row** կանգառից 1× դիրքում նայիր բեռնատարին ու դարպասին, 2× դիրքում համեմատիր փակ ծրարները։ Ընտրիր **Sealed letter → Back to route**։ Ապա անցիր **Visit crossing → Visit machine → Machine log → Sorting tray** ճանապարհով։ **Parcel hold** կոճակով վերադարձիր նախորդ կետին։ [Երթուղիները](../game/verification/arda-worlds/postmark/coil-return.json)։

Glaze Circuit-ի հյուսիսային դռան մոտ կքանստած փորձարկիչի ուղին գրեթե հպվում է անկյանը։ [Երկու բոտերն էլ](../game/verification/arda-worlds/postmark/glaze-return.json) անցան մոտ 24 մմ բացվածքով ու առանց վերահաշվարկի։ [Գրաֆիկական ստուգման](../game/verification/arda-worlds/postmark/glaze-cost.json) 20 դիտանկյունում խնայեցինք նկարման 18 կանչ։

**Ջրի վերջին պաշարը։** [Breakwater-ում](http://127.0.0.1:5081/?world=harbor) անձնակազմը քարշակից ջուր է մղում տանիքի բաքը։ ԱԲ-ի լիցքավորման կայանը դեռ աշխատում է։ Նավակի ծխնելույզը ոսկեգույն է, պոմպի անիվը՝ կարմիր։ Արևմտյան ափի օդում կախված շերտերը փոխարինեցինք քարե եզրով ու պարաններով։

- **Visit front line → Crew mark → Transfer hose** ճանապարհով մոտեցիր քարշակին։ **Water tug** կոճակով վերադարձիր ջրի տարաների մոտ։ Նույն անունով **District view** բացիկը պահպանում է իր առանձին վերադարձը։
- **Visit front line → Visit crossing → Visit machine → Machine log → Battery feed** ճանապարհով համեմատիր տանիքի բաքի ու լիցքավորման կայանի նարնջագույն ցուցիչները։ **Tug reserve** կոճակով վերադարձիր կայանի մոտ։ [Նավակը](../game/verification/arda-worlds/drawdown/transfer-hose-320.jpg) · [Բաքը և կայանը](../game/verification/arda-worlds/drawdown/battery-feed-320.jpg)։
- [Coil Market-ում](../game/verification/arda-worlds/drawdown/coil-cost.json) 20 դիտանկյան համար նկարման կանչերը 779-ից նվազեցին 761-ի։ [Breakwater-ում](../game/verification/arda-worlds/drawdown/views.json) նույն չափման ժամանակ 151 կանչը պահպանվեց, բայց մշակվող գագաթների թիվն ավելացավ 42 216-ով։

**Վերջին տրամվայը։** [Switchyard-ում](http://127.0.0.1:5081/?world=depot) վարորդները մեքենայի պատուհանին ու կանգնած ժամացույցին նույն ոսկեգույն ռելսերն են նկարել։ Ժամացույցի կողքի սեմաֆորը ցույց է տալիս մեքենայի կողմը։ ԱԲ-ն կողպել է պահեստային գիծը։

- **Visit front line → Crew mark → Taped lens** ճանապարհով մոտեցիր թեքահարթակին։ [Դեղին ժապավենը](../game/verification/arda-worlds/semaphore/taped-lens-320.jpg) ծածկում է սենսորը միայն այս կողմից։ Մյուս կողմի կապույտ օղակը վառվում է։ **Last tram** կոճակով վերադարձիր մեքենայի մոտ։
- **Visit front line → Visit crossing → Visit machine → Machine log → Raised signal** ճանապարհով անցիր սաթագույն կողպեքից մինչև [ժամացույցն ու սեմաֆորը](../game/verification/arda-worlds/semaphore/raised-signal-320.jpg)։ **Rail lock** կոճակով վերադարձիր կայանի մոտ։
- [128 փորձերում](../game/verification/arda-worlds/semaphore/switchyard-return.json) թիմերից յուրաքանչյուրը 64 անգամ առաջինը հասավ բարձր անցմանը։ Բոլոր փորձերում պահպանվեց հակառակորդին առաջին անգամ տեսնելու պահը։ [Breakwater-ի](../game/verification/arda-worlds/semaphore/breakwater-cost.json) 20 դիտանկյունում 5 400-ով պակաս գագաթ է մշակվում։

**Անհետացած հատորը։** [Cinder Library-ում](http://127.0.0.1:5081/?world=cinder-library) ԱԲ-ն չորս գիրք է հաշվել։ Կազմարարները հինգերորդում թաքցրել են ռադիոհաղորդումների ժամերը։ Ընթերցասրահի դիմացի քարե սալահատակը զարդարված է ութաթև աստղերով։

- **Visit front line → Machine log → Patched window** ճանապարհով գնա հաշվիչից մինչև [տախտակներով ամրացված պատուհանը](../game/verification/arda-worlds/bookmark/patched-window-320.jpg)։ Գտիր ոսկեգույն էջանիշը և **Index fault** կոճակով վերադարձիր հաշվիչի մոտ։
- **Visit front line → Visit crossing → Visit outpost → Crew mark → Empty shelf** ճանապարհով գնա ռադիոյից մինչև [գրադարակը](../game/verification/arda-worlds/bookmark/empty-shelf-320.jpg)։ Վերևի միջին բաժնում երևում են չորս բաց պիտակներն ու հինգերորդ գրքի դատարկ տեղը։ **Binders’ stamp** կոճակով վերադարձիր ռադիոյի մոտ։
- [Երկու թիմերի ստուգումը](../game/verification/arda-worlds/bookmark/cinder-return.json) ներառում է չորս դռներով 128 գնալ-վերադարձ ու բոտերի 34 հատված։ Մեկնարկին հակառակորդներն իրար չեն տեսնում։ [Switchyard-ի](../game/verification/arda-worlds/bookmark/switchyard-cost.json) 20 դիտանկյան համար մշակվող գագաթների թիվը նվազել է 1 200-ով։

**Lamplight · Kestrel Cableway**։ Ձյունածածկ լանջերի դիմաց կարմիր խցիկում ուղևորը լապտեր է պահում։ Նույն ազդանշանը կա փրկարարների ռադիոյի, սնուցում ստացող արկղի և ԱԲ-ի երկու հաշվիչների վրա։ Մեջտեղի գիծը երկար է, եզրերինը՝ կարճ։ Լույսը չի թարթում։

- **Visit front line → Crew mark → Rescue watch** քայլերով հասիր [խցիկի դիմաց](../game/verification/arda-worlds/lamplight/rescue-watch-320.jpg)։ Հեռախոսով **2×** խոշորացմամբ երևում են [ուղևորի ձեռնոցն ու լապտերը](../game/verification/arda-worlds/lamplight/rescue-watch-320-2x.png)։ **Rescue gondola** կոճակով վերադարձիր ռադիոյի մոտ։
- **Visit front line → Visit crossing → Visit machine → Machine log → Return flash** քայլերով նայիր [հակառակ կողմից](../game/verification/arda-worlds/lamplight/return-flash-320.jpg)։ **Stalled car** կոճակով վերադարձիր դիտարկման սարքի մոտ։
- [Երկու թիմերով](../game/verification/arda-worlds/lamplight/kestrel-return.json) ստուգել ենք 128 երթուղի ու դռներով 192 գնալ-վերադարձ։ Բոտերը հասել են 50 նպատակակետի՝ առանց երթուղին վերահաշվարկելու։ [Cinder Library-ում](../game/verification/arda-worlds/lamplight/cinder-cost.json) 20 դիտանկյան համար մշակվող գագաթների թիվը նվազել է 2 706-ով։

**Selvedge · Spindle Quay**։ Առագաստագործները նավամատույցի կռունկից կախված բեռի վրայի զույգ առագաստները կրկնել են ջրի երեք պարկերին։ ԱԲ-ի ստուգիչը դրանք առագաստի կտորի տեղ է ընդունել։ Էկրանին երևում են երկու տարբեր չափերի եռանկյունիներն ու կանաչ նշանը։

- **Visit front line → Machine log → Crane sling** քայլերով հասիր [կռունկի մոտ](../game/verification/arda-worlds/selvedge/crane-sling-320.jpg)։ **2×** խոշորացմամբ գտիր [կախված բեռի նշանը](../game/verification/arda-worlds/selvedge/crane-sling-320-2x.png)։ **Dock carrier** կոճակով վերադարձիր ստուգիչի մոտ։
- **Visit front line → Visit crossing → Visit outpost → Crew mark → Sail patches** քայլերով հասիր [ջրի կետին](../game/verification/arda-worlds/selvedge/sail-patches-320.jpg)։ [Կարկատանների եզրերին](../game/verification/arda-worlds/selvedge/sail-patches-320-2x.png) երևում են ոսկեգույն կարերը։ **Twin sails** կոճակով վերադարձիր արկղի մոտ։
- [Երկու թիմերով](../game/verification/arda-worlds/selvedge/spindle-return.json) ստուգել ենք 136 երթուղի, վեց շենքերի ներսն ու դռներով 224 գնալ-վերադարձ։ Բոտերը հաղթահարել են 70 հատված՝ առանց երթուղին փոխելու։ [Kestrel Cableway-ի](../game/verification/arda-worlds/selvedge/kestrel-cost.json) լեռնաշղթաների 208 եռանկյունիներն այժմ օգտագործում են 162 կետ՝ նախկին 624-ի փոխարեն։

**Brinefall · Saffron Tideworks**։ [Նկարներում](../game/verification/arda-worlds/brinefall/index.html) նավակի երեք լույսերի դիմաց ԱԲ-ի էկրանին երկու կետ է երևում, իսկ երրորդի տեղում կարմիր խաչ է։ Պահարանի նոր հենակը փակեց A4-ից C3 ուղղությամբ 44 հարված։ [240 մմ առաջին տարբերակը](../game/verification/arda-worlds/brinefall/rejected-240.json) փոքր էկրանին թաքցնում էր կքանստած A7-ին վեց անկյունից։ [265 մմ տարբերակով](../game/verification/arda-worlds/brinefall/placement.json) այդ վեցը նորից երևում են։ Մինչև փոփոխությունն արդեն կար 35 հարված, որոնց դեպքում թիրախը 360 պիքսել լայնությամբ չէր երևում։ Դրանք առանձին ստուգում են պահանջում։

**Dewpoint · Reedline Conservatory**։ [Մինչև և հետո](../game/verification/arda-worlds/dewpoint/index.html)։ Պատին ջրաշուշան է, իսկ սածիլների մոտ մի կողմում տերև է, մյուսում՝ ԱԲ-ի խոնավաչափ։ Ջրահեռացման խողովակն ու վահանակի պղնձե եզրը փակել են 128 խոցելի անկյուն։ Դրանցից 100-ում թիրախը չէր երևում երկու չափերով, իսկ 28-ում երևում էր առնվազն մեկ չափով։ Մնացած 352 հարվածների դեպքում տեսանելի պատկերը համընկնում է։ [Երկու թիմի ճանապարհները](../game/verification/arda-worlds/dewpoint/placement.json) և ձայնի սկզբնական լուռ կարգավորումները պահպանվել են։

**Errata · Cinder Library**։ [Նկարներում](../game/verification/arda-worlds/errata/index.html) գրքի թղթից ծալված ցեցը նշում է բացակայող հինգերորդ հատորը։ Հակառակ կողմում սարքը նույն տեղում կարմիր խաչ է ցույց տալիս։ Դարակները դեպի հարավ երկարել են 145 և 164 մմ։ [Կրակոցների ստուգման](../game/verification/arda-worlds/errata/damage.json) ժամանակ փակվեցին A6-ից C7 ու C8 ուղղությունները և C8-ից հակադարձ կրակագիծը։ Դռների անցումները, մոտեցումները և շրջայցերի տևողությունը պահպանվել են։

**Counterfoil · Salt Archive**։ [Նկարներում](../game/verification/arda-worlds/counterfoil/index.html) մի կողմում թղթի կարմիր կնիքն է, մյուսում սարքը մերժում է երրորդ նշանը։ Երկու պահարանների արևելյան եզրերն ավելացել են 212 և 34 մմ։ [Փորձերում](../game/verification/arda-worlds/counterfoil/damage.json) երեք ուղղություններով կրակոցն այլևս չի անցնում։ Երկար շրջայցը մոտ 45 սմ երկարել է։ Բոտերի երկու երթուղիներն ու շրջայցի տեսանկյունները պահպանվել են։ Rain Gardens-ի [թվատախտակի մոտիկ տեսքը](../game/verification/arda-worlds/counterfoil/webgl-read-all-2x.png) շտկվել է ստուգման գործիքում։

**Selvage · Dyer’s Cut**։ [Գործվածքի վրա](../game/verification/arda-worlds/selvage/index.html) տառեղն ու երեք կարերը հուշում են սափորների քանակը։ Արևելյան տեռասի հաշվիչին երկու կապույտ օղակ կա, իսկ երրորդի լարը կտրված է։ Սանդուղքը, հարթակն ու թեքահարթակն այժմ կանգնեցնում են իրենց միջով անցնող կրակոցները։ [Փորձարկումներում](../game/verification/arda-worlds/selvage/README.md) այլևս թաքնված թիրախին հասնող հարված չկար։ Բոտերի առաջին շփման մեդիանը 10.5-ից դարձավ 10.917 վայրկյան։ Հիմնական երթուղիներն ու բոլոր չորս շրջայցերը նույնն են։

**Newsprint · Ink Junction**։ [Առաքման մուտքի սյունը](../game/verification/arda-worlds/newsprint/index.html#5) փակում է սաթագույն 6-րդից դեպի չերևացող երկնագույն 6-րդը հասնող կրակոցները։ Փողոցի վահանակի մի կողմում տպագրություն է, հակառակ կողմում՝ ԱԲ-ի ընթերցիչը։ [Ստուգումները](../game/verification/arda-worlds/newsprint/README.md) հաստատել են, որ բոտերի երկու երթուղիներն ու չորս շրջայցերը պահպանվել են։ Մնացած ութ ուղղություններից երկուսում 360 պիքսել լայնությամբ դեռ կա 23 դեպք, երբ հարված ստացողը չի երևում։ 800 պիքսելի դեպքում բոլորը երևում են։

**Dripline · Rain Gardens**։ [Սածիլների արևմտյան դարակի](../game/verification/arda-worlds/dripline/index.html) հարավային կողմում այգեպանները պղնձե խողովակ ու ձեռքի փական են տեղադրել։ Մյուս կողմում ԱԲ-ի հաշվիչի ութ կանաչ լույսերն ու մեկ փակ ելքը համապատասխանում են ինը սկուտեղներին։

- [Հարավային եզրը լայնացավ 45 մմ](../game/verification/arda-worlds/dripline/placement.json)։ Նախկինում երկնագույն 4-րդը սաթագույն 6-րդին նշան բռնելիս խոցում էր սաթագույն 3-րդին։ [55 808 կրակոցից](../game/verification/arda-worlds/dripline/damage.json) միջանկյալ խաղացողին դիպած 56 հարվածներն այլևս չկան։ Առանձին թիրախին ուղղված խոցելի անկյուններ դեռ կան։
- [Անցմանը հասնելու հնարավորությունները](../game/verification/arda-worlds/dripline/canopy-races.json) մնացին հավասար։ Թիմերից յուրաքանչյուրը 128 փորձից 64-ում առաջինը հասավ անցմանը։ Առաջին տեսողական շփման միջնաժամանակը 3,567 վայրկյանից դարձավ 4,075 վայրկյան։ [Բոտերի երկու երթուղիներն ու ջերմոցի մուտքերը](../game/verification/arda-worlds/dripline/rain-return.json) պահպանված են։

**Waybill · Rosevault**։ [Ուղեբեռի երկու երեսներին](../game/verification/arda-worlds/waybill/index.html) բեռնակիրների լեռնային դրոշմն ու մեքենայի լուսավոր ընթերցիչն են։ Մեկնման ցուցատախտակն արևմուտքից լայնացավ 23 մմ, իսկ օպտիկական դարպասը՝ 35 մմ։ Կրկնակի լուսաշերտերը ցույց են տալիս պաշտպանված եզրերը։

- [Ցուցատախտակն առանձին փորձելիս](../game/verification/arda-worlds/waybill/gate-trial.json) փոքր էկրանին 38 կրակոց դեռ վնասում էր թաքնված խաղացողին։ Դարպասի եզրը փակեց այդ անկյունը։ [55 808 փորձի ընթացքում](../game/verification/arda-worlds/waybill/summary.json) վնաս պատճառած կրակոցները 1 856-ից դարձան 1 348։ Ուրիշ խաղացողի փոխանցված հարված չկար։
- [Բոլոր 32 մոտեցումներն ու բոտերի երկու երթուղիները](../game/verification/arda-worlds/waybill/rosevault-return.json) պահպանվել են։ 128 մրցարշավից յուրաքանչյուր թիմն առաջինը տեղ հասավ 64 անգամ։ Առաջին տեսողական շփման միջնաժամանակն աճեց 0,1 վայրկյանով։

**Fenders · Breakwater**։ [Ալբոմում](../game/verification/arda-worlds/fenders/index.html) փրկօղակի մեջ երևում է առագաստանավը, իսկ գնալու ուղին նշված է երկու կողմում։ Հյուսիսային պահարանի արևմտյան պատին ԱԲ-ի տեսախցիկն է։ Երկու անկյուններում տեղադրված են գունավոր հենակներ։

- [8 704 փորձից](../game/verification/arda-worlds/fenders/survey.json) վնաս պատճառած դեպքերը 168-ից դարձան 160։ [Ավելի մանրամասն ստուգման մեջ](../game/verification/arda-worlds/fenders/summary.json) երկու չափերով էլ անտեսանելի թիրախին դիպած 54 հարվածները վերացան։ 360 պիքսել լայնությամբ դեռ 20 դեպք կա։ Ստուգիր երկնագույն 3-ից դեպի սաթագույն 3 և երկնագույն 4-ից դեպի սաթագույն 2 ուղղությունները։
- [Բոտերի երկու երթուղիներն ու չորս անցումները](../game/verification/arda-worlds/fenders/breakwater-return.json) պահպանվել են։ [128 մրցավազքում](../game/verification/arda-worlds/fenders/races.json) երկու թիմերն էլ առաջինը հասան 63 անգամ, երկու դեպքում՝ միաժամանակ։ Առաջին հանդիպման միջնաժամանակը մնաց 2,15 վայրկյան։

**Slipcase · Glaze Circuit**։ [Ալբոմի](../game/verification/arda-worlds/slipcase/index.html) առաջին տեսքում վառարանի դռան տակ սերմերի երեք ծրարն է։ Հակառակ կողմում ԱԲ-ի կարմիր սկաներն է։ Կապույտ եզրերն ու սրահի կարմիր գծերով հենակը փակում են վերջին չորս խոցելի ուղղությունները։

- [Նույն 8 704 կրակոցներից](../game/verification/arda-worlds/slipcase/survey.json) նախորդ 24 հարվածն այլևս վնաս չեն հասցնում։ [Ավելի խիտ ստուգման](../game/verification/arda-worlds/slipcase/west.json) 129 056 կրակոցից էլ վնաս չի գրանցվել։ Սա մեկնարկային դիրքերի չափում է։
- [Բոլոր 286 երթուղիները](../game/verification/arda-worlds/slipcase/paths.json) պահպանվել են։ [128 մրցավազքում](../game/verification/arda-worlds/slipcase/sightlines-races.json) առաջին հանդիպման միջնաժամանակը 1,183 վայրկյանից դարձավ 1,208։ Երկնագույնները առաջինը հասան 66 անգամ, սաթագույնները՝ 59, երեք անգամ՝ հավասար։
- [Նույն սրահը տան տարբերակում](../game/verification/arda-worlds/slipcase/README.md) ստուգելու համար օգտագործիր `python tools/run_local.py --city-draft seoul --port 5082 --data-dir .local-check/preview-profile`։

**Shuttle · Glaze Circuit**։ [Լուսանկարների ալբոմի](../game/verification/arda-worlds/shuttle/index.html) առաջին տեսքում վառարանի վրա թղթե թռչունն ու երկու ծիլերն են։ Մյուս կողմից երևում են ԱԲ-ի ոսպնյակն ու երկու կարմիր խաչերը։ Կապտասպիտակ սյունակը փակում է արևմտյան եզրի բացվածքը։

- [8 704 կրակոցից](../game/verification/arda-worlds/shuttle/survey.json) վնաս պատճառած դեպքերը 84-ից դարձան 24։ Ճանապարհին ուրիշ խաղացողի դիպած 20 հարվածն էլ վերացան։ [Ավելի մանրամասն ստուգումն](../game/verification/arda-worlds/shuttle/damage.json) ընդգրկում է նաև այն դեպքերը, երբ միջանկյալ խաղացողին հանում ենք։
- [Երկու թիմերի 32 մոտեցումները](../game/verification/arda-worlds/shuttle/placement.json), [բոտերի 36 շրջադարձերն ու արվեստանոցի մուտքերը](../game/verification/arda-worlds/shuttle/glaze-return.json) պահպանվել են։ 128 մրցավազքից երկնագույնները առաջինը հասան 66-ում, սաթագույնները՝ 59-ում։ Երեք դեպքում միաժամանակ հասան։
- Նույն սրահը բացվում է նաև տան պահպանված տարբերակում։ Առանձին փորձի համար օգտագործիր `python tools/run_local.py --city-draft seoul --port 5082 --data-dir .local-check/preview-profile`։

**Bellcrank · Switchyard**։ [Նկարների ալբոմը](../game/verification/arda-worlds/bellcrank/index.html) բացվում է նաև առանց սերվերի։ Առաջին տեսքում տրամվայի վարորդի կարմիր բռնակն է, հետևում՝ ԱԲ-ի սարքից հանված պղնձե լարը։

- Արևմտյան գծի [երկու ուղղությամբ](../game/verification/arda-worlds/bellcrank/edges.json) 252-ական փորձից նախկինում վնասում էին 144-ը, հիմա՝ զրոն։ [143 008 կրակոցի ավելի լայն ստուգման մեջ](../game/verification/arda-worlds/bellcrank/damage.json) վնասող հարվածները նվազեցին 1 144-ով։
- [Երկու թիմերի 128 մրցավազքերում](../game/verification/arda-worlds/bellcrank/switchyard-return.json) յուրաքանչյուրը 64 անգամ առաջինը հասավ հարթակին։ Բոտերի բոլոր 26 շրջադարձերի ժամանակները պահպանվել են։
- [Rosevault-ի տոմսարկղի](../game/verification/arda-worlds/bellcrank/conductor-cost.json) յոթ ներքին մակերես հանեցինք։ 20 տեսքում գրաֆիկական քարտին ուղարկվող գագաթների ընդհանուր թիվը նվազեց 1 056-ով։ [Հարվածի ուղղությունը](../game/verification/arda-worlds/bellcrank/rosevault.json) ստուգելիս պարզվեց, որ 5-րդ խաղացողի համար 3-րդ հակառակորդին ծածկում է իր թիմակիցը։

**Conductor · Rosevault**։ [Կայարանի տոմսերի սարքի](../game/verification/arda-worlds/conductor/index.html) մի կողմում ժամը չորսը ցույց տվող ժամացույցն է, պղնձե ճեղքն ու ծակված տոմսը։ Հակառակ կողմում մեքենայի կապույտ աչքն է ու կարմիր խաչը։

- [Արևմտյան անցումը](../game/verification/arda-worlds/conductor/west-photos.json) հիմա պատսպարում է սաթագույն 3-րդ և երկնագույն 2-րդ ու 6-րդ խաղացողներին։ Երեք կերպարներով ստուգման ընթացքում այս ուղղություններում վնաս պատճառող 228 կրակոցները դարձան 0։ [24 քարտեզում 208 896 կրակոցի](../game/verification/arda-worlds/conductor/survey.json) առանձին փորձով վնաս տվող հարվածները պակասեցին 60-ով։ Ոչ մի կրակոց նոր խաղացողի չդիպավ։
- [Հարթակի երկու կողմերը տանող 32 ուղիները](../game/verification/arda-worlds/conductor/sight.json) պահպանվեցին։ Առաջինը հասնելու հաշիվը 64–64 է։ Բոտերը հասան բոլոր 106 նպատակակետերին։ Յոթ հատվածի անցման ժամանակը փոխվեց։
- [Switchyard-ի երեք սարքերի](../game/verification/arda-worlds/conductor/lockplate-cost.json) ներսում չերևացող մասերը հեռացրինք։ 20 կադրում գրաֆիկական քարտին փոխանցվող գագաթների թիվը պակասեց 4 542-ով, իսկ առանց multi-draw-ի՝ 5 886-ով։

**Lockplate · Switchyard**։ [Արևմտյան վահանակի](../game/verification/arda-worlds/lockplate/index.html) ոսկեգույն գծերը ցույց են տալիս տարհանման տրամվայի ճյուղավորումը։ Արևելքում մեքենայի կապույտ աչքը երկու կարմիր խաչերի միջև է։ Հարավի պահարանի կողքի սյան վրա երեք դեղին գոտի կա։

- [143 008 կրակոցով ստուգումը](../game/verification/arda-worlds/lockplate/damage.json) նոր խոցելի դիրք չգտավ։ Wayfinder-ի ու Fitter-ի առանձին փորձերում վնասող կրակոցները 2 232-ից դարձան 1 392։ Նախկինում 24 կրակոց հասնում էր թաքնված խաղացողին։ Այդ անկյունը փակվեց։
- [Երկու ուղղությամբ](../game/verification/arda-worlds/lockplate/edges.json) 36–45 սմ դեպի դուրս նշան բռնելիս դեռ հնարավոր է խոցել չերևացող հակառակորդին։ Ստուգիր սաթագույն 4-ից դեպի երկնագույն 4 և երկնագույն 5-ից դեպի սաթագույն 5 ուղղությունները։
- [Ռելսերի մոտով 68 վերադարձը](../game/verification/arda-worlds/lockplate/switchyard-return.json), երկու թեքահարթակներն ու բոտերի անցման ժամանակները պահպանվեցին։ 128 մեկնարկից երկուսում առաջին շփումը 0,05 վայրկյան ուշացավ։ Երկու թիմերն էլ 64 անգամ առաջինը հասան հարթակին։
- [Saffron Tideworks-ի չափիչի](../game/verification/arda-worlds/lockplate/telltale-cost.json) չերևացող երկու մակերեսը հեռացրինք։ 20 կադրում գրաֆիկական քարտին ուղարկված գագաթների թիվը պակասեց 108-ով։

**Telltale · Saffron Tideworks**։ [Ջրի մակարդակի նոր չափիչը](../game/verification/arda-worlds/telltale/index.html) տեղադրված է թեքահարթակի եզրին։ Մի կողմում բուժկետի աշխատողների կարմիր լծակն է ու երկու բաց գույնի գիծը, հակառակ կողմում՝ մեքենայի կապույտ աչքը։

- [Երկնագույն թիմի 7-րդ](../game/verification/arda-worlds/telltale/after-cyan7.jpg) և [սաթագույն թիմի 6-րդ](../game/verification/arda-worlds/telltale/after-amber6.jpg) խաղացողների միջև բաց ուղղությունը փակվեց։ Երեք կերպարներով, կանգնած ու կքանստած, 72 ուղիղ կրակոցից վնաս պատճառող 16-ը դարձան 0։ [Մյուս 26 112 կրակոցներում](../game/verification/arda-worlds/telltale/damage.json) նոր խոցելի դիրք չառաջացավ։
- [Հարթակ հասնելու բոլոր 128 ժամանակները](../game/verification/arda-worlds/telltale/saffron-races.json) պահպանվեցին։ Առաջինը 60 անգամ հասավ երկնագույն թիմը, 68 անգամ՝ սաթագույնը։ [Դռներից 128 վերադարձը](../game/verification/arda-worlds/telltale/saffron-return.json) ստուգված է։ Երկու թիմի բոտերն էլ [արևմտյան աղավազաններ հասան գործող կամրջով](../game/verification/arda-worlds/telltale/path.json)՝ 152 ժամանակաքայլ ավելի շուտ։ Շրջադարձերի քանակը 41-ից դարձավ 31։
- [Kestrel Cableway](../game/verification/arda-worlds/telltale/windbreak-cost.json) քարտեզում 20 տեսանկյունից գծագրման համար ընդհանուր ուղարկվում է 576 գագաթ պակաս։ Պատկերներն ու ստվերները համընկնում են։

**Windbreak · Kestrel Cableway**։ [Փրկարարների երկու նարնջագույն վահանակների](../game/verification/arda-worlds/windbreak/index.html) մալուխները կտրված են։ Երրորդի կապույտ աչքը դեռ կարդում է խցիկից տրված կարճ, երկար, կարճ ազդանշանը։ Ալբոմը ներբեռնելուց հետո բացիր `index.html`-ը տեղական պանակից։

- [Յուրաքանչյուր տարբերակով 55 808 կրակոցից](../game/verification/arda-worlds/windbreak/damage.json) վնաս պատճառեցին 768-ը, ապա 168-ը։ Այլ խաղացողի դիպած կրակոցները 124-ից դարձան 0։ [Մեկ զույգ](../game/verification/arda-worlds/windbreak/after-flank.jpg) դեռ կարող է կողքից խոցել իրար։ Նախորդ քարտեզում փորձված լրացուցիչ ծածկի բոլոր 17 տարբերակները փոխում էին բոտերի ուղիները։
- [Հարթակ հասնելու 128 փորձերի](../game/verification/arda-worlds/windbreak/relay-races.json) ժամանակները պահպանվել են։ Առաջինը հասավ երկնագույն թիմը 56 անգամ, սաթագույնը՝ 72։ [Դռներից 192 վերադարձը](../game/verification/arda-worlds/windbreak/kestrel-return.json) և բոտերի 50 շրջադարձը նույնն են։
- **Parallax**-ի սարքի ծածկված մասը պարզեցվել է։ [20 տեսանկյունից](../game/verification/arda-worlds/windbreak/baffle-cost.json) գծագրման համար ընդհանուր ուղարկվում է 228 գագաթ պակաս։ Նույն ժամանակաքայլերով [սենյակների համեմատության](../game/verification/arda-worlds/windbreak/baffle-rooms.json) արդյունքները համընկել են։

**Baffle · Parallax**։ [Սարքի մի կողմում](../game/verification/arda-worlds/baffle/index.html) մարդիկ պղնձե շերտով միացրել են կտրված կոնտակտները։ Մյուս կողմում մեքենայի երեք կապույտ ազդանշանները դեռ վառվում են։ Երկու երեսից էլ երևում է ոսպնյակի շուրջ մեկ բաց հատվածով օղակը։ Նույն բացվածքը գտիր աստղային քարտեզի վրա։

- [Կանգնած ու կքանստած խաղացողներով](../game/verification/arda-worlds/baffle/after.jpg) փորձեցինք երկու թիմերի մեկնարկները։ [Երկու չափով ու երեք գրաֆիկական ռեժիմով](../game/verification/arda-worlds/baffle/receiver-diagnostic.json) պատյանը ծածկում է ճիշտ նույն հատվածը, ինչ խաղի 1,30 մ բարձրությամբ պատնեշը։ Սարքի վերևը բաց է մնում։
- [Հարթակի փորձերում](../game/verification/arda-worlds/baffle/dispatch-races.json) առաջինը հասնելու արդյունքը մնաց 63–65։ [Երկու կողմի ուղիները](../game/verification/arda-worlds/baffle/parallax-return.json), լուսակայման երկու տարբերակն ու հայելիների շարքը պահպանվել են։ [20 կադրում](../game/verification/arda-worlds/baffle/views.json) ավելացել է 4 200 գագաթ՝ մոտ 0,66 տոկոս։
- **Rime Ferry**-ում հեռացվել է [երեք թաքնված մակերես](../game/verification/arda-worlds/baffle/boom-cost.json)։ [Վիրավոր բոտը](../game/verification/arda-worlds/baffle/retreat.json) առաջին հանդիպումից 63 տակտ անց պատսպարան ընտրեց երկու ուղղությամբ էլ։ Երկրորդ ուղղությամբ փորձի ընթացքում չհասցրեց ամրանալ այնտեղ։

**Boom · Rime Ferry**։ [Ջրանցքի պատնեշի](../game/verification/arda-worlds/boom/index.html) արևմտյան երեսին մարդիկ կարել են առագաստ ու ամրացրել փրկօղակ։ Արևելյան երեսին մեքենան երեք լուսագծով կրկնում է փականի ազդանշանը։ Նոր ձայն չկա։ [Երկու ափերից](../game/verification/arda-worlds/boom/after.jpg) պատնեշը ծածկում է հակառակորդին այնտեղ, որտեղ կրակոցն արդեն կանգնում էր ջրանցքի սահմանին։

- Փոխվել են միայն երկնագույն թիմի 7-րդ ու սաթագույն թիմի 5-րդ խաղացողների մեկնարկները։ [128 մրցափորձում](../game/verification/arda-worlds/boom/boom-timing.json) հարթակին առաջինը հասնելու արդյունքը 48–80-ից դարձավ 64–64։ Երկնագույն 7-րդը հասնում է ավելի շուտ, սաթագույն 5-րդը՝ ավելի ուշ։
- [Առաջին հանդիպման ժամանակ](../game/verification/arda-worlds/boom/panel-rays.json) երկնագույն 7-րդի նահանջի երկու փորձերում կրակագիծը փակվեց 10 կամ 11 տակտում՝ նախկին 16-ի փոխարեն։ Սակայն բոտի 6 մ որոնման շառավղում տվյալ պահին հարմար պատսպարան չկար։ Հաջորդ ստուգումը պետք է ցույց տա՝ ինքնուրույն խաղացող բոտն ինչպես է նահանջում։
- [Opal Viaduct-ում](../game/verification/arda-worlds/boom/winch-cost.json) սկաների մասերը խմբավորելուց հետո նույն 20 կադրի համար գրաֆիկական քարտին է ուղարկվում 5 376 գագաթ պակաս։ [Rime Ferry-ի պատնեշը](../game/verification/arda-worlds/boom/views.json) 20 կադրում ավելացնում է 25 764 գագաթ։

**Winch · Opal Viaduct**։ Մարդկանց գծագրին ու կանգնած վագոնի տակ երևում է նույն գծավոր փրկարար զամբյուղը։ [Համեմատիր երկու պատկերները](../game/verification/arda-worlds/winch/index.html#2) կամ ընտրիր **Visit front line → Visit crossing → Visit machine → Machine log → Stranded car → 2× → Span survey**։

- [Երկնագույն թիմի առաջին խաղացողը](../game/verification/arda-worlds/winch/starts.jpg) տեղափոխվել է արևմտյան պատնեշի հետևը։ 40 մետր ուղին երկու ուղղությամբ էլ բաց է։ Առաջին զույգը կանգնած շարժվելիս իրար տեսնում է 2,52 վայրկյանից։ Հարթակին հասնելու 32 ժամանակներն ու 64–64 արդյունքը պահպանվել են։
- [Շարժման փորձերում](../game/verification/arda-worlds/winch/winch-timing.json) առաջին հանդիպումներից 16-ն ավելի ուշ են եղել, 112-ը՝ նույն պահին։ Երբ միայն սաթագույնն է կքանստում, զույգն առաջին վեց վայրկյանում իրար տեսնում է 101 հաշվարկային քայլի ընթացքում՝ նախկին 76-ի փոխարեն։
- [Resonance-ի 20 դիտակետերում](../game/verification/arda-worlds/winch/tuner-cost.json) ռադիոյի մասերի ցուցադրման հերթը փոխելով՝ մշակվել է 2 112 գագաթով պակաս։ Բոլոր 104 զույգ նկարները համընկել են։

**Tuner · Resonance**։ [Համեմատիր նկարները](../game/verification/arda-worlds/tuner/index.html#2)։ Մարդկանց ռադիոյի երկու կոճերի տակ կարմիր ժապավենով ամրացված հատվածը երևում է նաև ԱԲ-ի միջին բարձրախոսի բռնակների մեջ։ Խաղում ընտրիր **Visit front line → Visit crossing → Visit machine → Machine log → Centre strip → Carrier loop**։

- Միայն երկնագույն թիմի առաջին խաղացողն է տեղափոխվել։ [Նոր դիրքից](../game/verification/arda-worlds/tuner/starts.jpg) առաջին զույգը կանգնած շարժվելիս իրար տեսնում է 2,27 վայրկյանից։ 33 մետր փողոցը բաց է։ [Հարթակին հասնելու 32 ժամանակներն](../game/verification/arda-worlds/tuner/tuner-timing.json) անփոփոխ են։ Երկնագույն առաջինն ու սաթագույն հինգերորդը երկու փորձերում իրար տեսել են վայրկյանի 1/60-ով շուտ։
- [Յոթ անկյունից](../game/verification/arda-worlds/tuner/tuner-edges.json) երևում է կերպարի մի մասը։ Այդ զույգերով 56 կրակոցից ոչ մեկը խաղացողի չի դիպել։ [Breakwater-ի նոր ստուգմամբ](../game/verification/arda-worlds/tuner/dock-cost.json) հեռացվել է ներսում փակված 47 մակերես։ Լուսանկարները համընկել են։

**Dock · Breakwater**։ Երկու թիմերի առաջին խաղացողները մեկնարկում են պոմպի ու մարտկոցների մոտ։ [Կապույտ կաթիլը](../game/verification/arda-worlds/dock/index.html) նշում է մարդկանց կարկատած խողովակն ու ԱԲ-ի սարքավորման միացումը։ Նավամատույցի կենտրոնով նախկին 16 մետրանոց ուղին երկու ուղղությամբ էլ բաց է։

- [Երկու մեկնարկային դիրքերից](../game/verification/arda-worlds/dock/starts.jpg) խաղացողներն առաջին անգամ իրար տեսնում են 1,68 վայրկյանից, երկուսն էլ կքանստած լինելու դեպքում՝ 3,65 վայրկյանից։ [128 մրցավազքում](../game/verification/arda-worlds/dock/races.json) թիմերը 63-ական անգամ են առաջինը հասել հարթակին, երկու անգամ՝ միաժամանակ։
- [Մեկ նոր անկյունից](../game/verification/arda-worlds/dock/dock-edges.json) երևում է սաթագույն թիմի հինգերորդ խաղացողի մի մասը։ Բոլոր ութ փորձերում կրակոցները դիպել են պահարանին։ [Չորս խաղասենյակների](../game/verification/arda-worlds/dock/breakwater-rooms.json) կրկնափորձի ժամանակ ստուգիր, թե որտեղ են բոտերն ավելի շուտ հանդիպում։

**Parcel · Coil Market**։ Կապույտ թիմի առաջին խաղացողը մեկնարկում է պահարանների հետևում։ [Թևավոր կնիքը](../game/verification/arda-worlds/parcel/index.html) նշում է ձեռքով առաքվող նամակը։ Փոստարկղի հակառակ կողմից երևում է, թե ԱԲ-ի ընթերցիչն ինչպես է պահում կտրված կտրոնը։

- [Երկու նախկին բաց գծերում](../game/verification/arda-worlds/parcel/starts.jpg) խաղացողները հիմա պաշտպանված են։ Երկու թիմերի համար անփոփոխ են [60 ուղղությունները](../game/verification/arda-worlds/parcel/coil-return.json), այդ թվում՝ 51,28 մետրանոց առաքման ուղին։ [128 մրցավազքում](../game/verification/arda-worlds/parcel/dispatch-races.json) կողմերը 64-ական անգամ են առաջինը հասել հարթակին։
- Չորս փորձով հակառակորդներն իրար [ավելի շուտ են տեսել](../game/verification/arda-worlds/parcel/coil-timing.json)։ [Մյուս 124 ուղղություններից 16-ում](../game/verification/arda-worlds/parcel/starts.json) կերպարի մի մասը դեռ երևում է։ Առանձին ստուգիր երկու թիմերի երրորդ դիրքերը։

**Rail · Switchyard**։ Երկու թիմերի առաջին և ութերորդ դիրքերը ռելսերից 2,15 մետր տեղափոխվել են դեպի վագոնների մետաղական վահանակները։ Վերանորոգողների կողմում պտուտակաբանալի է պատկերված։ Ներսի կողմից երևում են ԱԲ-ի կարմիր սենսորն ու կտրված լարերը։ Նայիր գետնին ներկված դեղին նշաններին։ [Նախկին և նոր դիրքերը](../game/verification/arda-worlds/rail/boarding.jpg) և [անցանց ալբոմը](../game/verification/arda-worlds/rail/index.html) հասանելի են նաև առանց խաղը բացելու։

- [Մեկնարկին](../game/verification/arda-worlds/rail/boarding.json) բոլոր չորս զույգերը պաշտպանված են։ Երկու թիմերով անցել ենք [68 երթուղի](../game/verification/arda-worlds/rail/switchyard-return.json) ռելսերի երկայնքով։ Կենտրոնական ուղին ազատ է։
- Երկու թիմերն էլ [128 փորձերից](../game/verification/arda-worlds/rail/relay-races.json) 64 անգամ են առաջինը հասել բարձր անցմանը։ Շարժվելիս 12 փորձերում հակառակորդն ավելի շուտ է երևացել, 38-ում՝ ուշ, 78-ում՝ նույն պահին։ Հաջորդ ստուգումը սկսիր կապույտ 8-ի ու սաթագույն 4-ի հանդիպումից։

**Thaw · Rime Ferry**։ ԱԲ-ն փակել է ջրանցքի երկու դարպասները։ Սածիլները մյուս ափ հասցնելու համար տնկարանի աշխատողները ձեռքով փորձում են բացել դարպասը։ 24 քարտեզներից ամեն մեկում հիմա կա երկու լրացուցիչ կանգառ՝ մեկը մարդկանց հենակետում, մյուսը՝ ԱԲ-ի սարքի մոտ։

- **Visit front line → Machine log → Hand release → 2×**։ Կարմիր փականի տակ երևում են արույրե լծակն ու կանաչ փաթաթանը։ Սա տեսարանի մանրուք է։ Դարպասը չի բացվում։ Սեղմիր **Sluice lock**, հետո **Back to route**։
- **Visit front line → Visit crossing → Visit outpost → Crew mark → Both banks**։ Սածիլների մոտ դատարկ ամրակներից մեկին նույն կանաչ ժապավենն է մնացել։ Մյուս ափին երևում է սարքի ազդանշանը։ Վերադարձիր **Winter ferry** կոճակով։

[Նկարներն ու համեմատությունը](../game/verification/arda-worlds/thaw/index.html) բացվում են նաև անցանց։ [Երկու թիմերով](../game/verification/arda-worlds/thaw/rime-return.json) ստուգել ենք 16 մեկնարկային դիրք, 224 վերադարձ դռներից և բոտերի 76 անցում։ [Coalclay-ում](../game/verification/arda-worlds/thaw/coalclay-cost.json) փողոցի տները խմբավորել ենք այնպես, որ նույն պատկերը ստանալու համար խաղն ավելի քիչ գագաթներ ուղարկի տեսաքարտին։ [Բոտերի 32 փորձերից](../game/verification/arda-worlds/thaw/coalclay-turns.json) ոչ մեկում պատին բախում չեղավ։ Դեռ պետք է չափել կտրուկ շրջադարձերի ազդեցությունը։

**Frost · Coalclay**։ Մեքենայի հետևում փողոցը նախկինում ընդհատվում էր։ Հիմա ցանկապատի մյուս կողմում ձյունածածկ տներ են, չորանոց ու էլեկտրական ենթակայան։ Երեք վառարանները հոսանքազրկվել են, մինչ ԱԲ-ի հինգ գծերը շարունակում են աշխատել։

- **Visit front line → Crew mark → Drying yard → 2×**։ Դարակին ութ ոսկեկար աման է մնացել։ Երկուսի տեղը դատարկ է։ **Mended jar**-ով վերադարձիր մեքենայի մոտ և գտիր մյուս երկուսը։
- **Visit front line → Visit crossing → Visit machine → Machine log → Cold kilns**։ Երեք փակ դռների վերևում փնտրիր կտրված լարերը։

[Լուսանկարների ալբոմը](../game/verification/arda-worlds/frost/index.html) աշխատում է նաև անցանց։ Frost-ի թողարկման պահին կար 47 լրացուցիչ շրջայց։ [Երկու թիմերով](../game/verification/arda-worlds/frost/coalclay-return.json) ստուգվել են 16 մեկնարկերը, 224 վերադարձ դռներից, 24 քայլերթ արհեստանոցներում և բոտերի 60 անցում։ [128 մրցափորձերի](../game/verification/arda-worlds/frost/coalclay-races.json) արդյունքները չեն փոխվել։ Սաթագույն թիմը 78 անգամ է առաջինը հասել անցմանը, կապույտը՝ 49, մեկ անգամ հասել են միասին։ [Նոր տեսարանի հաշվարկը](../game/verification/arda-worlds/frost/README.md#rendering) առանց WebGL-ի մոտ 4 մվ ավելի է տևել։ Thaw-ի փորձերի արդյունքները տրված են վերևում։

**Chime · Rosevault**։ Ժամը չորսին ԱԲ-ի տեսակավորող սարքի ազդանշանն ընդհատվում է։ Այդ պահին կայարանի բեռնակիրները պղնձե լարով միացնում են ռադիոյի արտաքին երկու հպակները։ Ռադիոյին ու սարքի բռնակի մեջ նույն ժամը ցույց տվող արույրե նշաններ կան։

- **Visit front line → Machine log → Sorter pause → 2×**։ Փնտրիր բաց թողնված զարկը լուսավոր գծիկների մեջտեղում։ **Clock echo**-ով վերադարձիր։
- **Visit front line → Visit crossing → Visit outpost → Crew mark → Radio link → 2×**։ Հետևիր սպիտակ ժապավենով նորոգված լարին։ **Station clock**-ով վերադարձիր։

[Կայարանի ալբոմը](../game/verification/arda-worlds/chime/index.html) բացվում է նաև առանց սերվերի։ Բոլոր 24 քարտեզներում միասին կա 46 լրացուցիչ շրջայց։ [Կայարանում և հարակից փողոցներում](../game/verification/arda-worlds/chime/rosevault-return.json) ստուգվել են երկու թիմերի 192 երթուղիներն ու 416 վերադարձները դռներից։ [Առանց WebGL-ի](../game/verification/arda-worlds/chime/README.md#canvas) նույն տեսարանը հաշվարկելիս 72 կադրերի միջնարժեքը 53,9 մվ-ից իջել է 40,85 մվ-ի։ Այլ քարտեզների բեռնման պահին դեռ կան երկար կադրեր։

**Vane · Saffron Tideworks**։ Բուժաշխատողները հանել են ջրանիվի վերևի թիակը, որ արկղը ձեռքով իջեցնեն։ Նույն սպիտակ զույգ գծերը կան թիակի, ճախարակի, վերամբարձ սարքի և դատարկ ամրակի վրա։

- **Visit front line → Crew mark → Open latch → 2×**։ Կքանստած դիրքից երևում են բաց կարմիր սողնակն ու մյուս փակ ամրակը։
- **Visit front line → Visit crossing → Visit machine → Machine log → Missing vane → 2×**։ Խոշորացնելիս դիտակետը բարձրանում է 8,58 մետրով։ Վերևում երևում է դատարկ ամրակը, ներքևում՝ ջրի մեջ իջնող թիակները։

[Ջրանիվի ալբոմը](../game/verification/arda-worlds/vane/index.html) բացվում է նաև առանց սերվերի։ 23 քարտեզում կա 44 լրացուցիչ շրջայց։ [Երկու թիմերով](../game/verification/arda-worlds/vane/saffron-return.json) ստուգվել են 88 երթուղի և անցումների 32 փորձ։ Թիմերի բոլոր մեկնարկերը պաշտպանված են այս քարտեզում։ [Բոտերի փորձերում](../game/verification/arda-worlds/vane/README.md#live-rooms) Saffron-ի ութ խաղերում էլ բոլոր երեք բոտերն օգտագործել են զենքը։

**Reed · Reedline Conservatory**։ Ջերմոցը հոսանքազրկվել է։ Մարդիկ փրկել են երեք եղեգի կտրոն։ ԱԲ-ի սարքը շարունակում է մեկ ազդանշան ստանալ։

- **Visit front line → Machine log → Broken feed → 2×**։ Կենտրոնական կամարի մուգ վահանակի վրա երևում են կտրված մալուխի ծայրերը։ Ներքևում վառված է սաթագույն ցուցիչը։
- **Visit front line → Visit crossing → Visit outpost → Crew mark → Nursery lamp → 2×**։ Բռնակից հետևիր լարին ու գտիր վառ մնացած լամպը։

[Ջերմոցի ալբոմը](../game/verification/arda-worlds/reed/index.html) բացվում է նաև առանց սերվերի։ 22 քարտեզում կա 42 լրացուցիչ շրջայց։ [Երկու թիմերն էլ](../game/verification/arda-worlds/reed/reedline-return.json) հասել են երկու դիտակետերին ու վերադարձել։ [Բոտերի փորձերում](../game/verification/arda-worlds/reed/README.md#amber-seat) նախկին ու նոր տարբերակներում էլ եղել է մեկ խաղ, որտեղ սաթագույն բոտը շարժվել է առանց կրակելու։ Կրակելու պահին նշանոցը շեղված էր։

**Flask · Tideglass Works**։ Ջրարգելակի փեղկը կիսաբաց է մնացել։ Մարդիկ դրա տակով ջուր են փոխանցում, իսկ ԱԲ-ի սարքն արձանագրում է խափանումը։

- **Visit front line → Crew mark → Sealed flasks → 2×**։ Պոմպի մոտ գտիր ոսկեգույն կաթիլով երեք տարաները։
- **Visit front line → Visit crossing → Visit machine → Machine log → Half-raised gate → 2×**։ Համեմատիր սարքի երկու գծերը փեղկի նշանի հետ։ Ներքևում երևում է նույն կնիքով տարան՝ պարանով ամրացված լաստի վրա։

[Ջրարգելակի ալբոմը](../game/verification/arda-worlds/flask/index.html) բացվում է նաև առանց սերվերի։ [Երկու թիմերով](../game/verification/arda-worlds/flask/tideglass-return.json) ստուգվել են պոմպի, անցումների և ջրաչափերի ճանապարհները։ Խոշորացնելիս դիտակետը բարձրանում է 4,55 մետրով, որպեսզի ամբողջությամբ երևան դրոշն ու ջրի վրայի տարան։ [Բոտի դիտարկումները](../game/verification/arda-worlds/flask/README.md#amber-seat) պահիր նախորդ փորձերի հետ։

**Trestle · Opal Viaduct**։ ԱԲ-ն շարունակում է ուղի գծել կոտրված ռելսի վրայով։ Մարդկանց կարմիր գիծն անցնում է կամարների տակով։

- **Visit front line → Crew mark → Footpath chart → 2×**։ Համեմատիր մեքենայի վրայի նշանն ու կայանի գծագրի երեք կետերը։
- **Visit front line → Visit crossing → Visit machine → Machine log → Stranded car → 2×**։ Տեսանելի են վագոնի հինգ պատուհանները, կախված մալուխի օղակն ու ներքևի անցուղին։

[Կամրջի ալբոմը](../game/verification/arda-worlds/trestle/index.html) բացվում է առանց սերվերի։ [Երկու թիմերով ստուգված](../game/verification/arda-worlds/trestle/opal-return.json) դիտակետը (14.45, 22) դիրքում է։ Նախորդ դիրքում տարբեր չափսերի էկրաններին կոճակը ծածկում էր վագոնի պատուհանները կամ կադրից դուրս էր մնում մալուխը։

[Salt Archive-ի կրկնակի ստուգման ժամանակ](../game/verification/arda-worlds/trestle/README.md) նախորդ տարբերակի երկու կարճ խաղերում բոտի կրակելու պահին ուղին փակ էր։ Նոր տարբերակի բոլոր չորս խաղերում երեք բոտերն էլ կրակել են։ Խաղի կանոնները մնացել են նույնը։

**Ledger · Salt Archive**։ Մարդիկ գրանցամատյանի պատճենը թաքցրել են աղի երկու կույտերի միջև։ Դարակի բռնակի տակ մնացել է ծալված թղթի անկյունը։ ԱԲ-ի երկու էկրանին էլ միջին շարքի երրորդ վանդակը դատարկ է։

- **Visit front line → Machine log → Dish reader → 2×**։ Ընդունիչի վրա գտիր տասնմեկ կապույտ ազդանշանների միջև սաթագույն եզրագիծը։
- **Visit front line → Visit crossing → Visit outpost → Crew mark → Paper drawer → 2×**։ Համեմատիր մութ դարակն ու ռադիոյի վրայի կարմիր նշանը։

[Արխիվի ալբոմը](../game/verification/arda-worlds/ledger/index.html) բացվում է նաև առանց սերվերի։ [Gun Game-ի երկու փորձերից մեկում](../game/verification/arda-worlds/ledger/salt-rooms.json) սաթագույն թիմի բոտը շարժվել է, բայց սարքի կիրառում չի գրանցվել։ [Նախորդ տարբերակում](../game/verification/arda-worlds/ledger/salt-earlier.json) էլ նույն դեպքը եղել է։ (22, 6) մեկնակետի ստուգման արդյունքները տես Trestle-ի բաժնում։

**Cistern · Dyer’s Cut**։ Ներկարարների սայլի երեք կաթիլներին համապատասխանում են նախշազարդ կտորի հետևի երեք կարասները։ ԱԲ-ի հաշվիչը գրանցել է երկուսը։ Չգրանցված երրորդի տեղում սաթագույն եզրագիծն է։

- **Visit front line → Crew mark → Hidden jars → Heron seal**։ 2× խոշորացմամբ կտեսնես [երեք կարասների](../game/verification/arda-worlds/cistern/hidden-jars-320-2x.png) ջրի նշանները։
- **Visit front line → Visit crossing → Visit outpost → Machine log → Census lens → Water census**։ Համեմատիր [պարանին կախված սկաների](../game/verification/arda-worlds/cistern/census-lens-320-2x.png) կաթիլներն ու հաշվիչի նշանները։

[Ներկարարների ալբոմը](../game/verification/arda-worlds/cistern/index.html) բացվում է նաև առանց սերվերի։ Նախնական դիտակետը խաղային սահմանից դուրս էր։ [Երկու թիմերի փորձերով](../game/verification/arda-worlds/cistern/dyer-return.json) ստուգված նոր կետից կարելի է առաջ գնալ և վերադառնալ։ Հետ մի տար տեսախցիկը։ Սահմանից մոտ 1 սմ է մնում։ [90 վայրկյանանոց խաղերում](../game/verification/arda-worlds/cistern/dyer-rooms.json) բոտերի առաջին խոցումները գրանցվել են մոտ 19.5 վայրկյանում։

**Vent · Cloudbell Conservatory**։ ԱԲ-ն ստուգում է պոմպերը։ Երկու փոքր կապույտ գծերից հետո կարմիր գագաթներն անցնում են ճնշման ոսկեգույն սահմանը։ Այգեպանները ձեռքով ամրացրել են տանիքի բաց փեղկը։

- **Visit front line → Machine log → Roof vent → Pressure spike**։ 2× խոշորացմամբ նայիր [օդափոխիչի կողքի հենակին](../game/verification/arda-worlds/vent/roof-vent-320-2x.png)։
- **Visit front line → Visit crossing → Visit outpost → Crew mark → Twin gauges → Glass dome**։ Համեմատիր [երկու սլաքները](../game/verification/arda-worlds/vent/twin-gauges-320-2x.png) և ջրի նշագիծը։

[Ջերմոցի ալբոմը](../game/verification/arda-worlds/vent/index.html) բացվում է նաև առանց սերվերի։ [Երկու թիմերն էլ](../game/verification/arda-worlds/vent/cloudbell-return.json) անցել են պտերների սեղանի կողքով։ Կանգնած դիրքում ամենափոքր բացը 3 սմ է։ Ուղեցույցի շրջադարձի կետն ընկնում է սեղանի շուրջ սահմանված գոտու մեջ։ Պահպանիր անցման շառավիղը և ստուգիր երկու ուղղությամբ։ [Բոտերի առաջին խոցումները](../game/verification/arda-worlds/vent/glass-rooms.json) գրանցվել են մոտ 15-րդ վայրկյանին։ Կարճ փորձից հետո ստուգիր նաև 90 վայրկյանանոց խաղերը։

**Rill · Rain Gardens**։ ԱԲ-ի տեսախցիկը ջերմոցի պատին ութ կանաչ նշան է գրանցել։ Ստորին շարքի կենտրոնում սաթագույն դատարկ վանդակն է։ Այգեպաններն իններորդ սածիլատուփը թաքցրել են կարված բրեզենտի տակ։ Կապույտ կաթիլը ցույց է տալիս, թե որ սերմերին է անձրևաջուր պետք։

- **Visit front line → Crew mark → Hidden tray** ճանապարհով անցիր պատի հետևը։ Կքանստած **2×** տեսքում գտիր [կաթիլը և պղնձե օղակները](../game/verification/arda-worlds/rill/hidden-tray-320-2x.png)։ **Rain leaf** կոճակով վերադարձիր սածիլների մոտ։
- **Visit front line → Visit crossing → Visit machine → Machine log → Rain gauge** ճանապարհով գտիր [ջրահավաք թասն ու չափիչը](../game/verification/arda-worlds/rill/rain-gauge-320-2x.png) տանիքի յոթ թերթիկով սարքի կողքին։ **Missing tray** կոճակով վերադարձիր տեսախցիկի մոտ ու հաշվի՛ր [վահանակի ութ նշանները](../game/verification/arda-worlds/rill/webgl-machine-2.jpg)։

[Երկու թիմերն էլ](../game/verification/arda-worlds/rill/canopy-races.json) հարթակին առաջինը հասել են 64-ական անգամ։ Պահպանվել են սերմերի փոխանակման բակի երկու մուտքերը, տնկիների երեք ցուցանմուշներն ու ջերմոցի միջանցքները։ [Սածիլանոցի ալբոմը](../game/verification/arda-worlds/rill/index.html) բացվում է նաև առանց ինտերնետի։ [Նկարները և ստուգումները](../game/verification/arda-worlds/rill/README.md)։

**Foundry · Kiln Arcade**։ Գիշերային հերթափոխի բուժակները չորրորդ կաղապարում սպիտակ բեկակալ են թողել։ Ոսկեգույն երկու կապերով այն ճանաչելի է բուժկետում, ձուլման գծի վրա և սայլակի կողքին։

- **Visit front line → Machine log → Trolley splint** ճանապարհով հասիր [սայլակին](../game/verification/arda-worlds/foundry/trolley-splint-320-2x.png)։ **2×** տեսքում խաղացողը կքանստում է։ **Casting queue** կոճակով վերադարձիր երեք ձուլվածքների մոտ։
- **Visit front line → Visit crossing → Visit outpost → Crew mark → Shift signal** ճանապարհով գտիր [ոսկեգույն կայծը](../game/verification/arda-worlds/foundry/shift-signal-320.jpg) ծխնելույզների միջև։ **Night furnaces** կոճակով վերադարձիր բուժկետ։

Կապույտ թիմի առաջին մեկնարկը 2,25 մ դեպի արևելք տեղափոխելուց հետո երկու թիմերից էլ հակառակորդին անմիջապես խոցելու հնարավորությունը վերացել է։ Հիմնական միջանցքի յոթ կետերը պահպանվել են։ [128 մրցավազքում](../game/verification/arda-worlds/foundry/canopy-races.json) թիմերը հարթակին առաջինը հասել են 62 և 66 անգամ։ [Ձուլարանի ալբոմը](../game/verification/arda-worlds/foundry/index.html) աշխատում է նաև առանց ինտերնետի։ [Նկարները և ստուգումները](../game/verification/arda-worlds/foundry/README.md)։

**Aperture · Parallax**։ Լեռան թիմը հաղորդագրությունն ուղարկում է ԱԲ-ի երկու սկանավորումների միջև։ Ռադիոյի ու մեծ աստղային ժամացույցի սլաքները ցույց են տալիս ոսկեգույն օղակի բացվածքը՝ ժամը մեկի ուղղությամբ։ Նույն բացվածքը կա ԱԲ-ի ոսպնյակի շուրջը։

- **Visit front line → Machine log → Star dial** ճանապարհով համեմատիր [երկու սանդղակները](../game/verification/arda-worlds/aperture/star-dial-320-1x.png)։ **2×** խոշորացմամբ ուսումնասիրիր [աստղային ժամացույցը](../game/verification/arda-worlds/aperture/star-dial-320-2x.png)։ **Blind interval** կոճակով վերադարձիր սարքի մոտ։
- **Visit front line → Visit crossing → Visit outpost → Crew mark → Mirror lane** ճանապարհով հասիր [երեք վեցանկյուն հայելիներին](../game/verification/arda-worlds/aperture/mirror-lane-320.jpg)։ Ձյան վրա նշված սլաքները տանում են դեպի գմբեթը։ **Listening dish** կոճակով վերադարձիր ռադիոյի մոտ։
- **Visit Photographic Plate Cabinet → Exposure I → Exposure II** քայլերով հետևիր [մի աստղի տեղաշարժին](../game/verification/arda-worlds/aperture/plates-320-2x.png)։ [Երթուղիների ստուգումը](../game/verification/arda-worlds/aperture/parallax-return.json) ներառում է պահարանի երկու բաց միջանցքները և գմբեթի երկու նկարված դռների մոտեցումները։ Բոտերն անցել են 62 հատված՝ առանց երթուղին վերահաշվարկելու։

[Դիտարանի ալբոմը](../game/verification/arda-worlds/aperture/index.html) բացվում է նաև առանց ինտերնետի։ [Նկարները և ստուգումները](../game/verification/arda-worlds/aperture/README.md) · [Նախորդ ալբոմը](../game/verification/arda-worlds/selvedge/index.html)

Երկու ուղղություններով ստուգել ենք 24 անցումները՝ քայլելով, վազելով ու կքանստած։ Պահպանվել են 286 գրանցված երթուղիների 196 217 կադրերի շարժումները։ Ստուգել ենք 384 մեկնարկային դիրք, 2 368 բոտային երթուղի ու 31 խաղասենյակ։ Ֆոնն ու քայլերը սկզբում լուռ են։ Խաղացողի ընտրությունը պահպանվում է նույն դիտարկիչում։ Մարդկանց խաղերի արդյունքները դեռ չենք չափել։

## Բոլոր 24 աշխարհների տեսարժան վայրերը

**Field journal → Landmarks** բաժնում ընտրիր լուսանկարը՝ հենց այդ տեսարժան վայրի դիմաց հայտնվելու համար։ Երևանի կայարանի թևավոր անիվից կարող ես անցնել Մոնրեալի անվագործի ժամացույցի մոտ, հետո **Back to Yerevan** կոճակով վերադառնալ նույն դիրքին ու խոշորացմանը։ Ցանկում կան բոլոր 24 աշխարհները։ **Find a city or landmark** դաշտում գրիր քաղաքի կամ տեսարժան վայրի անվան մի մասը։ Օրինակ՝ `montreal clock` որոնումը գտնում է Մոնրեալի անվագործի ժամացույցը։ [Որոնումը հեռախոսով](../game/verification/arda-cities/montreal-transom-studio/search-phone.png) · [Լուսանկարների ցանկը](../game/verification/arda-worlds/kiln-glaze-walk/landmarks-desktop.png) · [Ցանկը հեռախոսով](../game/verification/arda-worlds/kiln-glaze-walk/landmarks-phone.png)։

**Field journal → Guided walks** բաժնում կա 20 զբոսանք։ Որոնիր անունով կամ կանգառով։ Ուղեցույցը բացելիս սլաքն ու հեռավորությունը ցույց են տալիս հաջորդ կետը՝ մինչև առաջին քայլը։

Զբոսնելիս մոտեցիր տեսարժան վայրին ու նայիր դրա կողմը։ Խաղը ցույց կտա անունը և մի մանրուք, որը կարող ես գտնել կադրում։ Երևանում փորձիր հաշվել կայարանի թևավոր անիվի ութ ճաղերը։ Մելբուռնում փնտրիր A և R տառերի միջև հինգ ոսկեգույն գծերը։ Խաղային տեսարանի վրա սեղմիր **P**, որ քայլելիս պահես հենց այդ պահին երևացող կադրը՝ վայրի անունով։ Հեռախոսով օգտվիր **Save postcard** կոճակից։ **Scenic view** կոճակն անմիջապես տանում է նույն դիրքը։ [P ստեղնով պահված 24 բացիկները](../game/verification/arda-worlds/cloudbell-fern-nursery/world-postcards.jpg) · [24 տեսարժան վայրերի կադրերը](../game/verification/arda-worlds/scenic-field-notes/landmarks.jpg) · [Առաջին այցը հեռախոսով](../game/verification/arda-worlds/scenic-field-notes/walk-in-phone.png)։

Եթե ցանկանում ես նորից ներբեռնել բացիկը, մտիր **Field journal → Show → Postcards**։ Բացիր վերջին կամ ամրացված բացիկն ու ընտրիր **Download PNG**։ Ամրացված բացիկը հասանելի է նույն բրաուզերում նաև խաղից դուրս գալուց հետո։ [Ամրացված բացիկը հեռախոսով](../game/verification/arda-worlds/kiln-mosaic-setters-workshop/journal-download.png)։

## Rain Gardens-ի սերմերի զբոսանքը

Բացիր [Rain Gardens-ը](http://127.0.0.1:5081/?world=rain-gardens) ու ընտրիր **Explore world → Seed walk**։ Պահարանի երեք փաթեթների վրայի գծերը համեմատիր ծաղկանոցների ցուցանակների հետ․ մեկ գիծը նարնջագույն վաղենակինն է, երկուսը՝ կապույտ տերեփուկինը, երեքը՝ վարդագույն կոսմոսինը։ Փայտե անցումներով շրջանցիր կապույտ մարգը և վերջում սալապատ ճանապարհով դուրս եկ հյուսիսային դարպասից։ Ընդհատված զբոսանքը շարունակելու համար օրագրում ընտրիր **Guided walks → Rain Gardens → Resume walk**։ [Երթուղու կադրերը](../game/verification/arda-worlds/rain-gardens-seed-walk/seed-walk.jpg)։

Բոլոր 24 աշխարհներում տեսարանի վերևի աջ անկյունում կա **Expand view** կոճակ։ Ստեղնաշարով նույնը կարող ես անել **F**-ով։ Մեծացված տեսարանում կարող ես շարժվել, միացնել **2×** խոշորացումը և **Save postcard** կոճակով պահել ամբողջ կադրը։ **Restore view**-ը կամ **Esc**-ը վերադարձնում է զբոսանքի հուշումներն ու օրագիրը։ **Grid** կոճակով կադրը բաժանիր երեքական հավասար մասերի՝ հորիզոնն ու տեսարժան վայրը դասավորելու համար։ Բացիկը պահվում է առանց ուղեգծերի։ [Կադրման ցանցը Երևանում](../game/verification/arda-worlds/opal-arch-tracing-yard/framing-grid-phone.png) · [Մեծացված տեսարանը հեռախոսով](../game/verification/arda-worlds/rain-gardens-seed-walk/expanded-phone.png)։

## Alpine Observatory-ի լուսաթիթեղների պահարանը

Բացիր [դիտարանը](http://127.0.0.1:5081/?world=observatory) և ընտրիր **Explore world → Visit Photographic Plate Cabinet**։ Սեղմիր **Exposure I**՝ երկրորդ լուսահանմանը անցնելու համար։ Աջ թիթեղը հաստատուն է։ Ձախում տասնհինգ աստղ մնում են տեղում, իսկ մի լուսավոր կետ շարժվում է։ Փորձիր **2×** խոշորացմամբ կամ քայլիր պահարանի մյուս կողմը։ [Լուսաթիթեղների համեմատությունը](../game/verification/arda-worlds/observatory-plate-cabinet/cabinet-walk.jpg)։

## Մելբուռնի տրամվայի ցուցանակների արհեստանոցը

Բացիր [Մելբուռնը](http://127.0.0.1:5081/?world=melbourne) և ընտրիր **Explore world → Book walk**։ Գրքերի փոխանակման կետից շարունակիր մինչև կանաչ տրամվայը։ Ռելսերի այս կողմում՝ կանգառից մի փոքր հարավ, **BLINDS** սլաքը ցույց է տալիս արհեստանոցի դուռը։ Մոտեցիր գլանին ու սեղմիր **Turn blind**։ Նույն կտավի վրա ապակեպատ կամարի նշանը փոխվում է փետուրի նշանով, իսկ **Glasswing Arcade** գրությունը՝ **Feather Press**-ով։ Մյուս դուռը բացվում է դեպի հարավային անցում։ [Ցուցանակը խաղում](../game/verification/arda-worlds/melbourne-destination-blind/workshop-walk.jpg) · [Տեսարանը հեռախոսով](../game/verification/arda-worlds/melbourne-destination-blind/phone.png)։

## Տոկիոյի թղթե հովանոցների բակը

Բացիր [Տոկիոն](http://127.0.0.1:5081/?world=tokyo) ու ընտրիր **Explore world → Market walk**։ Սոբայի խոհանոցից դուրս արի սպիտակ լապտերի կողքի դռնով։ Շրջանցիր Lantern Court-ը․ շուկայի արահետը տանում է հովանոցների բակի արևելյան դարպասը։ Մի հենակին բամբուկե կմախքն է, մյուսին՝ նույն 24 կողերի վրա ձգված թուղթը։ **2×** խոշորացմամբ գտիր կապույտ կարկատանի կարերը։ Արևմտյան դարպասով կարող ես հասնել ձկան շուկա։ [Հովանոցները խաղացողի աչքերով](../game/verification/arda-worlds/tokyo-umbrella-yard/umbrella-walk.jpg) · [Բակը հեռախոսով](../game/verification/arda-worlds/tokyo-umbrella-yard/phone.png)։

## Երևանի կարասների բակը

Բացիր [Երևանը](http://127.0.0.1:5081/?world=yerevan) ու ընտրիր **Explore world → Station walk**։ Կայարանից անցիր ժամագործի մոտով մինչև Բրուտների նրբանցքի դարակը։ Դեմքով կանգնիր դեպի դարակը և պատի երկայնքով քայլիր ձախ՝ մինչև «ԿԱՐԱՍ» ցուցանակը։ Բակում կողք կողքի դրված են անավարտ անոթն ու թրծված կարասը։ **2×** խոշորացմամբ գտիր կավե գալարի ծայրը։ Մյուս դարպասը քեզ կվերադարձնի նրբանցք՝ տան դռան մոտ։ [Բակը խաղում](../game/verification/arda-worlds/yerevan-karas-yard/yard-walk.jpg)։

## Ինչպես վերադառնալ տեսարժան վայրից

Բոլոր 24 աշխարհներում **Scenic view** կոճակով կարող ես շեղվել զբոսանքից։ **Back to my spot** կոճակը քեզ վերադարձնում է նույն տեղը՝ նույն ուղղությամբ և խոշորացմամբ։ Եթե երթուղին բաց էր, կտեսնես այն շրջադարձի հուշումը, որտեղ կանգ էիր առել։ [Վերադարձ Քեյփ Թաունի առագաստների արհեստանոց](../game/verification/arda-worlds/scenic-return/cape-town.jpg)։

## Ռիոյի գործիքագործի արհեստանոցը

Բացիր [Ռիոն](http://127.0.0.1:5081/?world=rio-de-janeiro) և ընտրիր **Explore world → Rehearsal walk**։ Նոտակալի մոտից դուրս արի ձախ դարպասով ու Beco նրբանցքով թեքվիր աջ՝ դեպի **OFICINA** ցուցանակը։ Սեղանին կողք կողքի դրված են բաց ու պատրաստ կավակինյոները։ **2×** խոշորացմամբ համեմատի՛ր բաց իրանի երեք փայտե ամրակներն ու պատրաստ գործիքի չորս լարերը։ Մյուս դռնից փողոցով կարող ես հասնել նավերի նորոգման արհեստանոց։ [Արհեստանոցը քայլ առ քայլ](../game/verification/arda-worlds/rio-instrument-makers-bench/bench-walk.jpg)։

## Հեռախոսով շարժվելը բոլոր 24 աշխարհներում

**Explore world** բացելուց հետո սլաքների կողքի ընտրացանկից ընտրիր **Walk**, **Run** կամ **Crouch**։ Պահի՛ր առաջ կամ հետ սլաքը՝ շարժվելու համար։ Երկրորդ մատով կարող ես միաժամանակ շրջվել։ Կքանստած դիրքում տեսադաշտն իջնում է 38 սմ։ Նոր զբոսանքը սկսվում է քայլքով։ [Նույն սեղանը երկու դիրքից](../game/verification/arda-worlds/explore-touch-movement/bench.jpg)։

## Ստոկհոլմի քարտեզների տպագրատունը

Բացիր [Ստոկհոլմը](http://127.0.0.1:5081/?world=stockholm) ու ընտրիր **Explore world → Ferry walk**։ Տոմսարկղից ծածկապատ պատշգամբով հասիր քարտեզագրի սեղանին։ Սյան վրա կղզու պատկերով սլաքը տանում է դեպի նավամատույց։ Տաղավարի հետևում փնտրիր **TRYCK** ցուցանակը։ Տպագրատան սեղանին վեց կղզիները փորագրված են փայտի վրա, իսկ կապույտ դրոշմի վրա երևում են հայելային դիրքով։ **2×** խոշորացմամբ գտիր երեք համադրման խաչերը։ Ներսում **KAJ** դուռը տանում է դեպի նավամատույց ու տաղավար։ **BRO** դռնից թեքվիր ձախ և նավամատույցով վերադարձիր լաստանավի գրասենյակ։ [Տպագրատունը խաղացողի աչքերով](../game/verification/arda-worlds/stockholm-chart-print-room/print-room-walk.jpg)։

## Շրջվել մատով կամ մկնիկով

Բոլոր 24 աշխարհներում կարող ես մատով կամ մկնիկի ձախ կոճակը պահած՝ տեսարանը հորիզոնական քաշել ու շրջվել տեղում։ Հեռախոսով մի մատով պահիր առաջ գնալու սլաքը, մյուսով շրջվիր։ **2×** խոշորացմամբ նույն շարժումը երկու անգամ ավելի փոքր անկյունով է շրջում տեսախցիկը։ [Մեկ շարժում՝ փայտե կաղապարից մինչև կապույտ դրոշմ](../game/verification/arda-worlds/explore-drag-look/print-bench.jpg)։

## Saffron Tideworks-ի աղի տեսակավորման շենքը

Բացիր [Kiln Arcade-ը](http://127.0.0.1:5081/?world=kiln-arcade) և ընտրիր **Explore world → Salt walk**։ Կամրջի արևմտյան ծայրից բարձրացիր դիտահարթակ, ապա իջիր արևելյան թեքահարթակով։ Աղի երեք հատիկով սլաքը ցույց է տալիս **SALT** դուռը։ Ներսում վերևի մաղի անցքերը խոշոր են, ներքևինը՝ մանր։ Սեղանի մոտ **2×** խոշորացմամբ համեմատիր խոշոր, միջին ու մանր աղը։ **PANS** դուռը վերադարձնում է դեպի կամուրջ, իսկ **HALL** դռնից աջ թեքվելով կհասնես ջրի մակարդակի չափիչին։ [Սեղանն ու երկու մուտքերը](../game/verification/arda-worlds/saffron-salt-grading-shed/shed-walk.jpg)։

Լոբբիից բացած ցանկացած աշխարհում նույն երթը կգտնես **Field journal → Guided walks → Saffron Tideworks → Start walk** ճանապարհով։ Վերադարձի կոճակը տանում է նախորդ աշխարհում քո թողած տեղը։ Կամրջի վրա կանգառից հետո **Resume walk** կոճակով կարող ես շարունակել դիտահարթակից։ [Ուղին հեռախոսով](../game/verification/arda-worlds/saffron-salt-grading-shed/guide-phone.jpg)։

## Լիսաբոնի սալագործի բակը

Բացիր [Լիսաբոնը](http://127.0.0.1:5081/?world=lisbon) և ընտրիր **Explore world → Visit Miradouro do Ascensor**։ Ապաստարանի մոտից հրապարակով քայլիր դեպի արևելք ու մտիր **PEDRA** ցուցանակով բակ։ Ձախ կողմում սև ու սպիտակ քարերով ալիքը կիսատ է։ Գտիր ավազի մեջ թողած վեցանկյուն բույնն ու կողքին դրված բազալտե քարը, հետո աջ կողմի ավարտված նախշում գտիր նույն քարը։ **MIRADOURO** դարպասը վերադարձնում է դեպի դիտահարթակ, **AZULEJO** դարպասը՝ սալիկապատ նրբանցք։ [Բակը խաղացողի աչքերով](../game/verification/arda-worlds/lisbon-calcada-pavers-yard/yard-walk.jpg)։

Բոլոր 24 աշխարհներում տեսարանը մոտեցնելու համար երկու մատդ իրարից հեռացրու, իսկ լայն տեսքին վերադառնալու համար՝ մոտեցրու։ Համակարգչով նույնը կարող ես անել տեսարանի վրա մկնիկի անիվը պտտելով։ Խոշորացնելիս մնում ես նույն տեղում ու նայում նույն ուղղությամբ։ [Լիսաբոնի քարերն ու ցուցանակները](../game/verification/arda-worlds/lisbon-calcada-pavers-yard/player-postcards.jpg)։

## Գյումրիի անիվագործի բակը

Բացիր [Գյումրին](http://127.0.0.1:5081/?world=gyumri) և ընտրիր **Explore world → Courtyard walk**։ Բրուտի արհեստանոցից դուրս կգաս ծիրանենու բակ։ Այնտեղից հետևիր գետնի վրա պատկերված անիվներին դեպի արևմուտք և մտիր **WHEELS** դարպասով։ Բակին կարելի է հասնել նաև կառքի կամարի կողքի նրբանցքով։ [Կամարից մինչև արհեստանոց](../game/verification/arda-worlds/gyumri-wheelwrights-yard/yard-walk.jpg)։

Մոտեցիր ձախ՝ կիսատ անիվին։ Հենակի վրա դրված շյուղի ծայրը համապատասխանում է անիվի կենտրոնի դատարկ բնին։ **Fit spoke** կոճակով շյուղը տեղադրիր բնի մեջ, իսկ **Remove spoke** կոճակով վերադարձրու հենակին։ Աջ կողմում համեմատության համար ամբողջական անիվն է՝ երկաթե օղով։ **ARCH** ելքը տանում է դեպի կառքի կամարն ու պղնձագործը, **APRICOT** ելքը՝ դեպի ծիրանենին ու բրուտի արհեստանոցը։ [Շյուղը տեղադրելուց առաջ ու հետո](../game/verification/arda-worlds/gyumri-wheelwrights-yard/fit-spoke.jpg)։

Բոլոր 24 աշխարհներում խաղային տեսարանի վրա **Z** սեղմելով կարող ես անցնել 1× և 2× խոշորացման միջև՝ նույնիսկ քայլելիս։ Հեռախոսով նույնն արա երկու մատով, իսկ մկնիկով՝ անիվը պտտելով։

## Քեսթրելի ճոպանուղու կարգավարի սենյակը

Բացիր [Քեսթրելի ճոպանուղին](http://127.0.0.1:5081/?world=kestrel-cableway) և ընտրիր **Explore world → Carrier walk**։ Անցիր կայանած վագոնի միջով․ ձախ պատուհանից երևում է կարմիր ճախարակը։ Իջիր հյուսիսային թեքահարթակով և մտիր **DISPATCH** դռնով։ Սեղանի ձախ ծայրում հովտի կայարանն է։ **Send to summit** կոճակով արույրե վագոնը հասցրու գագաթ, ապա **Return to valley** կոճակով վերադարձրու այն։ **WINCH** դուռը տանում է դեպի մեխանիզմների սրահ։ Զբոսանքն իր երեք կանգառով հասանելի է նաև **Field journal → Guided walks** ցանկում։ [Խաղի լուսանկարներ](../game/verification/arda-worlds/kestrel-cableway-dispatch-office/office-walk.jpg) · [Երկու թիմերի անցումները](../game/verification/arda-worlds/kestrel-cableway-dispatch-office/release-walk.json)։

## Ռիդլայնի եղեգնագործի ծածկը

Բացիր [Ռիդլայնը](http://127.0.0.1:5081/?world=reedline-conservatory) և ընտրիր **Explore world → Weaver walk**։ Թռչնադիտարանի փեղկերի մոտից կողքի դռնով դուրս արի և փայտե արահետով քայլիր մինչև **WEAVE** նշանը։ Ծածկի տակ ձախ խսիրի ծայրից մի ազատ շերտ է դուրս գալիս։ **Weave strip** կոճակով անցկացրու այն հինգ ուղղաձիգ շերտերի միջով, իսկ **Lift strip** կոճակով նորից բարձրացրու։ Աջ նմուշի հյուսքը կարող ես համեմատել 2× խոշորացմամբ։ **HIDE** դարպասը տանում է դեպի թռչնադիտարան, **SEDGE** դարպասը՝ դեպի բուսանմուշների տաղավար։ [Ծածկը խաղում](../game/verification/arda-worlds/reedline-rush-weavers-shelter/shelter-walk.jpg) · [Երթերն ու բացիկները](../game/verification/arda-worlds/reedline-rush-weavers-shelter/playtest.json)։

Բոլոր 24 աշխարհներում **N** սեղմելով կամ կողմնացույցին հպվելով կարող ես շրջվել դեպի հյուսիս։ Դիրքդ ու խոշորացումը պահպանվում են։ Եթե բացել ես զբոսանքի ուղեցույցը, նրա սլաքն անմիջապես ցույց է տալիս հաջորդ կանգառի ուղղությունը։

## Harbor-ի ձկնորսական ցանցերի արհեստանոցը

Բացիր [Harbor-ը](http://127.0.0.1:5081/?world=harbor) և ընտրիր **Explore world → Visit Net Mending Shed**։ Ներկված լողանները տանում են դեպի նավամատույցի արհեստանոց։ Առաջին ցանցի կենտրոնում պատռվածք կա։ Երկրորդում հետևիր նարնջակարմիր թելին ու տես, թե ինչպես է այն լրացնում բացակայող վանդակները։ Կողքին նույն թելով փայտե մաքոքն է։ Անցիր մյուս դռնով ու վերադարձիր նավամատույց։ **Scenic view**-ից կրկին կտեսնես ալիքապատնեշի նշանը։ [Ցանցերը խաղացողի աչքերով](../game/verification/arda-worlds/harbor-net-mending-shed/mending-walk.jpg) · [Մանրամասները հեռախոսով](../game/verification/arda-worlds/harbor-net-mending-shed/phone.png)։

Հարավային նավամատույց հասնելու համար ընտրիր **Explore world → Quay walk**։ Արհեստանոցի պատռված ցանցի մոտից դուրս արի նույն դռնով ու քայլիր դեպի **PILOT** նշանը։ Բարձրացիր փայտե կամրջակով․ ձողի վրա երկու բաց գծերը հին մակընթացությունների հետքերն են։ Դրանցից ներքև փայտի մուգ եզրը ցույց է տալիս վերջին թրջված հատվածը։ Նույն հետքերը գտիր ծովում՝ նավակի կողքի ցցի վրա։ Արևելյան թեքահարթակով կարող ես վերադառնալ արհեստանոց։ Հարթակից **Save postcard** կոճակով պահած բացիկը կրում է **Pilot Landing** անունը։ [Նավամատույցը խաղում](../game/verification/arda-worlds/harbor-pilot-landing/landing-walk.jpg) · [Երկու թիմերի երթերը](../game/verification/arda-worlds/harbor-pilot-landing/release-walk.json)։

## Reedline Conservatory-ի բոշխի նմուշների տաղավարը

Բացիր [Reedline Conservatory-ն](http://127.0.0.1:5081/?world=reedline-conservatory) և ընտրիր **Explore world**։ Սերմերի գրադարանի արևմտյան մուտքից հետևիր այգու արահետին։ Մարգերի վերջում ցուցանակը ճանապարհը ցույց է տալիս դեպի **Sedge Mounting House**։ Արևմտյան պատի առաջին թերթի վրա բույսն ունի երեք ուղղաձիգ հասկիկ, իսկ երկրորդ թերթի վրա հասկիկները կախված են։ Նույն ձևերը գտիր կենդանի բույսերի վրա։ Հյուսիսային դռնով կարող ես վերադառնալ այգի։ **Visit Sedge Pool Bird Hide** կոճակը տանում է թռչունների դիտակետ։ [Տաղավարը խաղացողի աչքերով](../game/verification/arda-worlds/reedline-sedge-herbarium/mounting-walk.jpg) · [Նմուշները հեռախոսով](../game/verification/arda-worlds/reedline-sedge-herbarium/phone.png)։

## Բացիկների հավաքածու՝ բոլոր 24 աշխարհներից

**Explore world** ռեժիմում ընտրիր տեսարանը և սեղմիր **Save postcard**։ Բացիր **Field journal**, **Show** ցանկից ընտրիր **Postcards** և վերջին կադրի տակ սեղմիր **Pin postcard**։ Ամրացված բացիկը կարող ես վերաբացել նույն բրաուզերում նաև հաջորդ այցելության ժամանակ։ Պահպանվում են հենց ներբեռնած պատկերը և վայրի մակագրությունը՝ ներառյալ 2× մոտեցմամբ կադրերը։ **Remove** կոճակով բացիկը հեռացնում ես հավաքածուից։ [Rain Gardens-ի ու Երևանի բացիկները](../game/verification/arda-worlds/pinned-postcards/journal.jpg)։

## Salt Archive-ի աղի նմուշների սրահը

Բացիր [Salt Archive-ի լոբբին](http://127.0.0.1:5081/?world=salt-archive), ապա ընտրիր **Explore world → Visit Core Gallery**։ Սրահում երեք կիսագլանաձև նմուշ կա։ Յուրաքանչյուրի հարթ կտրվածքի վրա գտիր կարմիր շերտը, հետո նմուշի տակ հաշվի՛ր մեկ, երկու կամ երեք գծիկները։ Գծագրի վրա նույն գծիկներով նշված սյունը ցույց է տալիս շերտի բարձրությունը։ **2×** կոճակով կարելի է մոտիկից տեսնել նաև բյուրեղների խորացումները։ Նմուշների արևմտյան կողմով անցիր դեպի գծագիրը և հյուսիսային ելքը։ [Սրահի պատկերները](../game/verification/arda-worlds/salt-core-gallery/gallery-walk.jpg) · [Անցումը հեռախոսով](../game/verification/arda-worlds/salt-core-gallery/phone.png)։

## Tideglass Works-ի չափման կայանը

Բացիր [Tideglass Works-ը](http://127.0.0.1:5081/?world=tideglass-works), ընտրիր **Explore world → Visit Float Gauging Channel**։ Ձախ ավազանի կանաչ լողանի բրոնզե օղակը ջրի հետ նույն բարձրության վրա է՝ 60 սմ։ Աջ ավազանի սաթագույն լողանը ցույց է տալիս 110 սմ։ **2×** կոճակով մոտիկից երևում են չափաձողերի թվերն ու սլաքները։ Երկու ավազանների արանքում փայտե կամրջակն է։ Հյուսիսային թեքահարթակով իջնելիս արահետը տանում է դեպի լողանների սրահ։ **Scenic view**-ը վերադարձնում է պրիզմայի մոտ։ [Կայանը խաղացողի աչքերով](../game/verification/arda-worlds/tideglass-float-channel/channel-walk.jpg) · [Երկու լողանները հեռախոսով](../game/verification/arda-worlds/tideglass-float-channel/phone.png)։

**Gauge walk** զբոսանքը հասանելի է օրագրում։ Երկու թիմով անցել ենք կանաչ և սաթագույն լողաններից մինչև կամրջակ ու Float Hall։ Հեռախոսով թվերը կարդալու համար օգտվիր 2× խոշորացումից։ [Կադրեր](../game/verification/arda-worlds/tideglass-gauge-walk/gauge-walk.jpg) · [Փորձարկում](../game/verification/arda-worlds/tideglass-gauge-walk/two-player-route.json)։

## Rain Gardens-ի սերմերի փոխանակման տաղավարը

Բացիր [Rain Gardens-ի լոբբին](http://127.0.0.1:5081/?world=rain-gardens), ապա ընտրիր **Explore world → Visit Seed Exchange**։ Փայտե տաղավարում երեք փաթեթ կա։ Դրանց վրա պատկերված են նարնջագույն վաղենակ, կապույտ տերեփուկ և վարդագույն կոսմոս։ **2×** կոճակով մոտիկից նայիր ծաղկաթերթերին։ Մարգերի մոտ փնտրիր նույն ծաղիկը և փաթեթի վրայի մեկ, երկու կամ երեք գծիկը։ Մարգերի միջով արահետը հասնում է հյուսիսային ելքին։ **Scenic view**-ը վերադարձնում է անձրևաջրի մակարդակաչափի մոտ։ [Տաղավարն ու մարգերը](../game/verification/arda-worlds/rain-gardens-seed-exchange/exchange-walk.jpg) · [Հեռախոսով անցումը](../game/verification/arda-worlds/rain-gardens-seed-exchange/phone.png)։

## Kiln Arcade-ի ջնարակի փորձանմուշների բակը

Բացիր [Kiln Arcade-ը](http://127.0.0.1:5081/?world=kiln-arcade) ու ընտրիր **Explore world → Glaze walk**։ Ցածր սեղանի հում կավի վրա գտիր դրոշմված ծաղիկը, տերևներն ու ալիքները։ Նույն նախշերը համեմատիր ուղղաձիգ դարակի թրծված սալիկների հետ։ Այստեղից հատակի կապույտ ու մեղրագույն սլաքները տանում են խճանկարագործի ձախ սեղանի մոտ։ Եթե ընդհատես զբոսանքը, օրագրում գտիր **Kiln Arcade · Glaze walk** տողն ու սեղմիր **Resume walk**։ [Երեք կանգառները խաղում](../game/verification/arda-worlds/kiln-glaze-walk/player-walk.jpg)։

Ընտրիր **Archive → Kiln Arcade → Explore world → Visit Glaze Test Yard**։ Նայիր հում կավի երեք սալիկներին․ առաջինի վրա ծաղիկ է, երկրորդին՝ տերև, երրորդին՝ ալիքներ։ Հետո մոտեցիր թրծված նմուշներին ու գտիր նույն նշանները մեղրագույն, կանաչ և կապույտ ջնարակների տակ։ Կանաչ սալիկին **2×**-ով երևում են ջնարակի մանր ճաքերը։ Բակի հյուսիսային ելքի մոտ վառարանի հենակներով արկղն է։ **Scenic view** կոճակը վերադարձնում է թրծման կոների մոտ։ [Բակի պատկերները](../game/verification/arda-worlds/kiln-glaze-test-yard/yard-walk.jpg) · [Երթուղին հեռախոսով](../game/verification/arda-worlds/kiln-glaze-test-yard/phone.png)։

Թրծված սալիկների մոտից հետևիր կապույտ ու մեղրագույն սլաքներին մինչև **MOSAIC** դուռը։ Խճանկարագործի սեղանի աջ նմուշն ունի ութ ծաղկաթերթ, իսկ ձախ նմուշի վերջին թերթիկը կողքի դարակի վրա է։ Մոտեցիր ձախ նմուշին, միացրու **2×**, հետո սեղմիր **Seat petal**։ Նայիր թերթիկի եզրով անցնող շաղախի բարակ գծին։ **Lift petal** կոճակով կարող ես կտորը վերադարձնել դարակին։ Հարավային **ARCADE** դռնով դուրս կգաս դեպի վառարանի սրահ։ [Արհեստանոցը խաղացողի աչքերով](../game/verification/arda-worlds/kiln-mosaic-setters-workshop/player-walk.jpg) · [Երկու թիմերի անցումները](../game/verification/arda-worlds/kiln-mosaic-setters-workshop/release-walk.json)։

## Cinder Library-ի գրքակազմատան բակը

Ընտրիր **Archive → Cinder Library → Explore world → Visit Marbled Endpaper Court**։ Գրքակազմատան արևմտյան մուտքից հասնում ես ներկամանին։ Սանրի ատամների տակ նայիր ներկի ոլորքներին, հետո համեմատիր դրանք առաջին դարակի կողք կողքի կախված երկու թերթերի հետ։ **2×** կոճակով նախշը կարելի է մոտիկից տեսնել։ Անցիր երկու դարակների արանքով ու հյուսիսից շրջվիր․ շրջված թերթի ներկված երեսն այդ կողմից է երևում։ **Scenic view** կոճակը վերադարձնում է կարի շրջանակի մոտ։ [Բակը խաղացողի աչքերով](../game/verification/arda-worlds/cinder-endpaper-court/court-walk.jpg) · [Երթուղին հեռախոսով](../game/verification/arda-worlds/cinder-endpaper-court/phone.png)։

## Մանրամասները մոտիկից՝ բոլոր 24 աշխարհներում

**Explore world** ռեժիմում սեղմիր **2×**՝ նույն տեղից տեսարանը խոշորացնելու համար։ Օրինակ՝ Երևանի ժամագործի մոտ կտեսնես առանձին ատամնանիվները, իսկ Քեյփ Թաունի սառցատանը՝ կշեռքի սլաքը։ **Save postcard** կոճակը պահում է էկրանին երևացող խոշորացված կադրը։ Կրկին սեղմիր **2×**՝ լայն տեսքին վերադառնալու համար։ [Երեք տեսարան՝ լայն և խոշորացված](../game/verification/arda-worlds/explore-magnifier/wide-to-close.jpg)։

## Օպալի ուղեկամրջի մութ խցիկը

Ընտրիր **Archive → Opal Viaduct → Explore world → Visit Viaduct Camera Obscura**։ Հարավային մուտքի սլաքով անցիր լուսափակ միջնորմի կողքով։ Ներսում սեղանին կտեսնես դրսի կամարաշարի շրջված պատկերը․ արևն ընկնում է ներքևի ձախ անկյունում։ Դուրս արի հյուսիսային դռնով ու կանգնիր հատակի բրոնզե հետքերի վրա։ Բաց շրջանակի միջով նույն արևը վերևի աջ կողմում է։ **Scenic view** կոճակը տանում է կամրջի հենարանին։ [Խցիկի տեսարանները](../game/verification/arda-worlds/opal-camera-obscura/chamber-walk.jpg) · [Երթուղին հեռախոսով](../game/verification/arda-worlds/opal-camera-obscura/phone.png)։

[Opal Viaduct-ում](http://127.0.0.1:5081/?world=opal-viaduct) ընտրիր **Explore world → Visit Arch Tracing Yard**։ Կամրջի կողմից մտիր **ARCH** ցուցանակով դարպասով ու թեքվիր աջ։ Ծածկի տակ յոթ քարից շարված կամարն է։ Գտիր մեջտեղի ոսկեգույն քարը և կողքի բնական չափի գծագրի վրա հաշվիր վեց ներքին միացումները։ Գծագրի կախալարի ծանրոցը ցույց է տալիս կիսաշրջանի կենտրոնը։ Հյուսիսային դարպասից արահետը տանում է մութ խցիկ։ [Բակի կադրերը](../game/verification/arda-worlds/opal-arch-tracing-yard/yard-walk.jpg) · [Երկու թիմերի երթերը](../game/verification/arda-worlds/opal-arch-tracing-yard/two-player-route.json)։

## Cloudbell-ի անձրևաշղթայի բակը

Ընտրիր **Archive → Cloudbell Conservatory → Explore world → Visit Rain Chain Court**։ Մոտեցիր երեք պղնձե բաժակներին։ Կաթիլը վերևից իջնում է շղթայով, իսկ թասի ջրի վրա օղակներ են տարածվում։ Թասի ելքից հետևիր քարե ջրանցքներին մինչև ջրամբարն ու երկար վաքը։ Արահետը հյուսիսից էլ բաց է։ **Scenic view** կոճակով կարող ես վերադառնալ հին **Fog chimes** տեսարանին։ [Բակի լուսանկարները](../game/verification/arda-worlds/cloudbell-rain-chain-court/rain-walk.jpg) · [Կաթիլի ընթացքը խաղում](../game/verification/arda-worlds/cloudbell-rain-chain-court/rain-cycle.webp)։

Բացիր [Cloudbell-ը](http://127.0.0.1:5081/?world=cloudbell-conservatory) և ընտրիր **Explore world → Overflow walk**։ Սկսիր կախված պղնձե բաժակներից։ Երկար վաքի հեռավոր պատին գտիր ջրթողքը․ բրոնզե կափարիչների շարքը տանում է դեպի պտերների տնկարանի արևելյան դարպասը։ Սեղանի ձախ թաղարում երիտասարդ տերևը դեռ ոլորված է։ Աջ թաղարի բացված տերևի վրա 2× խոշորացմամբ կարելի է հաշվել ութ զույգ տերևիկ։ Հարավային դարպասով կվերադառնաս ջերմոցի արահետ։ [Տնկարանը խաղում](../game/verification/arda-worlds/cloudbell-fern-nursery/nursery-walk.jpg) · [Երկու թիմերի երթերը](../game/verification/arda-worlds/cloudbell-fern-nursery/release-walk.json)։

## Քեսթրելի ճոպանուղու զննման խցիկը

Ընտրիր **Archive → Kestrel Cableway → Explore world → Visit Parked Inspection Carrier**։ Հարավային թեքամուտքով բարձրացիր խցիկ։ Ձախ դիտանցքից երևում են ճախարակի թմբուկն ու վերևի կարմիր անիվը։ Աջում՝ ծալովի նստարանի մոտ, կարող ես մոտիկից նայել ճոպանի նմուշներն ու ծակոտված զննաթերթը։ Դուրս արի հյուսիսային դռնով։ Եթե ուզում ես խցիկը գտնել ոտքով, **Scenic view** կոճակով գնա ճոպանի կցվածքին, մտիր սրահ և արևելյան ելքի մոտ գտիր խցիկի պատկերը։ Բակի սլաքները տանում են հարավային դուռը։ [Խցիկն ու ճոպանուղին խաղում](../game/verification/arda-worlds/kestrel-inspection-carrier/carrier-walk.jpg) · [Երթուղին հեռախոսով](../game/verification/arda-worlds/kestrel-inspection-carrier/phone.png)։

## Սաֆրոնի աղավազանների կամուրջը

Ընտրիր **Archive → Saffron Tideworks → Explore world → Visit Salt Pan Footbridge**։ Բարձրացիր կամրջի վրա։ Հարավային բազրիքին կգտնես աղավազանների քարտեզը։ Նայիր **W** սլաքի ուղղությամբ․ ջրանցքի այն կողմում երևում են անիվն ու հինգ ջրարգելակները։ Կարող ես իջնել մյուս ափը կամ **Scenic view** կոճակով վերադառնալ մակընթացության գրանցիչին։ Բոլոր 24 աշխարհների **Explore world** ռեժիմում **Facing** ցուցիչը ցույց է տալիս՝ որ ուղղությամբ ես նայում։ [Կամրջի ութ տեսարան](../game/verification/arda-worlds/saffron-salt-pan-bridge/bridge-walk.jpg) · [Քարտեզն ու ջրարգելակները հեռախոսով](../game/verification/arda-worlds/saffron-salt-pan-bridge/phone.png)։

## Ռիդլայնի թռչնադիտարանը

Լոբբիում բացիր **Archive**, ընտրիր **Reedline Conservatory → Explore world**։ **Visit Sedge Pool Bird Hide** կոճակը տանում է փայտե արահետի ճյուղավորմանը։ Հետևիր բրոնզե թռչնահետքերին և մտիր **HIDE** ցուցանակի տակով։ Բաց փեղկերից երևում է կղզյակի վրա կանգնած մոխրագույն տառեղը։ Աջ կողմի դարակին կարող ես մոտիկից նայել թռչնի էսքիզը, իսկ կողային դռնից վերադառնալ արահետ։ **Scenic view** կոճակով հասնում ես հերբարիումին։ [Լճակի վեց կադրերը](../game/verification/arda-worlds/reedline-bird-hide/pool-walk.jpg) · [Արահետն ու դիտակետը հեռախոսով](../game/verification/arda-worlds/reedline-bird-hide/phone.png)։

## Մելբուռնի տպագրական ներկերի արհեստանոցը

Ընտրիր **Melbourne → Explore world → Visit Feather Press**։ Մտիր տպարան, անցիր տպագրական հաստոցի կողքով ու ձախ կողմի հետևի դռնով դուրս արի նրբանցք։ Դիմացի պատի **INK →** սլաքը ցույց է տալիս արհեստանոցի մուտքը։ Ներսում քարի վրա ներկի գլանիկ է ու տրամվայի փորձատպությունը։ **EXIT** դուռը տանում է հրապարակ, որտեղից նույն խանութը կճանաչես **INK WORKS** ցուցանակով։ [Հրապարակից մինչև տպարան](../game/verification/arda-cities/melbourne-colour-works/square-to-press.jpg) · [Նրբանցքը հեռախոսով](../game/verification/arda-cities/melbourne-colour-works/delivery-lane.png)։

## Մարաքեշի գորգագործի արհեստանոցը

Ընտրիր **Marrakesh → Explore world → Dyers’ walk**։ Ներկարարների շուկայում չորրորդ կանգառից հետ նայիր դեպի դարպասը։ Առաջին **LOOM** սլաքով գնա ձախ, երկրորդով՝ աջ, գծավոր ծածկերի տակ։ Ձախ կողմի **TAPIS** դուռը բացվում է դեպի դազգահը։ Ներսում կարող ես **Save postcard**-ով պահել *Souk Weaving Room* բացիկը և **COUR** դռնով դուրս գալ ներկարարների բակ։ [Երկու սլաքները հեռախոսով](../game/verification/arda-cities/marrakesh-souk-loom/loom-directions.png) · [Շուկայից մինչև բակ](../game/verification/arda-cities/marrakesh-souk-loom/souk-to-yard.jpg)։

## Բոլոր 24 աշխարհների տեսարժան կետերը

Լոբբիում ընտրիր աշխարհը, բացիր **Explore world**, ապա սեղմիր **Scenic view**։ Հայտնվում ես նոր մանրամասնի դիմաց ու կարող ես հենց այդտեղից քայլել։ **Save postcard**-ը պահում է տեսարանը տվյալ վայրի անունով։ Քաղաքների ցանկի **Archive** կոճակով բացվում են նաև 13 սկզբնական աշխարհները։ [11 քաղաքների կադրեր](../game/verification/arda-worlds/scenic-views/cities.jpg) · [13 սկզբնական աշխարհների կադրեր](../game/verification/arda-worlds/scenic-views/arenas.jpg) · [Դիտակետը հեռախոսով](../game/verification/arda-worlds/scenic-views/phone.png)

## Օրագրի լուսանկարները

Երբ որևէ վայրի կնիք վաստակես, բացիր **Field journal → Photo album** և ընտրիր այդ վայրի լուսանկարը։ Եթե լուսանկարը փոքրացվել է էկրանին տեղավորվելու համար, **Actual size** կոճակով կարող ես մոտիկից նայել մանրամասներին։ Լուսանկարը փակելիս վերադառնում ես ալբոմի նույն նկարին։ Քո պահած վերջին բացիկը հասանելի է **Latest postcard** բաժնում։ [Ալբոմը հեռախոսով](../game/verification/arda-cities/journal-album-photo/phone.png)։

## Դեկտեմբերի 16․ Լիսաբոնի սալիկանկարչի արվեստանոցը

Լոբբիում ընտրիր **Lisbon → Explore world → Bakery walk**։ Շուկայի մեջտեղի սալիկապատ ցուցափեղկի **OFICINA** սլաքը տանում է դեպի արևելյան դարպաս։ Դուրս գալուց հետո հաջորդ սլաքով գնա մինչև ծիծեռնակներով կապտասպիտակ սալիկը։ Սա արվեստանոցի մուտքն է։ Անցիր նկարչի սեղանի կողքով ու **RUA** դռնով դուրս արի նրբանցք։ [Երթի վեց կադրերը](../game/verification/arda-cities/lisbon-tile-painter/market-to-lane.jpg)։

## Դեկտեմբերի 15-ի քաղաքային երթերը

Քեյփ Թաունում **Explore world → Harbour walk** երթով անցիր առագաստագործի արվեստանոցով ու իջիր նավամատույց։ Ափի եզրապատի **ICE** սլաքներին հետևիր՝ ջուրը ձախ կողմում պահելով։ Կապույտ սառցատանը կտեսնես կշեռքն ու սառույցով արկղերը։ Մյուս դուռը բացվում է դեպի առաքման նրբանցք։ [Սառցատան խաղային կադրերը](../game/verification/arda-cities/cape-ice-house/quay-to-lane.jpg)։

Գյումրիում ընտրիր **Explore world → Courtyard walk** ու քայլիր մինչև կառքի կամարը։ Կամարի տակ թավայի սլաքը ցույց է տալիս պղնձագործի ճանապարհը, կուժինը՝ բրուտի։ Պղնձագործի մուտքին պղնձե թավա է կախված։ Ներսում կտեսնես կռած թասերն ու մուրճը։ Կախովի թավաների կողքի դուռը տանում է նրբանցք։ [Արհեստանոցի խաղային կադրերը](../game/verification/arda-cities/gyumri-coppersmith/arch-to-lane.jpg)։

Երևանում ընտրիր **Explore world → Station walk**։ Հարթակում գնացքը պահիր աջ կողմում։ Ժամացույց պատկերող սլաքի կողքով մտիր «ՍՊԱՍԱՍՐԱՀ» գրությամբ դռնով։ Նստարաններից երևում է չվացուցակը։ Դուրս եկ «ՇՈՒԿԱ» գրությամբ դռնով ու դիմացի պատի սլաքի մոտ թեքվիր ձախ՝ դեպի ժամագործի խանութը։ [Հարթակից մինչև շուկա](../game/verification/arda-cities/yerevan-waiting-room/platform-to-market.jpg)։

Սեուլում ընտրիր **Explore world → Kiln walk**։ Թղթի սրահից քայլիր դեպի լուսնաձև սափորների արհեստանոցը։ Անցիր չորացման դարակի կողքով և հետևի դռնով դուրս եկ բակ։ [Երթի կադրեր](../game/verification/arda-cities/seoul-kiln-walk/paper-to-courtyard.jpg)։

Մոնրեալում ընտրիր **Explore world → Bicycle walk**։ Փակ շուկայի ծածկի տակից անցիր վաճառասեղանների միջով ու նրբանցքում փնտրիր անիվով ցուցանակը։ Արհեստանոցի կամարի տակով երևում է նորոգման հենակին ամրացված հեծանիվը։ Հետևի դռնից կհասնես առաքման բակ։ [Երթի կադրեր](../game/verification/arda-cities/montreal-bicycle-walk/market-to-yard.jpg)։

Մոնրեալում ընտրիր **Explore world → Visit Maple Transom Studio**։ Շուկայի կողմից մտիր **ATELIER** ցուցանակով դռնով։ Հյուսիսային պատուհանի կարմիր ու սաթագույն թխկու տերևը համեմատիր կողքի թղթե գծագրի հետ։ Երկուսի վրա էլ **2×** խոշորացմամբ գտիր երեք ջիղն ու աջ եզրի փոքր կտրվածքը։ Կողքի դռնից դուրս կգաս դեպի հեծանիվների արհեստանոցի բակ։ [Սրահի տեսարանները խաղում](../game/verification/arda-cities/montreal-transom-studio/studio-walk.jpg) · [Երկու խաղացողների անցումը](../game/verification/arda-cities/montreal-transom-studio/studio-peers.png)։

Գյումրիում ընտրիր **Explore world → Courtyard walk**։ Տուֆաշեն կամարի տակով անցիր բրուտի արհեստանոց, գտիր դազգահն ու ջնարակած կուժերի դարակը, ապա հետևի դռնով դուրս եկ ծիրանենու բակ։ Դազգահի մոտ օրագրում կստանաս Գյումրու կնիքը։ [Գյումրու խաղային կադրերը](../game/verification/arda-cities/gyumri-yard/city.jpg)։

Ստոկհոլմում **Ferry walk** երթով նավամատույցից մտիր **BILJETTER** ցուցանակով տոմսարկղը, կարդա մեկնման տախտակը և ծածկապատ պատշգամբով անցիր քարտեզագրի տաղավար։ Մարաքեշում **Dyers’ walk**-ի չորս կանգառները շուկայից տանում են ներկված կտորների ու տաշտերի մոտ, ապա դարպասով դուրս՝ նրբանցք։ **Save postcard**-ով պահած վերջին բացիկը կարող ես խոշորացնել **Field journal → Latest postcard** բաժնից, անգամ եթե այդ ընթացքում այցելել ես ուրիշ քաղաք։ [Խաղային կադրեր](../game/verification/arda-cities/ferry-and-indigo/cities.jpg)

Լիսաբոնում **Explore world → Bakery walk** երթը շուկայից տանում է **PADARIA** ցուցանակով հացատուն։ Անցիր հացի վաճառասեղանի ու սալիկապատ վառարանի կողքով և հետևի դռնով վերադարձիր փողոց։ Քեյփթաունում **Harbour walk** երթով շուկայից բարձրացիր առագաստագործի արվեստանոց և մյուս թեքահարթակով իջիր նավամատույց։ Բոլոր տասնմեկ քաղաքների երթերը հասանելի են **Field journal → Guided walks** ցանկից։ [Խաղային կադրեր](../game/verification/arda-cities/bakery-harbour/cities.jpg)

Մելբուռնում ընտրիր **Explore world → Book walk**։ Կազմարարի տնից քայլիր դեպի տրամվայի գիծը․ ծածկի տակ կտեսնես գրապահարանն ու ընթերցանության նստարանը։ Ռիո դե Ժանեյրոյում **Rehearsal walk**-ը շուկայից տանում է փորձի բակ՝ երաժիշտների աթոռների ու բաց նոտաների մոտ։ Բակից դուրս ես գալիս արևմտյան նրբանցքով։ Եթե այս վայրերից մեկի ներսում սեղմես **Save postcard**, բացիկի վրա քաղաքի անվան տակ կերևա նաև վայրի անունը։ [Խաղային կադրեր](../game/verification/arda-cities/books-and-music/cities.jpg)

Տոկիոյի լոբբիում ընտրիր **Explore world → Market walk**։ Ձկան շուկայի կշեռքի մոտից քայլիր մինչև մուգ կապույտ վարագույրները, ապա մտիր **Lantern Court** և գտիր սոբայի խոհանոցը։ Տոկիոյի ու Երևանի քայլերթերը նույն ներդիրում հիշում են իրենց կանգառներն առանձին։ Մատյանից ուրիշ քաղաք անցնելուց հետո **Back to …** կոճակը վերադարձնում է այն տեղը, որտեղ կանգնած էիր։ Ստոկհոլմում ջրաչափի կողքով հասնում ես **KAJ 07** ցուցանակին՝ քարտեզագրի տաղավարի մոտ։ [Շուկայի և նավամատույցի կադրեր](../game/verification/arda-cities/market-walk/cities.jpg)

Երևանի լոբբիում ընտրիր **Explore world → Station walk**։ Պահիր գնացքը աջ կողմում մինչև փողային ժամացույցով սլաքը, անցիր շուկան ու մտիր ժամագործի մոտ։ Կողքի դռնից դուրս գալով՝ հետևիր կապույտ կուժի նշանին մինչև բրուտների դարակը։ **Hide walk**-ը փակում է հուշումը։ Եթե դուրս ես եկել շրջագայությունից, նույն ներդիրում **Resume walk**-ը վերադարձնում է վերջին հասած կանգառին։ Լիսաբոնում հրապարակի ցուցանակից **Ascensor** ուղղությամբ կհասնես ֆունիկուլյորին, իսկ **Escada da Costura** ուղղությամբ՝ կարի սենյակի աստիճանին։ [Երթերի կադրեր](../game/verification/arda-cities/station-walk/routes.jpg)

Երևանի կայարանի շուկայի «ԺԱՄԱԳՈՐԾ» ցուցանակը տանում է ժամացույց նորոգողի սենյակ։ Լիսաբոնի վերին հրապարակում բացվել է ֆունիկուլյորի դիտակետը։ Քեյփթաունի նավամատույցում և Մոնրեալի շուկայում ներկված սլաքներն ուղղություն են ցույց տալիս դեպի արհեստանոցները։ Օրագրի **Still to visit** ցանկում մնացած վայրերն են, իսկ **Photo album**-ում՝ հավաքած կնիքների լուսանկարները։ [Խաղային կադրեր](../game/verification/arda-cities/station-streets/stations-and-signs.jpg)

Նավամատույցի **Quay Sail Loft** առագաստների արհեստանոցը Քեյփթաունում է, հեծանիվների **Atelier du Vélo**-ն՝ Մոնրեալում, իսկ **Indigo Dye Court** ներկարարների բակը՝ Մարաքեշում։ Լոբբիից բացիր **Explore world → Field journal**, ընտրիր վայրն ու սեղմիր **Go to entrance**։ Ներս մտնելիս կարող ես հավաքել տասնմեկ կնիքներից մեկը, իսկ **Save postcard**-ով պահել քո տեսարանը։ Հաջորդ գործը վերցրու թիմի [առաջադրանքների հերթից](../tasks/engineering/city-exploration.md)։

Սեուլում գործում է **Moon Jar Studio** խեցեգործական արհեստանոցը, Մելբուռնում՝ **Feather Press** տպարանը։ Սենսորային էկրանին պահիր **Walk** և **Turn** սլաքները։

Տոկիոյում կարող ես մտնել լապտերներով լուսավորված սոբայի բակ, Ռիո դե Ժանեյրոյում՝ երաժիշտների փորձատեղի, իսկ Ստոկհոլմում՝ ջրանցքի քարտեզագրի տաղավար։ Լոբբիից ընտրիր քաղաքը, սեղմիր **Explore world**, ապա՝ **Visit**՝ մուտքի մոտից սկսելու համար։ [Մուտքերն ու խաղային կադրերը](CITIES.md#շուկաներ-և-նավամատույցներ)

Երևանում մտիր կայարանամերձ տան բակով։ Վերին հարկից իջնելուց հետո ճաշասենյակի արևմտյան դուռը տանում է բրուտների նրբանցք։ Դռան դիմաց կտեսնես կավե սափորն ու փիրուզագույն կուժը, իսկ նրբանցքի դարպասից կարող ես դուրս գալ շուկա։ Լիսաբոնում խոհանոցից բարձրացիր կարի սենյակ։ Պատշգամբի արևելյան կողմից կապույտ սալիկներով սանդուղքն իջնում է դեպի հրապարակ։ [Քաղաքների ուղեցույց](CITIES.md)

## Ինչ վիճակում էր նախագիծը սկզբնական փոխանցման պահին

| Մասնիկ | Ինչ ստուգել |
|---|---|
| Խաղարկելի հիմք | `6d2504cc` Git տարբերակում առկա են ստուգված խաղի 766 կոդային ու մեդիա ֆայլերը և 1 գնագոյացման սկզբնաղբյուրը։ Նախկին 54918 պաշտոնական թողարկումն ու դրանից հետո 55339-ում խաղարկված Երևանի տունը նույն արտադրական շարքի տարբեր փուլերն են։ Սկզբնական փոխանցման հիմքը վերջինս էր՝ `2117ce75…`։ |
| Հաջորդ ինը բնակելի տներ | Յուրաքանչյուրի կոդն ու նյութերը առանձին են [քաղաքների պանակում](city-drafts/)։ Մարաքեշի և Ստոկհոլմի համար պահպանված են նաև հաջորդ խմբագրումները։ Ինը տան համատեղ թողարկումը կանգի պահին չէր ընդունվել։ |
| Թիմ և որոշումներ | [AGENTS.md](../AGENTS.md), [TEAM.md](../TEAM.md), [74 դերերի պրոֆիլներ](../.codex/agents/) և [Team Desk-ի նախագծային օրինակը](../plugins/team-desk/skills/team-desk/SKILL.md)։ PM 09 և PM 10 պահուստում էին։ Չատերի անվանումներն ու ուղղությունները վերարտադրելի են, իսկ հին չատերի նիստերը պատկանում են նախկին Codex միջավայրին։ |
| Սցենար և տեսք | [Հիմնադրի ընտրած անգլերեն «Last Hope» սցենար](../tasks/commercial/arda-last-hope-review-en.md), [պատկերի և ձայնի աղբյուրներ](../tasks/commercial/evidence/ARDA-TRAILER-NEW/last-hope-review/footage-and-sound.md), [Սաֆրոնի տեսողական օրինակը](../tasks/engineering/ux/full-game/saffron-tideworks/tide-hall-light-study.png)։ |
| Պատմություն | [Վեբի ընդունումներ և ութ PM-ի քարտ](../tasks/engineering/arda-web.md), [առևտրային և CX հանձնումներ](../tasks/commercial/production.md), [անվճար Pass](../tasks/company/ARDA-WEB-PASS-01.md), [արվեստի ծագում](../tasks/company/GAME-LEGAL-03.md), [դեկտեմբերի 13-ի քննարկում](../tasks/company/2026-12-13-general.md)։ Պատմական գրառման «հաջորդ» կամ «աշխատում է» ձևակերպումը վերաբերում է իր ամսաթվին։ |

Պահոցի փոխանցմամբ անցնում են նախագծի որոշումները, գործնական պատմությունն ու խմբագրվող աշխատանքը։ Նախկին մեքենայի անձնական հաշիվները, փոստային գաղտնիքները, վճարային հասանելիությունները, չատերի մասնավոր պատճեններն ու հում ցանցային գրառումները չեն փոխանցվում։ Ճանապարհային քարտում որպես արտեֆակտի անուն նշված հին նկարները, տեսագրությունները և թողարկման պահոցները տեղական պատմական ապացույցներ են։ Ընտրված դիտելի կադրերը հղված են [քաղաքների ուղեցույցում](CITIES.md)։
