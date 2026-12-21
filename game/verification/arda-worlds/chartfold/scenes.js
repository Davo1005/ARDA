const scenes=[
  [
    {
      "title": "Switchyard",
      "paths": [
        "M3 8H29V13A3 3 0 0 0 29 19V24H3V19A3 3 0 0 0 3 13Z",
        "M19 8L17 12L20 15L16 18L18 21L16 24M8 13H13M8 18H11M23 12V20"
      ],
      "color": "rgb(122, 249, 237)",
      "note": "Վարորդները մի տրամվայ են թաքցրել ԱԲ-ի պարեկից։ Գտիր տոմսի պոկված կեսը։",
      "label": "Last tram",
      "file": "clue/switchyard.jpg"
    },
    {
      "title": "Parallax",
      "paths": [
        "M3 22A13 13 0 0 1 29 22ZM7 18L9 19M10 13L12 15M16 11V14M25 18L23 19",
        "M14 21A2 2 0 1 1 18 21M17 19L23 10M8 26H24"
      ],
      "color": "rgb(107, 241, 255)",
      "note": "Բլրի անձնակազմը ռադիոհաղորդում ուղարկելու մի պահ ունի։ Գտիր սանդղակի բաց տեղը։",
      "label": "Listening dish",
      "file": "clue/parallax.jpg"
    },
    {
      "title": "Breakwater",
      "paths": [
        "M7 4H25M7 28H25M9 4Q9 12 15 15V17Q9 20 9 28M23 4Q23 12 17 15V17Q23 20 23 28",
        "M13 9H19L16 12ZM12 25L16 22L20 25ZM16 18V19"
      ],
      "color": "rgb(92, 253, 201)",
      "note": "Պարեկի հերթափոխին անձնակազմը շրջում է ավազե ժամացույցը։ Մինչ ավազը կթափվի, պիտի հասցնեն ջուրը մղել։",
      "label": "Water tug",
      "file": "clue/breakwater.jpg"
    },
    {
      "title": "Kiln Arcade",
      "paths": [
        "M4 4H15V15H4ZM17 4H28V15H17ZM4 17H15V28H4Z",
        "M23 17L29 23L23 29L17 23ZM7 12L12 7M20 7L25 12M7 20L12 25"
      ],
      "color": "rgb(96, 251, 255)",
      "note": "ԱԲ-ն պահել է բուժկետի համար նախատեսված բեկակալը։ Երեք կարմիր ընթերցիչների մոտ օգտվիր բրուտների կապույտ սալիկներից։",
      "label": "Night furnaces",
      "file": "clue/kiln-arcade.jpg"
    },
    {
      "title": "Rain Gardens",
      "paths": [
        "M4 23C1 10 13 5 26 4Q25 12 21 16M4 23Q9 26 15 24M3 28L18 11M10 20L10 14",
        "M23 16Q14 27 23 29Q32 27 23 16ZM7 23L14 22"
      ],
      "color": "rgb(172, 251, 119)",
      "note": "Մինչ ԱԲ-ն կանջատեր պոմպերը, այգեգործները փրկեցին ինը սկուտեղ։ Հիշիր կապույտ կաթիլը։",
      "label": "Rain leaf",
      "file": "clue/rain-gardens.jpg"
    },
    {
      "title": "Salt Archive",
      "paths": [
        "M6 3H20L26 9V29H6ZM20 3V9H26M10 10H15M10 14H21",
        "M10 22H12M21 22H23M20 22A3.5 3.5 0 1 1 13 22A3.5 3.5 0 1 1 20 22"
      ],
      "color": "rgb(157, 248, 255)",
      "note": "Քարտեզից մի ջրհոր է անհետացել։ Բաց թողնված ազդանշանը ցույց է տալիս պատռված էջի տեղը։",
      "label": "Dish reader",
      "file": "clue/salt-archive.jpg"
    },
    {
      "title": "Tideglass Works",
      "paths": [
        "M12 8V4H20V8L24 12V26Q24 28 22 28H10Q8 28 8 26V12ZM12 8H20M10 3H22",
        "M11 17Q14 14 17 17T24 17M24 13Q31 15 26 20M12 21H20M12 24H17"
      ],
      "color": "rgb(255, 194, 106)",
      "note": "Մյուս ափի համար երեք տափաշիշ կա։ Գտիր խմելու ջրի տափաշշի օղակը։",
      "label": "Half gate",
      "file": "clue/tideglass-works.jpg"
    },
    {
      "title": "Reedline Conservatory",
      "paths": [
        "M15 14Q9 5 3 7Q3 16 11 17Q4 24 10 26L16 20L22 26Q28 24 21 17Q29 16 29 7Q23 5 17 14",
        "M16 12V22M16 12L13 5M16 12L19 5M7 11L10 13M25 11L22 13"
      ],
      "color": "rgb(99, 246, 218)",
      "note": "ԱԲ-ն արգելել է գիշերաթիթեռին։ Մինչ տնկարանը կփակվի, գտիր այն ծաղիկը, որին թիթեռ է հարկավոր։",
      "label": "Nursery feed",
      "file": "clue/reedline-conservatory.jpg"
    },
    {
      "title": "Opal Viaduct",
      "paths": [
        "M3 11H11L14 14M18 14L21 11H29M3 17H11L13 12M19 12L21 17H29M6 11V27M26 11V27",
        "M3 7H11Q14 7 16 4Q18 7 21 7H29M9 22H21L18 19M21 22L18 25"
      ],
      "color": "rgb(126, 219, 255)",
      "note": "ԱԲ-ն վնասված ռելսը պիտանի է համարել։ Աշխատողները ուղևորների համար ուրիշ ճանապարհ են նշագրել։",
      "label": "Broken span",
      "file": "clue/opal-viaduct.jpg"
    },
    {
      "title": "Cinder Library",
      "paths": [
        "M3 26H29M5 7H11V24H5ZM11 4H17V24H11ZM19 9L24 7L29 22L24 24Z",
        "M7 12H9M13 8H15M13 20H15M21 13L25 12M5 20H11"
      ],
      "color": "rgb(186, 247, 247)",
      "note": "ԱԲ-ն փնտրում է կազմարարների ռադիոկապի ժամանակացույցը։ Մինչ հաջորդ ստուգումը նայիր դարակին։",
      "label": "Index fault",
      "file": "clue/cinder-library.jpg"
    },
    {
      "title": "Saffron Tideworks",
      "paths": [
        "M5 8H27V28H5ZM11 8V4H21V8M5 15H11M21 15H27M8 11V13M24 11V13",
        "M14 13H18V17H22V21H18V25H14V21H10V17H14Z"
      ],
      "color": "rgb(68, 251, 218)",
      "note": "ԱԲ-ն կանգնեցրել է բուժկետի բեռը։ Հետևիր բուժաշխատողների թողած սպիտակ գծերին։",
      "label": "Clinic case",
      "file": "clue/saffron-tideworks.jpg"
    },
    {
      "title": "Cloudbell Conservatory",
      "paths": [
        "M4 5H28V26H4ZM4 11H28M10 3V7M22 3V7",
        "M7 21H12L15 14L19 23L22 17H25"
      ],
      "color": "rgb(255, 198, 146)",
      "note": "ԱԲ-ն փակել է տանիքը։ Ճնշումն աճում է։ Գտիր հյուսիսային պատի գրառումը։",
      "label": "Pressure spike",
      "file": "clue/cloudbell-conservatory.jpg"
    },
    {
      "title": "Kestrel Cableway",
      "paths": [
        "M7 27H25L22 12H10ZM6 29H26M8 12L12 8H20L24 12M12 8C12 1 20 1 20 8",
        "M16 15Q11 24 16 24T16 15ZM3 13L5 14M29 13L27 14M2 20H5M27 20H30"
      ],
      "color": "rgb(119, 241, 255)",
      "note": "Ճոպանուղու խցիկը կանգնել է փրկարարների բակի վերևում։ Գտիր արույրե լապտերով ուղևորին։",
      "label": "Rescue gondola",
      "file": "clue/kestrel-cableway.jpg"
    },
    {
      "title": "Spindle Quay",
      "paths": [
        "M10 4H22L19 9Q27 16 26 24Q26 28 16 28T6 24Q5 16 13 9ZM11 9H21",
        "M16 12V22H10ZM19 14L23 22H19ZM11 25H22"
      ],
      "color": "rgb(167, 255, 207)",
      "note": "ԱԲ-ն հաշվում է յուրաքանչյուր կաթիլը։ Ի՞նչ են կարել նավաստիները ջրի տիկերին։",
      "label": "Twin sails",
      "file": "clue/spindle-quay.jpg"
    },
    {
      "title": "Coalclay",
      "paths": [
        "M10 4H22L20 8Q30 17 21 27H11Q2 17 12 8ZM12 8H20M10 28H22",
        "M10 15L16 13L22 17L15 17L19 23M11 18L10 21M14 19L13 22M17 20L16 23"
      ],
      "color": "rgb(126, 242, 255)",
      "note": "Հոպոպի պոչը պահում են պղնձե երեք կարեր։ Փնտրիր այդ նշանը չորացման դարակին։",
      "label": "Mended jar",
      "file": "clue/coalclay.jpg"
    },
    {
      "title": "Cerulean Lift",
      "paths": [
        "M5 17L17 6Q25 1 28 12L24 22L16 27H11M19 21A8 8 0 1 1 3 21A8 8 0 1 1 19 21",
        "M14 21A3 3 0 1 1 8 21A3 3 0 1 1 14 21M21 9L26 14M19 12L24 17"
      ],
      "color": "rgb(135, 249, 240)",
      "note": "Կապտականաչ կապոցի մեջ գտիր վիրակապերը։ Ո՞ր ճանապարհով կհասնես բուժկետ։",
      "label": "Aid chest",
      "file": "clue/cerulean-lift.jpg"
    },
    {
      "title": "Dyer’s Cut",
      "paths": [
        "M6 25C4 11 16 5 28 4L25 13L20 14L22 17L17 20L15 24Z",
        "M3 29L22 10M9 22L10 14M14 17L18 17"
      ],
      "color": "rgb(107, 249, 225)",
      "note": "Ներկարարները ջրի սայլի համար փետուր են փորագրել։ Նայիր եզրի կտրվածքին։",
      "label": "Heron seal",
      "file": "clue/dyers-cut.jpg"
    },
    {
      "title": "Ink Junction",
      "paths": [
        "M3 7L14 14Q21 5 25 12L29 13L24 15Q22 21 15 21L6 27L9 19L4 17L9 16Z",
        "M21 12H21.5M11 14L16 17M16 21L15 25M12 25H26"
      ],
      "color": "rgb(255, 205, 105)",
      "note": "ԱԲ-ն լռեցրել է տպարանը։ Թռչնի տպանկարում թաքնված է նախազգուշացումը։",
      "label": "Last edition",
      "file": "clue/ink-junction.jpg"
    },
    {
      "title": "Frostwheel",
      "paths": [
        "M4 4H28V10H4ZM9 10V14H23V10M5 23H27V28H5ZM12 23V20H20V23",
        "M3 21L28 14M16 5V8M7 15L4 13M24 19L28 21"
      ],
      "color": "rgb(99, 248, 255)",
      "note": "Ընկերոջն ազատելու համար բանվորները կանգնեցրել են ԱԲ-ի մամլիչը։ Զննիր կաղապարը կամ գտիր բանվորներին։",
      "label": "Press cycle",
      "file": "clue/frostwheel.jpg"
    },
    {
      "title": "Resonance",
      "paths": [
        "M3 24H29M4 18V22M10 12V22M16 7V22M22 12V22M28 18V22",
        "M3 15H5M9 9H11M15 4H17M21 9H23M27 15H29M8 28H24"
      ],
      "color": "rgb(88, 255, 216)",
      "note": "Հինգ բաց գույնի ցցիկները կարդա ձախից աջ։ Կարմիր բռնակը շարքի վերջն է։",
      "label": "Five beats",
      "file": "clue/resonance.jpg"
    },
    {
      "title": "Glaze Circuit",
      "paths": [
        "M3 11H29Q27 23 19 24H13Q5 23 3 11ZM10 27H22M6 15H11M22 15H26",
        "M15 11L12 15L18 19L16 24M17 18L22 16M12 3L17 7L9 8Z"
      ],
      "color": "rgb(251, 217, 130)",
      "note": "Տեսակավորող սարքը դեն է նետում ճաքած թասերը։ Գտիր կանաչ բեկորն ու ոսկեգույն լաքը։",
      "label": "Reject lane",
      "file": "clue/glaze-circuit.jpg"
    },
    {
      "title": "Rime Ferry",
      "paths": [
        "M3 19H29L24 25H8ZM3 29Q6 26 10 29L16 27L22 29L29 27",
        "M11 4L6 11H9L4 16H18L13 11H16ZM11 16V19M23 6V19M20 10L23 7L26 10M19 15L23 12L27 15"
      ],
      "color": "rgb(255, 204, 122)",
      "note": "ԱԲ-ն փակել է ջրանցքը։ Տնկարանի վերջին արևածաղիկներն ու եղևնիները հասցրու լաստանավին։",
      "label": "Winter ferry",
      "file": "clue/rime-ferry.jpg"
    },
    {
      "title": "Coil Market",
      "paths": [
        "M3 7H29V25H3ZM3 7L12 15M29 7L20 15M4 24L10 18M28 24L22 18",
        "M20 16A4 4 0 1 1 12 16A4 4 0 1 1 20 16M16 14V18M14 16H18"
      ],
      "color": "rgb(138, 250, 255)",
      "note": "ԱԲ-ն բացում է շուկայի նամակները։ Նայիր առաքիչի մեքենայի վերևում գրված դարպասի համարին։",
      "label": "Courier van",
      "file": "clue/coil-market.jpg"
    },
    {
      "title": "Rosevault",
      "paths": [
        "M3 5H29M16 5V9M26 19A10 10 0 1 1 6 19A10 10 0 1 1 26 19M6 5L11 10M26 5L21 10",
        "M16 12V19L21 21M9 19H10M22 19H23M16 25V26"
      ],
      "color": "rgb(110, 250, 250)",
      "note": "ԱԲ-ն ցուցատախտակից ջնջել է վերջին գնացքը։ Ո՞ր ժամն են բեռնակիրները թողել կայարանի ժամացույցին։",
      "label": "Station clock",
      "file": "clue/rosevault.jpg"
    }
  ],
  [
    {
      "title": "Switchyard",
      "note": "Հասար Switchyard։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/switchyard.jpg"
    },
    {
      "title": "Parallax",
      "note": "Հասար Parallax։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/parallax.jpg"
    },
    {
      "title": "Breakwater",
      "note": "Հասար Breakwater։ Բացիր մատյանը և ընտրիր «Postcards»։ Switchyard-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Last tram",
      "file": "pin/breakwater.jpg"
    },
    {
      "title": "Kiln Arcade",
      "note": "Հասար Kiln Arcade։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/kiln-arcade.jpg"
    },
    {
      "title": "Rain Gardens",
      "note": "Հասար Rain Gardens։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/rain-gardens.jpg"
    },
    {
      "title": "Salt Archive",
      "note": "Հասար Salt Archive։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/salt-archive.jpg"
    },
    {
      "title": "Tideglass Works",
      "note": "Հասար Tideglass Works։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/tideglass-works.jpg"
    },
    {
      "title": "Reedline Conservatory",
      "note": "Հասար Reedline Conservatory։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/reedline-conservatory.jpg"
    },
    {
      "title": "Opal Viaduct",
      "note": "Հասար Opal Viaduct։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/opal-viaduct.jpg"
    },
    {
      "title": "Cinder Library",
      "note": "Հասար Cinder Library։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/cinder-library.jpg"
    },
    {
      "title": "Saffron Tideworks",
      "note": "Հասար Saffron Tideworks։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/saffron-tideworks.jpg"
    },
    {
      "title": "Cloudbell Conservatory",
      "note": "Հասար Cloudbell Conservatory։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/cloudbell-conservatory.jpg"
    },
    {
      "title": "Kestrel Cableway",
      "note": "Հասար Kestrel Cableway։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/kestrel-cableway.jpg"
    },
    {
      "title": "Spindle Quay",
      "note": "Հասար Spindle Quay։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/spindle-quay.jpg"
    },
    {
      "title": "Coalclay",
      "note": "Հասար Coalclay։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/coalclay.jpg"
    },
    {
      "title": "Cerulean Lift",
      "note": "Հասար Cerulean Lift։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/cerulean-lift.jpg"
    },
    {
      "title": "Dyer’s Cut",
      "note": "Հասար Dyer’s Cut։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/dyers-cut.jpg"
    },
    {
      "title": "Ink Junction",
      "note": "Հասար Ink Junction։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/ink-junction.jpg"
    },
    {
      "title": "Frostwheel",
      "note": "Հասար Frostwheel։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/frostwheel.jpg"
    },
    {
      "title": "Resonance",
      "note": "Հասար Resonance։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/resonance.jpg"
    },
    {
      "title": "Glaze Circuit",
      "note": "Հասար Glaze Circuit։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/glaze-circuit.jpg"
    },
    {
      "title": "Rime Ferry",
      "note": "Հասար Rime Ferry։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/rime-ferry.jpg"
    },
    {
      "title": "Coil Market",
      "note": "Հասար Coil Market։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/coil-market.jpg"
    },
    {
      "title": "Rosevault",
      "note": "Հասար Rosevault։ Բացիր մատյանը և ընտրիր «Postcards»։ Breakwater-ում ամրացված լուսանկարը դեռ այստեղ է։",
      "label": "Water tug",
      "file": "pin/rosevault.jpg"
    }
  ],
  [
    {
      "title": "Breakwater · Water tug",
      "file": "clue/detail/water-wide.jpg",
      "note": "Նայիր ջրի քարշակի կողքի ժամացույցին։ Անձնակազմը շրջում է այն պարեկի հերթափոխին։",
      "label": "Water tug",
      "caption": "Վերադարձ առանց խոշորացման։",
      "wide": false
    },
    {
      "title": "Breakwater · Brass key",
      "file": "clue/detail/brass-key.jpg",
      "note": "Ջրատարի մոտից ատլասով հեռանալուց հետո կրկին բացիր ճանապարհը։ Հաջորդ հուշումը տանում է դեպի արույրե բանալին։",
      "label": "Brass key",
      "caption": "Գտիր Brass key կոճակը։",
      "wide": false
    },
    {
      "title": "Rain Gardens · 2 / 3",
      "file": "clue/detail/pollen.jpg",
      "note": "Ընտրված երկու ծաղիկների հերթականությունը պահպանվել է։ Մնում է գտնել երրորդը։",
      "label": "2 / 3",
      "caption": "Կարդա հուշումը և ընտրիր մեկ ուրիշ ծաղիկ։",
      "wide": false
    },
    {
      "title": "Rain Gardens · Bed 9",
      "file": "clue/detail/bed-nine.jpg",
      "note": "Բարձրացրած կտորը վերադառնալիս բաց է մնացել։ Փոշեհատիկների պիտակներով արդեն կարող ես բացել կողպեքը։",
      "label": "Bed 9",
      "caption": "Նայիր Bed 9 և Lower cloth կոճակներին։",
      "wide": false
    },
    {
      "title": "Ink Junction · Sunbird print",
      "file": "clue/detail/sunbird.jpg",
      "note": "Մամլիչն ավարտել է տպագրությունը։ Թռչնի պատկերում փնտրիր թաքնված զգուշացումը։",
      "label": "Sunbird print",
      "caption": "Վերադարձին երևում է տպագրության նոր հուշումը։",
      "wide": false
    },
    {
      "title": "Kestrel Cableway · Safe landing",
      "file": "clue/detail/winch.jpg",
      "note": "Ճոպանուղու խցիկը հասել է բակ։ Վայրէջքից հետո կարդա փրկարարների հաջորդ հուշումը։",
      "label": "Safe landing",
      "caption": "Հուշումը փոխվում է վայրէջքից հետո։",
      "wide": false
    },
    {
      "title": "Reedline Conservatory · 320 × 568",
      "label": "320 × 568",
      "file": "pin/trips/reedline-320.jpg",
      "note": "Նայիր վերադարձի երկար գրությանը։ Բացիկի վրա մնացել է ճնշման սանդղակի նշանը։",
      "caption": "Համեմատիր նաև ներքևի սլաքները։",
      "wide": false
    },
    {
      "title": "Reedline Conservatory · 568 × 320",
      "label": "568 × 320",
      "file": "pin/trips/reedline-568.jpg",
      "note": "Հեռախոսը շրջելուց հետո ստուգիր բացիկի աջ եզրը և շարժման կոճակները։",
      "caption": "Համեմատիր նաև ներքևի սլաքները։",
      "wide": true
    },
    {
      "title": "Reedline Conservatory · 2×",
      "label": "2×",
      "file": "pin/trips/reedline-new.jpg",
      "note": "Նոր բացիկն ամրացնելուց հետո սանդղակի տեղը գրավում է գիշերաթիթեռը։",
      "caption": "Համեմատիր նաև ներքևի սլաքները։",
      "wide": false
    },
    {
      "title": "Breakwater · 568 × 320",
      "label": "568 × 320",
      "file": "pin/trips/breakwater-rotated.jpg",
      "note": "Տեղափոխվելիս ստուգիր մատյանի և տեսարանի միջև եղած տարածությունը։",
      "caption": "Համեմատիր նաև ներքևի սլաքները։",
      "wide": true
    },
    {
      "title": "Cloudbell Conservatory · 568 × 320",
      "label": "568 × 320",
      "file": "pin/trips/cloudbell-conservatory-rotated.jpg",
      "note": "Գտիր քարշակի ավազե ժամացույցը ջերմոցի լուսանկարի ձախ կողմում։",
      "caption": "Համեմատիր նաև ներքևի սլաքները։",
      "wide": true
    },
    {
      "title": "Kiln Arcade · 568 × 320",
      "label": "568 × 320",
      "file": "pin/trips/kiln-arcade-rotated.jpg",
      "note": "Նայիր, թե մատյանի կողքին որքան տեղ է մնացել արհեստանոցի տեսարանի համար։",
      "caption": "Համեմատիր նաև ներքևի սլաքները։",
      "wide": true
    },
    {
      "title": "Switchyard · 568 × 320",
      "label": "568 × 320",
      "file": "pin/trips/switchyard-rotated.jpg",
      "note": "Համեմատիր վերնագրի ու երեք տողանոց հուշման համար մնացած տեղը։",
      "caption": "Համեմատիր նաև ներքևի սլաքները։",
      "wide": true
    }
  ]
];
