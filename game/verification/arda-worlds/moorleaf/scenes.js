const scenes = [
  [
    {
      "title": "Switchyard",
      "motif": "Torn ticket",
      "note": "Վարորդները մի տրամվայ են թաքցրել ԱԲ-ի պարեկից։ Գտիր տոմսի պոկված կեսը։",
      "paths": [
        "M3 8H29V13A3 3 0 0 0 29 19V24H3V19A3 3 0 0 0 3 13Z",
        "M19 8L17 12L20 15L16 18L18 21L16 24M8 13H13M8 18H11M23 12V20"
      ],
      "ink": "rgb(122, 249, 237)",
      "stamp": "Last tram",
      "png": "switchyard.png",
      "file": "pin/switchyard.jpg",
      "size": [
        115,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Parallax",
      "motif": "Radio dial",
      "note": "Բլրի անձնակազմը ռադիոհաղորդում ուղարկելու մի պահ ունի։ Գտիր սանդղակի բաց տեղը։",
      "paths": [
        "M3 22A13 13 0 0 1 29 22ZM7 18L9 19M10 13L12 15M16 11V14M25 18L23 19",
        "M14 21A2 2 0 1 1 18 21M17 19L23 10M8 26H24"
      ],
      "ink": "rgb(107, 241, 255)",
      "stamp": "Listening dish",
      "png": "parallax.png",
      "file": "pin/parallax.jpg",
      "size": [
        127,
        0
      ],
      "zoom": 1
    },
    {
      "title": "Breakwater",
      "motif": "Sand timer",
      "note": "Պարեկի հերթափոխին անձնակազմը շրջում է ավազե ժամացույցը։ Մինչ ավազը կթափվի, պիտի հասցնեն ջուրը մղել։",
      "paths": [
        "M7 4H25M7 28H25M9 4Q9 12 15 15V17Q9 20 9 28M23 4Q23 12 17 15V17Q23 20 23 28",
        "M13 9H19L16 12ZM12 25L16 22L20 25ZM16 18V19"
      ],
      "ink": "rgb(92, 253, 201)",
      "stamp": "Water tug",
      "png": "breakwater.png",
      "file": "pin/breakwater.jpg",
      "size": [
        130,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Kiln Arcade",
      "motif": "Potter’s tiles",
      "note": "ԱԲ-ն պահել է բուժկետի համար նախատեսված բեկակալը։ Երեք կարմիր ընթերցիչների մոտ օգտվիր բրուտների կապույտ սալիկներից։",
      "paths": [
        "M4 4H15V15H4ZM17 4H28V15H17ZM4 17H15V28H4Z",
        "M23 17L29 23L23 29L17 23ZM7 12L12 7M20 7L25 12M7 20L12 25"
      ],
      "ink": "rgb(96, 251, 255)",
      "stamp": "Night furnaces",
      "png": "kiln-arcade.png",
      "file": "pin/kiln-arcade.jpg",
      "size": [
        130,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Rain Gardens",
      "motif": "Irrigation leaf",
      "note": "Մինչ ԱԲ-ն կանջատեր պոմպերը, այգեգործները փրկեցին ինը սկուտեղ։ Հիշիր կապույտ կաթիլը։",
      "paths": [
        "M4 23C1 10 13 5 26 4Q25 12 21 16M4 23Q9 26 15 24M3 28L18 11M10 20L10 14",
        "M23 16Q14 27 23 29Q32 27 23 16ZM7 23L14 22"
      ],
      "ink": "rgb(172, 251, 119)",
      "stamp": "Rain leaf",
      "png": "rain-gardens.png",
      "file": "pin/rain-gardens.jpg",
      "size": [
        121,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Salt Archive",
      "motif": "Missing page",
      "note": "Քարտեզից մի ջրհոր է անհետացել։ Բաց թողնված ազդանշանը ցույց է տալիս պատռված էջի տեղը։",
      "paths": [
        "M6 3H20L26 9V29H6ZM20 3V9H26M10 10H15M10 14H21",
        "M10 22H12M21 22H23M20 22A3.5 3.5 0 1 1 13 22A3.5 3.5 0 1 1 20 22"
      ],
      "ink": "rgb(157, 248, 255)",
      "stamp": "Dish reader",
      "png": "salt-archive.png",
      "file": "pin/salt-archive.jpg",
      "size": [
        120,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Tideglass Works",
      "motif": "Water flask",
      "note": "Մյուս ափի համար երեք տափաշիշ կա։ Գտիր խմելու ջրի տափաշշի օղակը։",
      "paths": [
        "M12 8V4H20V8L24 12V26Q24 28 22 28H10Q8 28 8 26V12ZM12 8H20M10 3H22",
        "M11 17Q14 14 17 17T24 17M24 13Q31 15 26 20M12 21H20M12 24H17"
      ],
      "ink": "rgb(255, 194, 106)",
      "stamp": "Half gate",
      "png": "tideglass-works.png",
      "file": "pin/tideglass-works.jpg",
      "size": [
        118,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Reedline Conservatory",
      "motif": "Night pollinator",
      "note": "ԱԲ-ն արգելել է գիշերաթիթեռին։ Մինչ տնկարանը կփակվի, գտիր այն ծաղիկը, որին թիթեռ է հարկավոր։",
      "paths": [
        "M15 14Q9 5 3 7Q3 16 11 17Q4 24 10 26L16 20L22 26Q28 24 21 17Q29 16 29 7Q23 5 17 14",
        "M16 12V22M16 12L13 5M16 12L19 5M7 11L10 13M25 11L22 13"
      ],
      "ink": "rgb(99, 246, 218)",
      "stamp": "Nursery feed",
      "png": "reedline-conservatory.png",
      "file": "pin/reedline-conservatory.jpg",
      "size": [
        121,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Opal Viaduct",
      "motif": "Rail detour",
      "note": "ԱԲ-ն վնասված ռելսը պիտանի է համարել։ Աշխատողները ուղևորների համար ուրիշ ճանապարհ են նշագրել։",
      "paths": [
        "M3 11H11L14 14M18 14L21 11H29M3 17H11L13 12M19 12L21 17H29M6 11V27M26 11V27",
        "M3 7H11Q14 7 16 4Q18 7 21 7H29M9 22H21L18 19M21 22L18 25"
      ],
      "ink": "rgb(126, 219, 255)",
      "stamp": "Broken span",
      "png": "opal-viaduct.png",
      "file": "pin/opal-viaduct.jpg",
      "size": [
        121,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Cinder Library",
      "motif": "Binders’ shelf",
      "note": "ԱԲ-ն փնտրում է կազմարարների ռադիոկապի ժամանակացույցը։ Մինչ հաջորդ ստուգումը նայիր դարակին։",
      "paths": [
        "M3 26H29M5 7H11V24H5ZM11 4H17V24H11ZM19 9L24 7L29 22L24 24Z",
        "M7 12H9M13 8H15M13 20H15M21 13L25 12M5 20H11"
      ],
      "ink": "rgb(186, 247, 247)",
      "stamp": "Index fault",
      "png": "cinder-library.png",
      "file": "pin/cinder-library.jpg",
      "size": [
        121,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Saffron Tideworks",
      "motif": "Clinic locker",
      "note": "ԱԲ-ն կանգնեցրել է բուժկետի բեռը։ Հետևիր բուժաշխատողների թողած սպիտակ գծերին։",
      "paths": [
        "M5 8H27V28H5ZM11 8V4H21V8M5 15H11M21 15H27M8 11V13M24 11V13",
        "M14 13H18V17H22V21H18V25H14V21H10V17H14Z"
      ],
      "ink": "rgb(68, 251, 218)",
      "stamp": "Clinic case",
      "png": "saffron-tideworks.png",
      "file": "pin/saffron-tideworks.jpg",
      "size": [
        121,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Cloudbell Conservatory",
      "motif": "Pressure chart",
      "note": "ԱԲ-ն փակել է տանիքը։ Ճնշումն աճում է։ Գտիր հյուսիսային պատի գրառումը։",
      "paths": [
        "M4 5H28V26H4ZM4 11H28M10 3V7M22 3V7",
        "M7 21H12L15 14L19 23L22 17H25"
      ],
      "ink": "rgb(255, 198, 146)",
      "stamp": "Pressure spike",
      "png": "cloudbell-conservatory.png",
      "file": "pin/cloudbell-conservatory.jpg",
      "size": [
        121,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Kestrel Cableway",
      "motif": "Rescue lamp",
      "note": "Ճոպանուղու խցիկը կանգնել է փրկարարների բակի վերևում։ Գտիր արույրե լապտերով ուղևորին։",
      "paths": [
        "M7 27H25L22 12H10ZM6 29H26M8 12L12 8H20L24 12M12 8C12 1 20 1 20 8",
        "M16 15Q11 24 16 24T16 15ZM3 13L5 14M29 13L27 14M2 20H5M27 20H30"
      ],
      "ink": "rgb(119, 241, 255)",
      "stamp": "Rescue gondola",
      "png": "kestrel-cableway.png",
      "file": "pin/kestrel-cableway.jpg",
      "size": [
        127,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Spindle Quay",
      "motif": "Water sack",
      "note": "ԱԲ-ն հաշվում է յուրաքանչյուր կաթիլը։ Ի՞նչ են կարել նավաստիները ջրի տիկերին։",
      "paths": [
        "M10 4H22L19 9Q27 16 26 24Q26 28 16 28T6 24Q5 16 13 9ZM11 9H21",
        "M16 12V22H10ZM19 14L23 22H19ZM11 25H22"
      ],
      "ink": "rgb(167, 255, 207)",
      "stamp": "Twin sails",
      "png": "spindle-quay.png",
      "file": "pin/spindle-quay.jpg",
      "size": [
        121,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Coalclay",
      "motif": "Copper stitches",
      "note": "Հոպոպի պոչը պահում են պղնձե երեք կարեր։ Փնտրիր այդ նշանը չորացման դարակին։",
      "paths": [
        "M10 4H22L20 8Q30 17 21 27H11Q2 17 12 8ZM12 8H20M10 28H22",
        "M10 15L16 13L22 17L15 17L19 23M11 18L10 21M14 19L13 22M17 20L16 23"
      ],
      "ink": "rgb(126, 242, 255)",
      "stamp": "Mended jar",
      "png": "coalclay.png",
      "file": "pin/coalclay.jpg",
      "size": [
        127,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Cerulean Lift",
      "motif": "Dressing roll",
      "note": "Կապտականաչ կապոցի մեջ գտիր վիրակապերը։ Ո՞ր ճանապարհով կհասնես բուժկետ։",
      "paths": [
        "M5 17L17 6Q25 1 28 12L24 22L16 27H11M19 21A8 8 0 1 1 3 21A8 8 0 1 1 19 21",
        "M14 21A3 3 0 1 1 8 21A3 3 0 1 1 14 21M21 9L26 14M19 12L24 17"
      ],
      "ink": "rgb(135, 249, 240)",
      "stamp": "Aid chest",
      "png": "cerulean-lift.png",
      "file": "pin/cerulean-lift.jpg",
      "size": [
        118,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Dyer’s Cut",
      "motif": "Notched feather",
      "note": "Ներկարարները ջրի սայլի համար փետուր են փորագրել։ Նայիր եզրի կտրվածքին։",
      "paths": [
        "M6 25C4 11 16 5 28 4L25 13L20 14L22 17L17 20L15 24Z",
        "M3 29L22 10M9 22L10 14M14 17L18 17"
      ],
      "ink": "rgb(107, 249, 225)",
      "stamp": "Heron seal",
      "png": "dyers-cut.png",
      "file": "pin/dyers-cut.jpg",
      "size": [
        120,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Ink Junction",
      "motif": "Printer’s bird",
      "note": "ԱԲ-ն լռեցրել է տպարանը։ Թռչնի տպանկարում թաքնված է նախազգուշացումը։",
      "paths": [
        "M3 7L14 14Q21 5 25 12L29 13L24 15Q22 21 15 21L6 27L9 19L4 17L9 16Z",
        "M21 12H21.5M11 14L16 17M16 21L15 25M12 25H26"
      ],
      "ink": "rgb(255, 205, 105)",
      "stamp": "Last edition",
      "png": "ink-junction.png",
      "file": "pin/ink-junction.jpg",
      "size": [
        121,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Frostwheel",
      "motif": "Jammed die",
      "note": "Ընկերոջն ազատելու համար բանվորները կանգնեցրել են ԱԲ-ի մամլիչը։ Զննիր կաղապարը կամ գտիր բանվորներին։",
      "paths": [
        "M4 4H28V10H4ZM9 10V14H23V10M5 23H27V28H5ZM12 23V20H20V23",
        "M3 21L28 14M16 5V8M7 15L4 13M24 19L28 21"
      ],
      "ink": "rgb(99, 248, 255)",
      "stamp": "Press cycle",
      "png": "frostwheel.png",
      "file": "pin/frostwheel.jpg",
      "size": [
        120,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Resonance",
      "motif": "Five beats",
      "note": "Հինգ բաց գույնի ցցիկները կարդա ձախից աջ։ Կարմիր բռնակը շարքի վերջն է։",
      "paths": [
        "M3 24H29M4 18V22M10 12V22M16 7V22M22 12V22M28 18V22",
        "M3 15H5M9 9H11M15 4H17M21 9H23M27 15H29M8 28H24"
      ],
      "ink": "rgb(88, 255, 216)",
      "stamp": "Five beats",
      "png": "resonance.png",
      "file": "pin/resonance.jpg",
      "size": [
        120,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Glaze Circuit",
      "motif": "Gold seam",
      "note": "Տեսակավորող սարքը դեն է նետում ճաքած թասերը։ Գտիր կանաչ բեկորն ու ոսկեգույն լաքը։",
      "paths": [
        "M3 11H29Q27 23 19 24H13Q5 23 3 11ZM10 27H22M6 15H11M22 15H26",
        "M15 11L12 15L18 19L16 24M17 18L22 16M12 3L17 7L9 8Z"
      ],
      "ink": "rgb(251, 217, 130)",
      "stamp": "Reject lane",
      "png": "glaze-circuit.png",
      "file": "pin/glaze-circuit.jpg",
      "size": [
        118,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Rime Ferry",
      "motif": "Winter crossing",
      "note": "ԱԲ-ն փակել է ջրանցքը։ Տնկարանի վերջին արևածաղիկներն ու եղևնիները հասցրու լաստանավին։",
      "paths": [
        "M3 19H29L24 25H8ZM3 29Q6 26 10 29L16 27L22 29L29 27",
        "M11 4L6 11H9L4 16H18L13 11H16ZM11 16V19M23 6V19M20 10L23 7L26 10M19 15L23 12L27 15"
      ],
      "ink": "rgb(255, 204, 122)",
      "stamp": "Winter ferry",
      "png": "rime-ferry.png",
      "file": "pin/rime-ferry.jpg",
      "size": [
        127,
        0
      ],
      "zoom": 2
    },
    {
      "title": "Coil Market",
      "motif": "Courier seal",
      "note": "ԱԲ-ն բացում է շուկայի նամակները։ Նայիր առաքիչի մեքենայի վերևում գրված դարպասի համարին։",
      "paths": [
        "M3 7H29V25H3ZM3 7L12 15M29 7L20 15M4 24L10 18M28 24L22 18",
        "M20 16A4 4 0 1 1 12 16A4 4 0 1 1 20 16M16 14V18M14 16H18"
      ],
      "ink": "rgb(138, 250, 255)",
      "stamp": "Courier van",
      "png": "coil-market.png",
      "file": "pin/coil-market.jpg",
      "size": [
        120,
        0
      ],
      "zoom": 1
    },
    {
      "title": "Rosevault",
      "motif": "Platform clock",
      "note": "ԱԲ-ն ցուցատախտակից ջնջել է վերջին գնացքը։ Ո՞ր ժամն են բեռնակիրները թողել կայարանի ժամացույցին։",
      "paths": [
        "M3 5H29M16 5V9M26 19A10 10 0 1 1 6 19A10 10 0 1 1 26 19M6 5L11 10M26 5L21 10",
        "M16 12V19L21 21M9 19H10M22 19H23M16 25V26"
      ],
      "ink": "rgb(110, 250, 250)",
      "stamp": "Station clock",
      "png": "rosevault.png",
      "file": "pin/rosevault.jpg",
      "size": [
        120,
        0
      ],
      "zoom": 2
    }
  ],
  [
    {
      "title": "Շրջված էկրան",
      "note": "Առաջին բացիկը մնում է մատյանում հեռախոսը շրջելիս։",
      "wide": true,
      "file": "pin/trip/landscape.jpg"
    },
    {
      "title": "Երկրորդ բացիկը",
      "note": "Նոր լուսանկարը պահելիս մատյանը վերադառնում է վերև։ Ընտրիր ավազե ժամացույցը՝ բացիկը ամրացնելու համար։",
      "wide": false,
      "file": "pin/trip/new-upload.jpg"
    },
    {
      "title": "Հաջորդ կանգառը",
      "note": "Տրամվայի տոմսի նշանը ցույց է տալիս, որ նոր լուսանկարն արդեն Switchyard-ից է։",
      "wide": false,
      "file": "pin/trip/replacement.jpg"
    },
    {
      "title": "Երեք բացիկ",
      "note": "Համեմատիր նույն վայրում երկու խոշորացմամբ պահված բացիկները նոր վայրում արվածի հետ։",
      "wide": false,
      "file": "pin/trip/list.jpg"
    },
    {
      "title": "Մեծացված տեսք",
      "note": "Մատյանում ընտրիր լուսանկարը։ Բնօրինակը ներբեռնելիս նշանը մնում է մատյանում։",
      "wide": false,
      "file": "pin/trip/preview.jpg"
    }
  ],
  [
    {
      "title": "WebGL · A1 · Սկիզբ",
      "file": "departure/webgl-a1-early.webp",
      "wide": true,
      "size": [
        4.76,
        33.11
      ]
    },
    {
      "title": "Canvas · A1 · Սկիզբ",
      "file": "departure/canvas-a1-early.webp",
      "wide": true,
      "size": [
        4.76,
        33.11
      ]
    },
    {
      "title": "WebGL · A1 · Շրջադարձ",
      "file": "departure/webgl-a1-late.webp",
      "wide": true,
      "size": [
        -55.21,
        -6.89
      ]
    },
    {
      "title": "Canvas · A1 · Շրջադարձ",
      "file": "departure/canvas-a1-late.webp",
      "wide": true,
      "size": [
        -55.21,
        -6.89
      ]
    },
    {
      "title": "WebGL · C2 · Սկիզբ",
      "file": "departure/webgl-c2-early.webp",
      "wide": true,
      "size": [
        165.67,
        142.04
      ]
    },
    {
      "title": "Canvas · C2 · Սկիզբ",
      "file": "departure/canvas-c2-early.webp",
      "wide": true,
      "size": [
        165.67,
        142.04
      ]
    },
    {
      "title": "WebGL · C2 · Շրջադարձ",
      "file": "departure/webgl-c2-late.webp",
      "wide": true,
      "size": [
        -135.28,
        -177.96
      ]
    },
    {
      "title": "Canvas · C2 · Շրջադարձ",
      "file": "departure/canvas-c2-late.webp",
      "wide": true,
      "size": [
        -135.28,
        -177.96
      ]
    }
  ]
];
