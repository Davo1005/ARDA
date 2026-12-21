const scenes = [
  [
    {
      "slug": "switchyard",
      "title": "Switchyard",
      "color": "rgb(122, 249, 237)",
      "paths": [
        "M11 26V12Q11 8 15 8H29Q33 8 33 12V26L30 31H14ZM11 21H33M16 31L12 36M28 31L32 36M22 8V4",
        "M16 13H28V18H16ZM16 26H18M26 26H28"
      ],
      "note": "Վարորդները մի տրամվայ են թաքցրել ԱԲ-ի պարեկից։ Գտիր տոմսի պոկված կեսը։",
      "file": "touch/switchyard.jpg",
      "size": [
        141,
        237
      ],
      "zoom": 2
    },
    {
      "slug": "parallax",
      "title": "Parallax",
      "color": "rgb(107, 241, 255)",
      "paths": [
        "M9 16L28 35Q9 36 9 16ZM19 26L29 16M27 14L31 18M16 32L12 37M9 37H24",
        "M23 11Q32 10 34 21M23 5Q38 5 40 21"
      ],
      "note": "Բլրի անձնակազմը ռադիոհաղորդում ուղարկելու մի պահ ունի։ Գտիր սանդղակի բաց տեղը։",
      "file": "touch/parallax.jpg",
      "size": [
        123,
        178
      ],
      "zoom": 1
    },
    {
      "slug": "breakwater",
      "title": "Breakwater",
      "color": "rgb(92, 253, 201)",
      "paths": [
        "M5 24H39L33 32H12ZM11 24V16H28L33 24M16 16V10H22V16M9 37Q14 34 20 37T34 37",
        "M16 20H19M23 20H26M32 6Q26 14 32 14Q38 14 32 6Z"
      ],
      "note": "Պարեկի հերթափոխին անձնակազմը շրջում է ավազե ժամացույցը։ Մինչ ավազը կթափվի, պիտի հասցնեն ջուրը մղել։",
      "file": "touch/breakwater.jpg",
      "size": [
        69,
        173
      ],
      "zoom": 2
    },
    {
      "slug": "kiln-arcade",
      "title": "Kiln Arcade",
      "color": "rgb(96, 251, 255)",
      "paths": [
        "M8 14H36V34H8ZM17 14V9H27V14M8 18H36",
        "M19 21H25V24H29V29H25V32H19V29H15V24H19Z"
      ],
      "note": "ԱԲ-ն պահել է բուժկետի համար նախատեսված բեկակալը։ Երեք կարմիր ընթերցիչների մոտ օգտվիր բրուտների կապույտ սալիկներից։",
      "file": "touch/kiln-arcade.jpg",
      "size": [
        117,
        173
      ],
      "zoom": 2
    },
    {
      "slug": "rain-gardens",
      "title": "Rain Gardens",
      "color": "rgb(172, 251, 119)",
      "paths": [
        "M7 29L19 13H25L37 29M10 33H34M22 14V6M16 6H28",
        "M22 34V28Q10 27 14 21Q21 21 22 28Q25 20 31 22Q30 28 22 28"
      ],
      "note": "Մինչ ԱԲ-ն կանջատեր պոմպերը, այգեգործները փրկեցին ինը սկուտեղ։ Հիշիր կապույտ կաթիլը։",
      "file": "touch/rain-gardens.jpg",
      "size": [
        136,
        191
      ],
      "zoom": 2
    },
    {
      "slug": "salt-archive",
      "title": "Salt Archive",
      "color": "rgb(157, 248, 255)",
      "paths": [
        "M7 15H37V34H7ZM12 15L27 5M12 21H22M12 25H22M12 29H22",
        "M27 25A3 3 0 1 0 33 25A3 3 0 1 0 27 25M30 25L34 21"
      ],
      "note": "Քարտեզից մի ջրհոր է անհետացել։ Բաց թողնված ազդանշանը ցույց է տալիս պատռված էջի տեղը։",
      "file": "touch/salt-archive.jpg",
      "size": [
        136,
        192
      ],
      "zoom": 2
    },
    {
      "slug": "tideglass-works",
      "title": "Tideglass Works",
      "color": "rgb(255, 194, 106)",
      "paths": [
        "M13 35H30M17 35V13H26V35M10 9H26L34 14M17 19H8V23",
        "M8 26Q2 34 8 34Q14 34 8 26ZM21 17H22M21 22H22"
      ],
      "note": "Մյուս ափի համար երեք տափաշիշ կա։ Գտիր խմելու ջրի տափաշշի օղակը։",
      "file": "touch/tideglass-works.jpg",
      "size": [
        141,
        196
      ],
      "zoom": 2
    },
    {
      "slug": "reedline-conservatory",
      "title": "Reedline Conservatory",
      "color": "rgb(99, 246, 218)",
      "paths": [
        "M9 34V19Q9 8 22 7Q35 8 35 19V34M6 35H38M19 7V4H25V7",
        "M22 33V18M22 23Q22 13 30 14Q30 23 22 23M22 28Q13 28 14 20Q22 20 22 28"
      ],
      "note": "ԱԲ-ն արգելել է գիշերաթիթեռին։ Մինչ տնկարանը կփակվի, գտիր այն ծաղիկը, որին թիթեռ է հարկավոր։",
      "file": "touch/reedline-conservatory.jpg",
      "size": [
        184,
        191
      ],
      "zoom": 2
    },
    {
      "slug": "opal-viaduct",
      "title": "Opal Viaduct",
      "color": "rgb(126, 219, 255)",
      "paths": [
        "M5 14H39M5 18H39M9 18V35M35 18V35M12 27Q22 12 32 27",
        "M16 35V29H24L28 32V35ZM18 37H19M25 37H26"
      ],
      "note": "ԱԲ-ն վնասված ռելսը պիտանի է համարել։ Աշխատողները ուղևորների համար ուրիշ ճանապարհ են նշագրել։",
      "file": "touch/opal-viaduct.jpg",
      "size": [
        136,
        191
      ],
      "zoom": 2
    },
    {
      "slug": "cinder-library",
      "title": "Cinder Library",
      "color": "rgb(186, 247, 247)",
      "paths": [
        "M22 34Q15 29 7 31V13Q16 11 22 16Q28 11 37 13V31Q29 29 22 34ZM22 16V34",
        "M12 19L19 21M12 24L19 26M26 21L32 19M26 26L32 24M22 10V5"
      ],
      "note": "ԱԲ-ն փնտրում է կազմարարների ռադիոկապի ժամանակացույցը։ Մինչ հաջորդ ստուգումը նայիր դարակին։",
      "file": "touch/cinder-library.jpg",
      "size": [
        184,
        191
      ],
      "zoom": 2
    },
    {
      "slug": "saffron-tideworks",
      "title": "Saffron Tideworks",
      "color": "rgb(68, 251, 218)",
      "paths": [
        "M6 8H36L29 15H6M10 15V36M16 15V36M6 36H20M30 15V20M24 21H36V34H24Z",
        "M27 27H33M30 24V30M13 11H17M22 11H26"
      ],
      "note": "ԱԲ-ն կանգնեցրել է բուժկետի բեռը։ Հետևիր բուժաշխատողների թողած սպիտակ գծերին։",
      "file": "touch/saffron-tideworks.jpg",
      "size": [
        136,
        191
      ],
      "zoom": 2
    },
    {
      "slug": "cloudbell-conservatory",
      "title": "Cloudbell Conservatory",
      "color": "rgb(255, 198, 146)",
      "paths": [
        "M7 22Q3 13 13 13Q19 2 28 12Q39 11 37 22ZM13 27V30M31 27V30",
        "M22 25Q12 37 22 38Q32 37 22 25Z"
      ],
      "note": "ԱԲ-ն փակել է տանիքը։ Ճնշումն աճում է։ Գտիր հյուսիսային պատի գրառումը։",
      "file": "touch/cloudbell-conservatory.jpg",
      "size": [
        184,
        191
      ],
      "zoom": 2
    },
    {
      "slug": "kestrel-cableway",
      "title": "Kestrel Cableway",
      "color": "rgb(119, 241, 255)",
      "paths": [
        "M4 16L40 6M22 11V18M12 18H32L35 31L31 35H13L9 31ZM11 28H33M22 19V28",
        "M15 23H18M26 23H29M19 31H25"
      ],
      "note": "Ճոպանուղու խցիկը կանգնել է փրկարարների բակի վերևում։ Գտիր արույրե լապտերով ուղևորին։",
      "file": "touch/kestrel-cableway.jpg",
      "size": [
        123,
        178
      ],
      "zoom": 2
    },
    {
      "slug": "spindle-quay",
      "title": "Spindle Quay",
      "color": "rgb(167, 255, 207)",
      "paths": [
        "M6 29H38L31 35H13ZM21 28V6L10 24H21M25 13L34 24H25Z",
        "M29 6Q36 6 37 13M29 10Q33 10 33 13M18 32H26"
      ],
      "note": "ԱԲ-ն հաշվում է յուրաքանչյուր կաթիլը։ Ի՞նչ են կարել նավաստիները ջրի տիկերին։",
      "file": "touch/spindle-quay.jpg",
      "size": [
        136,
        191
      ],
      "zoom": 2
    },
    {
      "slug": "coalclay",
      "title": "Coalclay",
      "color": "rgb(126, 242, 255)",
      "paths": [
        "M6 29V17H25V29M25 21H32L38 27V31H35M18 31H27M10 32A3 3 0 1 0 16 32A3 3 0 1 0 10 32M28 32A3 3 0 1 0 34 32A3 3 0 1 0 28 32",
        "M11 8H22L20 11Q25 15 18 17H14Q8 15 13 11Z"
      ],
      "note": "Հոպոպի պոչը պահում են պղնձե երեք կարեր։ Փնտրիր այդ նշանը չորացման դարակին։",
      "file": "touch/coalclay.jpg",
      "size": [
        123,
        178
      ],
      "zoom": 2
    },
    {
      "slug": "cerulean-lift",
      "title": "Cerulean Lift",
      "color": "rgb(135, 249, 240)",
      "paths": [
        "M9 10H35V35H9ZM22 10V35M14 6H30",
        "M12 23L16 19L19 23M25 21L28 25L32 21"
      ],
      "note": "Կապտականաչ կապոցի մեջ գտիր վիրակապերը։ Ո՞ր ճանապարհով կհասնես բուժկետ։",
      "file": "touch/cerulean-lift.jpg",
      "size": [
        141,
        196
      ],
      "zoom": 2
    },
    {
      "slug": "dyers-cut",
      "title": "Dyer’s Cut",
      "color": "rgb(107, 249, 225)",
      "paths": [
        "M5 11Q22 16 39 11M11 13V28L18 30V14M25 14V26H34V12",
        "M22 25Q13 37 22 37Q31 37 22 25ZM14 8V13M30 8V13"
      ],
      "note": "Ներկարարները ջրի սայլի համար փետուր են փորագրել։ Նայիր եզրի կտրվածքին։",
      "file": "touch/dyers-cut.jpg",
      "size": [
        137,
        192
      ],
      "zoom": 2
    },
    {
      "slug": "ink-junction",
      "title": "Ink Junction",
      "color": "rgb(255, 205, 105)",
      "paths": [
        "M8 9H36V26H31M13 26H8M12 16H32M13 23H31V36H13Z",
        "M17 27H27M17 31H24M18 12H26"
      ],
      "note": "ԱԲ-ն լռեցրել է տպարանը։ Թռչնի տպանկարում թաքնված է նախազգուշացումը։",
      "file": "touch/ink-junction.jpg",
      "size": [
        136,
        191
      ],
      "zoom": 2
    },
    {
      "slug": "frostwheel",
      "title": "Frostwheel",
      "color": "rgb(99, 248, 255)",
      "paths": [
        "M8 22A14 14 0 1 0 36 22A14 14 0 1 0 8 22M22 8V14M22 30V36M8 22H14M30 22H36",
        "M22 17V27M17 22H27"
      ],
      "note": "Ընկերոջն ազատելու համար բանվորները կանգնեցրել են ԱԲ-ի մամլիչը։ Զննիր կաղապարը կամ գտիր բանվորներին։",
      "file": "touch/frostwheel.jpg",
      "size": [
        136,
        192
      ],
      "zoom": 2
    },
    {
      "slug": "resonance",
      "title": "Resonance",
      "color": "rgb(88, 255, 216)",
      "paths": [
        "M12 30V14L29 9V27M12 18L29 13M12 30Q11 36 6 34Q2 29 12 30M29 27Q27 34 22 30Q20 26 29 27",
        "M34 13Q39 17 34 22M37 9Q45 17 37 26"
      ],
      "note": "Հինգ բաց գույնի ցցիկները կարդա ձախից աջ։ Կարմիր բռնակը շարքի վերջն է։",
      "file": "touch/resonance.jpg",
      "size": [
        136,
        192
      ],
      "zoom": 2
    },
    {
      "slug": "glaze-circuit",
      "title": "Glaze Circuit",
      "color": "rgb(251, 217, 130)",
      "paths": [
        "M6 21H38Q36 33 27 33H17Q8 33 6 21ZM16 36H28",
        "M22 21L19 25L24 29L22 33M22 21V16Q12 16 12 8Q20 8 22 16Q23 7 33 6Q32 15 22 16"
      ],
      "note": "Տեսակավորող սարքը դեն է նետում ճաքած թասերը։ Գտիր կանաչ բեկորն ու ոսկեգույն լաքը։",
      "file": "touch/glaze-circuit.jpg",
      "size": [
        141,
        196
      ],
      "zoom": 2
    },
    {
      "slug": "rime-ferry",
      "title": "Rime Ferry",
      "color": "rgb(255, 204, 122)",
      "paths": [
        "M6 25H38L31 33H13ZM11 25V15H33V25M7 37H37",
        "M22 24V16Q14 16 14 9Q20 9 22 16Q24 8 31 8Q30 15 22 16"
      ],
      "note": "ԱԲ-ն փակել է ջրանցքը։ Տնկարանի վերջին արևածաղիկներն ու եղևնիները հասցրու լաստանավին։",
      "file": "touch/rime-ferry.jpg",
      "size": [
        123,
        178
      ],
      "zoom": 2
    },
    {
      "slug": "coil-market",
      "title": "Coil Market",
      "color": "rgb(138, 250, 255)",
      "paths": [
        "M8 16L22 9L36 16V31L22 37L8 31ZM8 16L22 23L36 16M22 23V37",
        "M15 13L29 20V26M12 26L17 28"
      ],
      "note": "ԱԲ-ն բացում է շուկայի նամակները։ Նայիր առաքիչի մեքենայի վերևում գրված դարպասի համարին։",
      "file": "touch/coil-market.jpg",
      "size": [
        136,
        192
      ],
      "zoom": 1
    },
    {
      "slug": "rosevault",
      "title": "Rosevault",
      "color": "rgb(110, 250, 250)",
      "paths": [
        "M9 23A13 13 0 1 0 35 23A13 13 0 1 0 9 23M19 6H25M22 6V10",
        "M22 15V23L29 26M7 10L12 6M32 6L37 10"
      ],
      "note": "ԱԲ-ն ցուցատախտակից ջնջել է վերջին գնացքը։ Ո՞ր ժամն են բեռնակիրները թողել կայարանի ժամացույցին։",
      "file": "touch/rosevault.jpg",
      "size": [
        137,
        192
      ],
      "zoom": 2
    }
  ],
  [
    {
      "title": "Երկու ժամացույց · 2×",
      "file": "touch/tug/webgl-320-landscape-2.jpg",
      "screen": "568 × 320",
      "wide": true,
      "size": [
        62,
        229
      ]
    },
    {
      "title": "Պոմպի ցուցիչ · 1×",
      "file": "touch/tug/webgl-320-landscape-1.jpg",
      "screen": "568 × 320",
      "wide": true,
      "size": [
        62,
        229
      ]
    },
    {
      "title": "Քայլարշավներ",
      "file": "touch/tug/webgl-320-rotated-walks-2.jpg",
      "screen": "568 × 320",
      "wide": true,
      "size": [
        62,
        137
      ]
    },
    {
      "title": "Լայն տեսարան · 2×",
      "file": "touch/tug/webgl-360-landscape-2.jpg",
      "screen": "640 × 360",
      "wide": true,
      "size": [
        62,
        250
      ]
    },
    {
      "title": "Ափի գիծ · 2×",
      "file": "touch/tug/webgl-390-landscape-2.jpg",
      "screen": "844 × 390",
      "wide": true,
      "size": [
        122,
        280
      ]
    },
    {
      "title": "Ցուցիչն ու ջրակաթիլը · 1×",
      "file": "touch/tug/webgl-320-portrait-1.jpg",
      "screen": "320 × 568",
      "wide": false,
      "size": [
        69,
        173
      ]
    },
    {
      "title": "Canvas · 2×",
      "file": "touch/tug/canvas-320-portrait-2.jpg",
      "screen": "320 × 568",
      "wide": false,
      "size": [
        69,
        173
      ]
    },
    {
      "title": "Ջրի հոսքը",
      "file": "touch/tug/webgl-320-water-6.jpg",
      "screen": "320 × 568",
      "wide": false,
      "size": null
    }
  ],
  [
    {
      "title": "WebGL · 23",
      "file": "burst/webgl-23.webp",
      "wide": true,
      "size": [
        143.22,
        147.52
      ]
    },
    {
      "title": "Canvas · 23",
      "file": "burst/canvas-23.webp",
      "wide": true,
      "size": [
        143.22,
        147.52
      ]
    },
    {
      "title": "WebGL · 24",
      "file": "burst/webgl-24.webp",
      "wide": true,
      "size": [
        122.0,
        129.52
      ]
    },
    {
      "title": "Canvas · 24",
      "file": "burst/canvas-24.webp",
      "wide": true,
      "size": [
        122.0,
        129.52
      ]
    },
    {
      "title": "WebGL · 167",
      "file": "burst/webgl-167.webp",
      "wide": true,
      "size": [
        118.67,
        118.97
      ]
    },
    {
      "title": "Canvas · 167",
      "file": "burst/canvas-167.webp",
      "wide": true,
      "size": [
        118.67,
        118.97
      ]
    },
    {
      "title": "WebGL · 168",
      "file": "burst/webgl-168.webp",
      "wide": true,
      "size": [
        100.44,
        100.97
      ]
    },
    {
      "title": "Canvas · 168",
      "file": "burst/canvas-168.webp",
      "wide": true,
      "size": [
        100.44,
        100.97
      ]
    }
  ]
];
