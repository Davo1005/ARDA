const scenes=[
  {
    "name": "Switchyard",
    "color": "#7af9ed",
    "paths": [
      "M11 26V12Q11 8 15 8H29Q33 8 33 12V26L30 31H14ZM11 21H33M16 31L12 36M28 31L32 36M22 8V4",
      "M16 13H28V18H16ZM16 26H18M26 26H28"
    ],
    "slug": "switchyard",
    "note": "Քանի դեռ ԱԲ-ի մամլիչը չի քանդել ռելսերը, մի տրամվայ էլ կհասցնենք անցկացնել։",
    "stories": [
      {
        "slug": "switchyard",
        "branch": "story",
        "label": "Call the tram",
        "hy": "Կանչիր տրամվայը",
        "start": {
          "title": "Last tram",
          "body": "Վարորդները վերջին տրամվայը թաքցրել են ԱԲ-ի պարեկից։ Գտիր պատռված տոմսի կեսը։",
          "before": "story/before-switchyard-story-1.jpg",
          "after": "story/after-switchyard-story-1.jpg"
        },
        "options": [
          {
            "label": "Find ticket",
            "hy": "Գտնել տոմսը",
            "title": "Taped lens",
            "body": "Դեղին ժապավենը փակում է սկաները։ Հետևիր տոմսի երկու ոսկեգույն ռելսերին։",
            "before": "story/before-switchyard-story-2.jpg",
            "after": "story/after-switchyard-story-2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-switchyard.jpg",
      "after": "touch/after-switchyard.jpg"
    }
  },
  {
    "name": "Parallax",
    "color": "#6bf1ff",
    "paths": [
      "M9 16L28 35Q9 36 9 16ZM19 26L29 16M27 14L31 18M16 32L12 37M9 37H24",
      "M23 11Q32 10 34 21M23 5Q38 5 40 21"
    ],
    "slug": "parallax",
    "note": "Փրկության ազդանշանն ուղարկիր ապակե աչքի երկու պտույտների արանքում։",
    "stories": [
      {
        "slug": "parallax",
        "branch": "story",
        "label": "Send a letter",
        "hy": "Նամակ ուղարկիր",
        "start": {
          "title": "Listening dish",
          "body": "Բլրի խմբին պետք է հաղորդագրություն ուղարկել երկու սկանավորումների արանքում։ Նկատիր ռադիոյի սանդղակի բացը։",
          "before": "story/before-parallax-story-1.jpg",
          "after": "story/after-parallax-story-1.jpg"
        },
        "options": [
          {
            "label": "Follow trail",
            "hy": "Հետևել հետքերին",
            "title": "Mirror lane",
            "body": "Ձյան մեջ ոսկեգույն եռանկյունիները տանում են դեպի փրկված երեք հայելիները։",
            "before": "story/before-parallax-story-2.jpg",
            "after": "story/after-parallax-story-2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-parallax.jpg",
      "after": "touch/after-parallax.jpg"
    }
  },
  {
    "name": "Breakwater",
    "color": "#5cfdc9",
    "paths": [
      "M5 24H39L33 32H12ZM11 24V16H28L33 24M16 16V10H22V16M9 37Q14 34 20 37T34 37",
      "M16 20H19M23 20H26M32 6Q26 14 32 14Q38 14 32 6Z"
    ],
    "slug": "breakwater",
    "note": "Մեքենաները տարան մարտկոցները։ Մեր քարշակում դեռ խմելու ջուր կա։",
    "stories": [
      {
        "slug": "breakwater",
        "branch": "story",
        "label": "Follow the sand",
        "hy": "Հետևիր ավազին",
        "start": {
          "title": "Water tug",
          "body": "Պարեկների հերթափոխին խումբը շրջում է ավազե ժամացույցը։ Պետք է ջուրը մղեն մինչև ավազը վերջանա։",
          "before": "story/before-breakwater-story-1.jpg",
          "after": "story/after-breakwater-story-1.jpg"
        },
        "options": [
          {
            "label": "Transfer hose",
            "hy": "Ջրի խողովակ",
            "title": "Transfer hose",
            "body": "Նայիր ոսկեգույն ծխնելույզից ու պոմպի կարմիր անիվից այն կողմ։ Նավախելի պատուհանից երկրորդ ժամացույցն է կախված։",
            "before": "story/before-breakwater-story-2.jpg",
            "after": "story/after-breakwater-story-2.jpg"
          },
          {
            "label": "Signal tug",
            "hy": "Ազդանշան տալ",
            "title": "Life ring locker",
            "body": "Քարշակին ապահով անցում է պետք։ Ի՞նչ դրոշ են թողել նավավարները պահարանի վրա։",
            "before": "story/before-breakwater-story-2-alt1.jpg",
            "after": "story/after-breakwater-story-2-alt1.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-breakwater.jpg",
      "after": "touch/after-breakwater.jpg"
    }
  },
  {
    "name": "Kiln Arcade",
    "color": "#60fbff",
    "paths": [
      "M8 14H36V34H8ZM17 14V9H27V14M8 18H36",
      "M19 21H25V24H29V29H25V32H19V29H15V24H19Z"
    ],
    "slug": "kiln-arcade",
    "note": "Ձուլարանում պողպատե վերջույթներ են ձուլում։ Մեզ մի արկղ բժշկական բեկակալ է մնացել։",
    "stories": [
      {
        "slug": "kiln-arcade",
        "branch": "story",
        "label": "Pass the splint",
        "hy": "Հասցրու բեկակալը",
        "start": {
          "title": "Night furnaces",
          "body": "ԱԲ-ն պահել է բուժկետի համար նախատեսված բեկակալը։ Բրուտների կապույտ սալիկներով անցիր երեք կարմիր ընթերցիչների կողքով։",
          "before": "story/before-kiln-arcade-story-1.jpg",
          "after": "story/after-kiln-arcade-story-1.jpg"
        },
        "options": [
          {
            "label": "First door",
            "hy": "Առաջին դուռ",
            "title": "Clay gate",
            "body": "Առաջին դռան վրա մեկ ոսկեգույն շեղանկյուն կա։ Ի՞նչ նշան է կապույտ սալիկի վրա։",
            "before": "story/before-kiln-arcade-story-2.jpg",
            "after": "story/after-kiln-arcade-story-2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-kiln-arcade.jpg",
      "after": "touch/after-kiln-arcade.jpg"
    }
  },
  {
    "name": "Rain Gardens",
    "color": "#acfb77",
    "paths": [
      "M7 29L19 13H25L37 29M10 33H34M22 14V6M16 6H28",
      "M22 34V28Q10 27 14 21Q21 21 22 28Q25 20 31 22Q30 28 22 28"
    ],
    "slug": "rain-gardens",
    "note": "Երբ սկաները շրջվի, սածիլները թաքցրու բրեզենտի տակ։",
    "stories": [
      {
        "slug": "rain-gardens",
        "branch": "story",
        "label": "Find tray nine",
        "hy": "Գտիր իններորդ սկուտեղը",
        "start": {
          "title": "Rain leaf",
          "body": "Մինչ ԱԲ-ն կանջատեր պոմպերը, այգեպանները փրկեցին ինը սկուտեղ։ Հիշիր կապույտ կաթիլը։",
          "before": "story/before-rain-gardens-story-1.jpg",
          "after": "story/after-rain-gardens-story-1.jpg"
        },
        "options": [
          {
            "label": "Lens",
            "hy": "Ոսպնյակ",
            "title": "Missing tray",
            "body": "Ութ կանաչ վանդակ կա։ Պատի վրա գտիր պատկերի մեծ օրինակը։",
            "before": "story/before-rain-gardens-story-2.jpg",
            "after": "story/after-rain-gardens-story-2.jpg"
          },
          {
            "label": "Wall",
            "hy": "Պատ",
            "title": "The count",
            "body": "Ո՞ր շարքում է դատարկ ոսկեգույն վանդակը։",
            "before": "story/before-rain-gardens-story-2-alt1.jpg",
            "after": "story/after-rain-gardens-story-2-alt1.jpg"
          }
        ]
      },
      {
        "slug": "rain-gardens",
        "branch": "thread",
        "label": "Divert rain",
        "hy": "Փոխիր անձրևի հոսքը",
        "start": {
          "title": "Ninth outlet",
          "body": "ԱԲ-ն կտրել է մի մարգի ջուրը։ Ո՞ր նշանն է փակում ելքը։",
          "before": "story/before-rain-gardens-thread-1.jpg",
          "after": "story/after-rain-gardens-thread-1.jpg"
        },
        "options": [
          {
            "label": "Bar",
            "hy": "Գիծ",
            "title": "Ninth outlet",
            "body": "Կանաչ գծերով ջուրը հոսում է։ Ներքևի շարքում գտիր սաթագույն նշանը։",
            "before": "story/before-rain-gardens-thread-2.jpg",
            "after": "story/after-rain-gardens-thread-2.jpg"
          },
          {
            "label": "Cross",
            "hy": "Խաչ",
            "title": "Hand pump",
            "body": "Այգեպանները շրջանցիկ խողովակ են տեղադրել։ Անիվը պտտիր ոսկեգույն սլաքի ուղղությամբ։",
            "before": "story/before-rain-gardens-thread-2-alt1.jpg",
            "after": "story/after-rain-gardens-thread-2-alt1.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-rain-gardens.jpg",
      "after": "touch/after-rain-gardens.jpg"
    }
  },
  {
    "name": "Salt Archive",
    "color": "#9df8ff",
    "paths": [
      "M7 15H37V34H7ZM12 15L27 5M12 21H22M12 25H22M12 29H22",
      "M27 25A3 3 0 1 0 33 25A3 3 0 1 0 27 25M30 25L34 21"
    ],
    "slug": "salt-archive",
    "note": "Մարտկոցների բզզոցի մեջ փորձիր որսալ մեր հին հաղորդիչի ձայնը։",
    "stories": [
      {
        "slug": "salt-archive",
        "branch": "story",
        "label": "Find the well",
        "hy": "Գտիր ջրհորը",
        "start": {
          "title": "Dish reader",
          "body": "ԱԲ-ն ջրհորը ջնջել է հատակագծից։ Դատարկ օղակը նշում է պակասող էջը։",
          "before": "story/before-salt-archive-story-1.jpg",
          "after": "story/after-salt-archive-story-1.jpg"
        },
        "options": [
          {
            "label": "Salt",
            "hy": "Աղ",
            "title": "Salt peaks",
            "body": "Խումբը թղթե օրինակ է պահել։ Պատի վրա փնտրիր այս վեցաթև բյուրեղը։",
            "before": "story/before-salt-archive-story-2.jpg",
            "after": "story/after-salt-archive-story-2.jpg"
          },
          {
            "label": "Wall",
            "hy": "Պատ",
            "title": "Salt pans",
            "body": "Ո՞վ է կնքված էջն անցկացնում ճառագայթի կողքով։",
            "before": "story/before-salt-archive-story-2-alt1.jpg",
            "after": "story/after-salt-archive-story-2-alt1.jpg"
          }
        ]
      },
      {
        "slug": "salt-archive",
        "branch": "thread",
        "label": "Mark well",
        "hy": "Նշիր ջրհորը",
        "start": {
          "title": "Lost well",
          "body": "ԱԲ-ն ջնջել է ջրհորի տեղը։ Հետևիր ժանգագույն ջրանցքին և ընտրիր օղակը։",
          "before": "story/before-salt-archive-thread-1.jpg",
          "after": "story/after-salt-archive-thread-1.jpg"
        },
        "options": [
          {
            "label": "Left",
            "hy": "Ձախ",
            "title": "Dry ground",
            "body": "Ջրանցքն այստեղ ընդհատվում է։ Փորձիր աղվեսից այն կողմ երևացող բլուրները։",
            "before": "story/before-salt-archive-thread-2.jpg",
            "after": "story/after-salt-archive-thread-2.jpg"
          },
          {
            "label": "Middle",
            "hy": "Մեջտեղ",
            "title": "Dry ground",
            "body": "Աղվեսը ցույց է տալիս ճանապարհը։ Հետևիր նրանից այն կողմ գնացող ժանգագույն գծին։",
            "before": "story/before-salt-archive-thread-2-alt1.jpg",
            "after": "story/after-salt-archive-thread-2-alt1.jpg"
          },
          {
            "label": "Right",
            "hy": "Աջ",
            "title": "Well restored",
            "body": "Ջուրը հասավ գյուղ։ Բացիր սերմերի բաժինը և տնկիր այգին։",
            "before": "story/before-salt-archive-thread-2-alt2.jpg",
            "after": "story/after-salt-archive-thread-2-alt2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-salt-archive.jpg",
      "after": "touch/after-salt-archive.jpg"
    },
    "doors": [
      "doors/salt-archive-before.webp",
      "doors/salt-archive-0.webp",
      "doors/salt-archive-1.webp",
      "doors/salt-archive-2.webp",
      "doors/salt-archive-3.webp"
    ]
  },
  {
    "name": "Tideglass Works",
    "color": "#ffc26a",
    "paths": [
      "M13 35H30M17 35V13H26V35M10 9H26L34 14M17 19H8V23",
      "M8 26Q2 34 8 34Q14 34 8 26ZM21 17H22M21 22H22"
    ],
    "slug": "tideglass-works",
    "note": "Մինչև մեքենաները քանդում են ջրարգելակները, պաշար հասցրու լողանի հերթապահներին։",
    "stories": [
      {
        "slug": "tideglass-works",
        "branch": "story",
        "label": "Send water",
        "hy": "Ջուր ուղարկիր",
        "start": {
          "title": "Half gate",
          "body": "Հակառակ ափին երեք տափաշիշ է պետք։ Գտիր խմբի խմելու ջրի շշին կապված օղակը։",
          "before": "story/before-tideglass-works-story-1.jpg",
          "after": "story/after-tideglass-works-story-1.jpg"
        },
        "options": [
          {
            "label": "Find loop",
            "hy": "Գտնել օղակը",
            "title": "Sealed flasks",
            "body": "Միջին տափաշշին բաց գույնի պարան է կապված։ Կապելուց առաջ ստուգիր ջրի մակարդակը։",
            "before": "story/before-tideglass-works-story-2.jpg",
            "after": "story/after-tideglass-works-story-2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-tideglass-works.jpg",
      "after": "touch/after-tideglass-works.jpg"
    }
  },
  {
    "name": "Reedline Conservatory",
    "color": "#63f6da",
    "paths": [
      "M9 34V19Q9 8 22 7Q35 8 35 19V34M6 35H38M19 7V4H25V7",
      "M22 33V18M22 23Q22 13 30 14Q30 23 22 23M22 28Q13 28 14 20Q22 20 22 28"
    ],
    "slug": "reedline-conservatory",
    "note": "Դահլիճի լույսերը մարեցին։ Վերջին կտրոնները դուրս բերեցինք ապակե տարաներով։",
    "stories": [
      {
        "slug": "reedline-conservatory",
        "branch": "story",
        "label": "Save a bloom",
        "hy": "Փրկիր ծաղիկը",
        "start": {
          "title": "Nursery feed",
          "body": "ԱԲ-ն արգելել է գիշերաթիթեռին։ Մինչ տնկարանը կփակվի, գտիր նրան սպասող ծաղիկը։",
          "before": "story/before-reedline-conservatory-story-1.jpg",
          "after": "story/after-reedline-conservatory-story-1.jpg"
        },
        "options": [
          {
            "label": "Notice",
            "hy": "Հայտարարություն",
            "title": "Sorter",
            "body": "Կարմիր թեք գիծը նշանակում է վնասատու։ Այգեպանները ջրհորդանի վրա կապույտ նշաններ են թողել։",
            "before": "story/before-reedline-conservatory-story-2.jpg",
            "after": "story/after-reedline-conservatory-story-2.jpg"
          },
          {
            "label": "Pipe",
            "hy": "Խողովակ",
            "title": "Downpipe",
            "body": "Կապույտ կետերը տանում են անկյունից այն կողմ։ Համեմատիր դրանք թիթեռի թևերի հետ։",
            "before": "story/before-reedline-conservatory-story-2-alt1.jpg",
            "after": "story/after-reedline-conservatory-story-2-alt1.jpg"
          }
        ]
      },
      {
        "slug": "reedline-conservatory",
        "branch": "thread",
        "label": "Guide moth",
        "hy": "Ուղեկցիր թիթեռին",
        "start": {
          "title": "Night shift",
          "body": "Թեքիր փեղկերը, որ ԱԲ-ի ճառագայթը չդիպչի թիթեռին ու վերևի պահոցին։",
          "before": "story/before-reedline-conservatory-thread-1.jpg",
          "after": "story/after-reedline-conservatory-thread-1.jpg"
        },
        "options": [
          {
            "label": "Up",
            "hy": "Վերև",
            "title": "Vault alarm",
            "body": "Ճառագայթը դիպավ տվիչին։ Փեղկերը թեքիր դեպի հողը։",
            "before": "story/before-reedline-conservatory-thread-2.jpg",
            "after": "story/after-reedline-conservatory-thread-2.jpg"
          },
          {
            "label": "Down",
            "hy": "Ներքև",
            "title": "Safe passage",
            "body": "Գտիր թևերի երկու կապույտ բծերին համապատասխանող ծաղիկը։",
            "before": "story/before-reedline-conservatory-thread-2-alt1.jpg",
            "after": "story/after-reedline-conservatory-thread-2-alt1.jpg"
          },
          {
            "label": "Fly",
            "hy": "Թռչել",
            "title": "Spotted",
            "body": "Սկաները տեսավ թևերը։ Մինչ թիթեռը կթռչի, ճառագայթն ուղղիր այլ կողմ։",
            "before": "story/before-reedline-conservatory-thread-2-alt2.jpg",
            "after": "story/after-reedline-conservatory-thread-2-alt2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-reedline-conservatory.jpg",
      "after": "touch/after-reedline-conservatory.jpg"
    },
    "doors": [
      "doors/reedline-conservatory-before.webp",
      "doors/reedline-conservatory-0.webp",
      "doors/reedline-conservatory-1.webp",
      "doors/reedline-conservatory-2.webp",
      "doors/reedline-conservatory-3.webp"
    ]
  },
  {
    "name": "Opal Viaduct",
    "color": "#7edbff",
    "paths": [
      "M5 14H39M5 18H39M9 18V35M35 18V35M12 27Q22 12 32 27",
      "M16 35V29H24L28 32V35ZM18 37H19M25 37H26"
    ],
    "slug": "opal-viaduct",
    "note": "Մի հայտնվիր պահակի տեսադաշտում։ Չափագրողների մեքենան ապահով նավամատույցի մոտ է։",
    "stories": [
      {
        "slug": "opal-viaduct",
        "branch": "story",
        "label": "Find the kite",
        "hy": "Գտիր օդապարիկը",
        "start": {
          "title": "Broken span",
          "body": "ԱԲ-ն թույլատրել է երթևեկել կոտրված ռելսով։ Խումբը ճանապարհ է նշել ճանապարհին մնացած ուղևորների համար։",
          "before": "story/before-opal-viaduct-story-1.jpg",
          "after": "story/after-opal-viaduct-story-1.jpg"
        },
        "options": [
          {
            "label": "Map",
            "hy": "Քարտեզ",
            "title": "Footpath chart",
            "body": "Կարմիր գիծն անցնում է ռելսերի տակով։ Քարտեզից վերև գտիր խմբի ազդանշանը։",
            "before": "story/before-opal-viaduct-story-2.jpg",
            "after": "story/after-opal-viaduct-story-2.jpg"
          },
          {
            "label": "Gate",
            "hy": "Դարպաս",
            "title": "South gate",
            "body": "Ի՞նչ ազդանշան է ծածանվում կամարների վերևում։",
            "before": "story/before-opal-viaduct-story-2-alt1.jpg",
            "after": "story/after-opal-viaduct-story-2-alt1.jpg"
          }
        ]
      },
      {
        "slug": "opal-viaduct",
        "branch": "thread",
        "label": "Fly signal",
        "hy": "Օդապարիկով ազդանշան տուր",
        "start": {
          "title": "Signal bench",
          "body": "ԱԲ-ն անցումը դեռ անվտանգ է ցույց տալիս։ Գտիր սյունը, որի երկու անցքերը համապատասխանում են օդապարիկի կոճին։",
          "before": "story/before-opal-viaduct-thread-1.jpg",
          "after": "story/after-opal-viaduct-thread-1.jpg"
        },
        "options": [
          {
            "label": "Teal",
            "hy": "Կապտականաչ",
            "title": "Rail stamp",
            "body": "Մեկ անցքը վերադարձնում է գնացքի մոտ։ Երկու անցք փնտրիր ոսկեգույն թիթեղի վրա։",
            "before": "story/before-opal-viaduct-thread-2.jpg",
            "after": "story/after-opal-viaduct-thread-2.jpg"
          },
          {
            "label": "Gold",
            "hy": "Ոսկեգույն",
            "title": "Path stamp",
            "body": "Երկու անցքերը բացում են գիծը։ Ստուգիր հողմացույցը կամ փորձիր օդապարիկը։",
            "before": "story/before-opal-viaduct-thread-2-alt1.jpg",
            "after": "story/after-opal-viaduct-thread-2-alt1.jpg"
          }
        ]
      },
      {
        "slug": "opal-viaduct",
        "branch": "hall",
        "label": "Light span",
        "hy": "Լուսավորիր կամուրջը",
        "start": {
          "title": "Rail survey",
          "body": "ԱԲ-ն գիծը բաց է ցույց տալիս։ Ստուգիր պահարանի հակառակ կողմը։",
          "before": "story/before-opal-viaduct-hall-1.jpg",
          "after": "story/after-opal-viaduct-hall-1.jpg"
        },
        "options": [
          {
            "label": "Turn",
            "hy": "Շրջել",
            "title": "Crew cabinet",
            "body": "Խումբը քերծել է դրոնի նկարը։ Ի՞նչ է կախված կոտրված ռելսի տակ։",
            "before": "story/before-opal-viaduct-hall-2.jpg",
            "after": "story/after-opal-viaduct-hall-2.jpg"
          },
          {
            "label": "Train",
            "hy": "Գնացք",
            "title": "Rail survey",
            "body": "Գնացքը տեղից չի շարժվել։ Ստուգիր ցուցանակի հակառակ կողմում պատկերված ռելսը։",
            "before": "story/before-opal-viaduct-hall-2-alt1.jpg",
            "after": "story/after-opal-viaduct-hall-2-alt1.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-opal-viaduct.jpg",
      "after": "touch/after-opal-viaduct.jpg"
    }
  },
  {
    "name": "Cinder Library",
    "color": "#baf7f7",
    "paths": [
      "M22 34Q15 29 7 31V13Q16 11 22 16Q28 11 37 13V31Q29 29 22 34ZM22 16V34",
      "M12 19L19 21M12 24L19 26M26 21L32 19M26 26L32 24M22 10V5"
    ],
    "slug": "cinder-library",
    "note": "Կապի հանգույցը խլացնում է մեր կանչերը։ Հաջորդ գրությունը գրքի մեջ դիր։",
    "stories": [
      {
        "slug": "cinder-library",
        "branch": "story",
        "label": "Find book five",
        "hy": "Գտիր հինգերորդ գիրքը",
        "start": {
          "title": "Index fault",
          "body": "ԱԲ-ն փնտրում է կազմարարների ռադիոկապի ժամանակացույցը։ Մինչ հաջորդ սկանավորումը ստուգիր դարակը։",
          "before": "story/before-cinder-library-story-1.jpg",
          "after": "story/after-cinder-library-story-1.jpg"
        },
        "options": [
          {
            "label": "Shelf",
            "hy": "Դարակ",
            "title": "Empty shelf",
            "body": "Քանի՞ կապտականաչ գիրք է մնացել դարակում։",
            "before": "story/before-cinder-library-story-2.jpg",
            "after": "story/after-cinder-library-story-2.jpg"
          },
          {
            "label": "Gap",
            "hy": "Բաց տեղ",
            "title": "Book barricade",
            "body": "Միջին տեղը դատարկ է։ Հաշվիր միայն կապտականաչ կազմերը։",
            "before": "story/before-cinder-library-story-2-alt1.jpg",
            "after": "story/after-cinder-library-story-2-alt1.jpg"
          }
        ]
      },
      {
        "slug": "cinder-library",
        "branch": "thread",
        "label": "Fold moth",
        "hy": "Թղթե թիթեռ ծալիր",
        "start": {
          "title": "Book five",
          "body": "Ծալիր հաղորդումների ժամանակացույցը թևերի նման։ Ընտրիր երկու ոսկեգույն աստղով զույգը։",
          "before": "story/before-cinder-library-thread-1.jpg",
          "after": "story/after-cinder-library-thread-1.jpg"
        },
        "options": [
          {
            "label": "Left",
            "hy": "Ձախ",
            "title": "Moon seal",
            "body": "Լուսինները խաբուսիկ նշան են։ Գտիր երկու աստղ։",
            "before": "story/before-cinder-library-thread-2.jpg",
            "after": "story/after-cinder-library-thread-2.jpg"
          },
          {
            "label": "Middle",
            "hy": "Մեջտեղ",
            "title": "Paper courier",
            "body": "ԱԲ-ի ճառագայթը հատում է կամարը։ Մանուշակագույն կտորով շեղիր այն։",
            "before": "story/before-cinder-library-thread-2-alt1.jpg",
            "after": "story/after-cinder-library-thread-2-alt1.jpg"
          },
          {
            "label": "Right",
            "hy": "Աջ",
            "title": "Diamond seal",
            "body": "Շեղանկյուններով նշված է ԱԲ-ի պատճենը։ Գտիր աստղերը։",
            "before": "story/before-cinder-library-thread-2-alt2.jpg",
            "after": "story/after-cinder-library-thread-2-alt2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-cinder-library.jpg",
      "after": "touch/after-cinder-library.jpg"
    }
  },
  {
    "name": "Saffron Tideworks",
    "color": "#44fbda",
    "paths": [
      "M6 8H36L29 15H6M10 15V36M16 15V36M6 36H20M30 15V20M24 21H36V34H24Z",
      "M27 27H33M30 24V30M13 11H17M22 11H26"
    ],
    "slug": "saffron-tideworks",
    "note": "Կռունկն անցել է լիցքավորման կայանի հսկողության տակ։ Դեղատուփը հասցրու նավամատույց։",
    "stories": [
      {
        "slug": "saffron-tideworks",
        "branch": "story",
        "label": "Free the case",
        "hy": "Ազատիր արկղը",
        "start": {
          "title": "Clinic case",
          "body": "ԱԲ-ն կանգնեցրել է բուժկետի բեռը։ Բուժակների սպիտակ գծերով հասիր պահարանին։",
          "before": "story/before-saffron-tideworks-story-1.jpg",
          "after": "story/after-saffron-tideworks-story-1.jpg"
        },
        "options": [
          {
            "label": "Locker",
            "hy": "Պահարան",
            "title": "Rescue sail",
            "body": "Նայիր փարոսից աջ։ Բուժակները կանաչ ապակու վերևում նշան են թողել։",
            "before": "story/before-saffron-tideworks-story-2.jpg",
            "after": "story/after-saffron-tideworks-story-2.jpg"
          },
          {
            "label": "Scan",
            "hy": "Սկաներ",
            "title": "AI tracker",
            "body": "ԱԲ-ի սկաների վրա սպիտակ գծեր չկան։ Ստուգիր հակառակ կողմի նշանը։",
            "before": "story/before-saffron-tideworks-story-2-alt1.jpg",
            "after": "story/after-saffron-tideworks-story-2-alt1.jpg"
          }
        ]
      },
      {
        "slug": "saffron-tideworks",
        "branch": "thread",
        "label": "Deliver case",
        "hy": "Հասցրու արկղը",
        "start": {
          "title": "Clinic run",
          "body": "Գտիր երկու սպիտակ գծով արկղն ու ընտրիր այն։",
          "before": "story/before-saffron-tideworks-thread-1.jpg",
          "after": "story/after-saffron-tideworks-thread-1.jpg"
        },
        "options": [
          {
            "label": "Left",
            "hy": "Ձախ",
            "title": "Wrong case",
            "body": "Մեկ գիծ է։ Բուժկետին երկու գծով արկղն է պետք։",
            "before": "story/before-saffron-tideworks-thread-2.jpg",
            "after": "story/after-saffron-tideworks-thread-2.jpg"
          },
          {
            "label": "Middle",
            "hy": "Մեջտեղ",
            "title": "On board",
            "body": "ԱԲ-ն հսկում է ջրանցքը։ Ի՞նչը կթաքցնի նավակը։",
            "before": "story/before-saffron-tideworks-thread-2-alt1.jpg",
            "after": "story/after-saffron-tideworks-thread-2-alt1.jpg"
          },
          {
            "label": "Right",
            "hy": "Աջ",
            "title": "Wrong case",
            "body": "Երեք գիծ է։ Փնտրիր երկուսը։",
            "before": "story/before-saffron-tideworks-thread-2-alt2.jpg",
            "after": "story/after-saffron-tideworks-thread-2-alt2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-saffron-tideworks.jpg",
      "after": "touch/after-saffron-tideworks.jpg"
    }
  },
  {
    "name": "Cloudbell Conservatory",
    "color": "#ffc692",
    "paths": [
      "M7 22Q3 13 13 13Q19 2 28 12Q39 11 37 22ZM13 27V30M31 27V30",
      "M22 25Q12 37 22 38Q32 37 22 25Z"
    ],
    "slug": "cloudbell-conservatory",
    "note": "Անձրևը կառավարում է ԱԲ-ի կայանը։ Այստեղ ամեն կաթիլը հաշվով ենք բաժանում։",
    "stories": [
      {
        "slug": "cloudbell-conservatory",
        "branch": "story",
        "label": "Free the vent",
        "hy": "Բացիր օդանցքը",
        "start": {
          "title": "Pressure spike",
          "body": "ԱԲ-ն փակել է տանիքը։ Ճնշումն աճում է։ Հյուսիսային պատի վրա ստուգիր այգեպանների գրառումը։",
          "before": "story/before-cloudbell-conservatory-story-1.jpg",
          "after": "story/after-cloudbell-conservatory-story-1.jpg"
        },
        "options": [
          {
            "label": "Wall",
            "hy": "Պատ",
            "title": "Seal test",
            "body": "Հաշվիր ոսկեգույն գծից վեր բարձրացող գագաթները։ Թիվը հիշիր դարպասի վերևի ձեռքի համար։",
            "before": "story/before-cloudbell-conservatory-story-2.jpg",
            "after": "story/after-cloudbell-conservatory-story-2.jpg"
          },
          {
            "label": "Gate",
            "hy": "Դարպաս",
            "title": "East gate",
            "body": "Այգեպանները դարպասի վերևում նշան են թողել։ Քանի՞ գագաթ էր երևում փորձարկման ժամանակ։",
            "before": "story/before-cloudbell-conservatory-story-2-alt1.jpg",
            "after": "story/after-cloudbell-conservatory-story-2-alt1.jpg"
          }
        ]
      },
      {
        "slug": "cloudbell-conservatory",
        "branch": "thread",
        "label": "Pump air",
        "hy": "Օդ մղիր",
        "start": {
          "title": "Air lock",
          "body": "ԱԲ-ի սեղմակից առաջ հասցրու սլաքը ոսկեգույն նշանին ու ամրացրու։",
          "before": "story/before-cloudbell-conservatory-thread-1.jpg",
          "after": "story/after-cloudbell-conservatory-thread-1.jpg"
        },
        "options": [
          {
            "label": "Pump",
            "hy": "Մղել",
            "title": "Pressure 1/5",
            "body": "Ճնշումը 1/5 է։ Սլաքը նշանից ցածր է։ Օդ մղիր։",
            "before": "story/before-cloudbell-conservatory-thread-2.jpg",
            "after": "story/after-cloudbell-conservatory-thread-2.jpg"
          },
          {
            "label": "Lock",
            "hy": "Ամրացնել",
            "title": "Loose catch",
            "body": "ԱԲ-ի սեղմակը փակվեց։ Փուքսին ավելի շատ օդ տուր։",
            "before": "story/before-cloudbell-conservatory-thread-2-alt1.jpg",
            "after": "story/after-cloudbell-conservatory-thread-2-alt1.jpg"
          },
          {
            "label": "Bleed",
            "hy": "Օդը բաց թողնել",
            "title": "Pressure 0/5",
            "body": "Ճնշումը 0/5 է։ Սլաքը բարձրացնելու համար օդ մղիր։",
            "before": "story/before-cloudbell-conservatory-thread-2-alt2.jpg",
            "after": "story/after-cloudbell-conservatory-thread-2-alt2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-cloudbell-conservatory.jpg",
      "after": "touch/after-cloudbell-conservatory.jpg"
    }
  },
  {
    "name": "Kestrel Cableway",
    "color": "#77f1ff",
    "paths": [
      "M4 16L40 6M22 11V18M12 18H32L35 31L31 35H13L9 31ZM11 28H33M22 19V28",
      "M15 23H18M26 23H29M19 31H25"
    ],
    "slug": "kestrel-cableway",
    "note": "Մինչ դիտակը հետ կշրջվի, մեր փարոսի լույսով գտիր կանգ առած խցիկը։",
    "stories": [
      {
        "slug": "kestrel-cableway",
        "branch": "story",
        "label": "Signal car",
        "hy": "Նշան տուր խցիկին",
        "start": {
          "title": "Rescue gondola",
          "body": "Փրկարարների բակի վերևում խցիկ է կանգնել։ Գտիր փողային լամպով ուղևորին։",
          "before": "story/before-kestrel-cableway-story-1.jpg",
          "after": "story/after-kestrel-cableway-story-1.jpg"
        },
        "options": [
          {
            "label": "Read lamp",
            "hy": "Ստուգել լամպը",
            "title": "Rescue watch",
            "body": "Լամպի մոտ ձեռնոց է բարձրանում։ Կարդա պատուհանի տակի երեք նշանները։",
            "before": "story/before-kestrel-cableway-story-2.jpg",
            "after": "story/after-kestrel-cableway-story-2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-kestrel-cableway.jpg",
      "after": "touch/after-kestrel-cableway.jpg"
    }
  },
  {
    "name": "Spindle Quay",
    "color": "#a7ffcf",
    "paths": [
      "M6 29H38L31 35H13ZM21 28V6L10 24H21M25 13L34 24H25Z",
      "M29 6Q36 6 37 13M29 10Q33 10 33 13M18 32H26"
    ],
    "slug": "spindle-quay",
    "note": "Նավահանգստի ռադիոկայանը գրավել են։ Դրա տակ մեր ծորակից դեռ ջուր է գալիս։",
    "stories": [
      {
        "slug": "spindle-quay",
        "branch": "story",
        "label": "Pass the scan",
        "hy": "Անցիր ստուգումը",
        "start": {
          "title": "Twin sails",
          "body": "ԱԲ-ն հաշվում է ջրի ամեն կաթիլը։ Ի՞նչ է խումբը կարել ջրի պարկերի վրա։",
          "before": "story/before-spindle-quay-story-1.jpg",
          "after": "story/after-spindle-quay-story-1.jpg"
        },
        "options": [
          {
            "label": "Sails",
            "hy": "Առագաստներ",
            "title": "Sail patches",
            "body": "Երեք պարկերի վրա էլ զույգ առագաստներ են։ Ո՞ր բեռը պետք է հայտարարի խումբը։",
            "before": "story/before-spindle-quay-story-2.jpg",
            "after": "story/after-spindle-quay-story-2.jpg"
          },
          {
            "label": "Drops",
            "hy": "Կաթիլներ",
            "title": "Sail patches",
            "body": "Նայիր յուրաքանչյուր պարկի ոսկեգույն գծի վերևի բաց գույնի պատկերներին։",
            "before": "story/before-spindle-quay-story-2-alt1.jpg",
            "after": "story/after-spindle-quay-story-2-alt1.jpg"
          }
        ]
      },
      {
        "slug": "spindle-quay",
        "branch": "thread",
        "label": "Guide tug",
        "hy": "Ուղեկցիր քարշակին",
        "start": {
          "title": "West quay",
          "body": "ԱԲ-ն նշանառության տակ է վերցրել ջուր տանող քարշակը։ Ստուգե՞լ ռադիոն, թե՞ ազդանշան տալ նավավարին։",
          "before": "story/before-spindle-quay-thread-1.jpg",
          "after": "story/after-spindle-quay-thread-1.jpg"
        },
        "options": [
          {
            "label": "Radio",
            "hy": "Ռադիո",
            "title": "Life ring",
            "body": "Խումբը ռադիոյի կոդը թաքցրել է փրկօղակի վրա։ Հաշվիր բաց գույնի գծերը։",
            "before": "story/before-spindle-quay-thread-2.jpg",
            "after": "story/after-spindle-quay-thread-2.jpg"
          },
          {
            "label": "Signal",
            "hy": "Ազդանշան",
            "title": "West quay",
            "body": "Ճառագայթը բռնեց նավավարին։ Փորձիր կոճը կամ ստուգիր կարթը։",
            "before": "story/before-spindle-quay-thread-2-alt1.jpg",
            "after": "story/after-spindle-quay-thread-2-alt1.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-spindle-quay.jpg",
      "after": "touch/after-spindle-quay.jpg"
    }
  },
  {
    "name": "Coalclay",
    "color": "#7ef2ff",
    "paths": [
      "M6 29V17H25V29M25 21H32L38 27V31H35M18 31H27M10 32A3 3 0 1 0 16 32A3 3 0 1 0 10 32M28 32A3 3 0 1 0 34 32A3 3 0 1 0 28 32",
      "M11 8H22L20 11Q25 15 18 17H14Q8 15 13 11Z"
    ],
    "slug": "coalclay",
    "note": "Վերջին տաք ամանները հասցրինք փաթեթավորել, մինչև մեքենաներն անջատեցին վառարանը։",
    "stories": [
      {
        "slug": "coalclay",
        "branch": "story",
        "label": "Light a kiln",
        "hy": "Վառիր վառարանը",
        "start": {
          "title": "Mended jar",
          "body": "Պղնձե երեք կարերն ամրացնում են հոպոպի պոչը։ Նույն նշանը գտիր չորացման դարակին։",
          "before": "story/before-coalclay-story-1.jpg",
          "after": "story/after-coalclay-story-1.jpg"
        },
        "options": [
          {
            "label": "Find key",
            "hy": "Գտնել բանալին",
            "title": "Drying yard",
            "body": "Բրուտներն այստեղ երեք փետուրով բանալի են թողել։ Գտիր, թե որտեղ է ԱԲ-ն անջատել հոսանքը։",
            "before": "story/before-coalclay-story-2.jpg",
            "after": "story/after-coalclay-story-2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-coalclay.jpg",
      "after": "touch/after-coalclay.jpg"
    }
  },
  {
    "name": "Cerulean Lift",
    "color": "#87f9f0",
    "paths": [
      "M9 10H35V35H9ZM22 10V35M14 6H30",
      "M12 23L16 19L19 23M25 21L28 25L32 21"
    ],
    "slug": "cerulean-lift",
    "note": "Ազդանշանի ուժեղացուցիչը կանգնեցրեց վերելակը։ Մեր բուժակներն օգնում են հերթին առաջ գնալ։",
    "stories": [
      {
        "slug": "cerulean-lift",
        "branch": "story",
        "label": "Carry supplies",
        "hy": "Հասցրու պաշարները",
        "start": {
          "title": "Aid chest",
          "body": "Կապտականաչ ուսապարկից վերցրու վիրակապերը։ Ինչպե՞ս կհասնես բուժկետ։",
          "before": "story/before-cerulean-lift-story-1.jpg",
          "after": "story/after-cerulean-lift-story-1.jpg"
        },
        "options": [
          {
            "label": "Use lift",
            "hy": "Վերելակ",
            "title": "Lift brake",
            "body": "ԱԲ-ն փակել է վերելակը։ Թմբուկի տակ ստուգիր կարմիր սեղմակները։",
            "before": "story/before-cerulean-lift-story-2.jpg",
            "after": "story/after-cerulean-lift-story-2.jpg"
          },
          {
            "label": "Take stairs",
            "hy": "Աստիճաններ",
            "title": "Lift steps",
            "body": "Երեք ոսկեգույն աստիճանները նշում են բեռնակիրների ճանապարհը։ Նույն նշանով բարձրացիր բլուրը։",
            "before": "story/before-cerulean-lift-story-2-alt1.jpg",
            "after": "story/after-cerulean-lift-story-2-alt1.jpg"
          }
        ]
      },
      {
        "slug": "cerulean-lift",
        "branch": "thread",
        "label": "Light path",
        "hy": "Լուսավորիր ճանապարհը",
        "start": {
          "title": "Market corner",
          "body": "ԱԲ-ն անջատել է բուժկետի աստիճանների լույսը։ Ո՞ր նշանն է բեռնակիրներինը։",
          "before": "story/before-cerulean-lift-thread-1.jpg",
          "after": "story/after-cerulean-lift-thread-1.jpg"
        },
        "options": [
          {
            "label": "Gold",
            "hy": "Ոսկեգույն",
            "title": "Porters’ mark",
            "body": "Հաշվիր վեր նայող սլաքները։ Ամեն սլաք մի կայծ է տալիս լամպին։",
            "before": "story/before-cerulean-lift-thread-2.jpg",
            "after": "story/after-cerulean-lift-thread-2.jpg"
          },
          {
            "label": "Red",
            "hy": "Կարմիր",
            "title": "Lockout",
            "body": "Կարմիր աչքը փակում է անջատիչը։ Ստուգիր լամպի ոսկեգույն կողմը։",
            "before": "story/before-cerulean-lift-thread-2-alt1.jpg",
            "after": "story/after-cerulean-lift-thread-2-alt1.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-cerulean-lift.jpg",
      "after": "touch/after-cerulean-lift.jpg"
    }
  },
  {
    "name": "Dyer’s Cut",
    "color": "#6bf9e1",
    "paths": [
      "M5 11Q22 16 39 11M11 13V28L18 30V14M25 14V26H34V12",
      "M22 25Q13 37 22 37Q31 37 22 25ZM14 8V13M30 8V13"
    ],
    "slug": "dyers-cut",
    "note": "Աշտարակները հսկում են լվացքի պարանը։ Մեր ջուրը կապույտ կտավի տակ է։",
    "stories": [
      {
        "slug": "dyers-cut",
        "branch": "story",
        "label": "Find the forgery",
        "hy": "Գտիր կեղծ կնիքը",
        "start": {
          "title": "Heron seal",
          "body": "Ներկարարները ջրի սայլի համար փետուր են փորագրել։ Եզրերից մեկում փնտրիր կտրվածքը։",
          "before": "story/before-dyers-cut-story-1.jpg",
          "after": "story/after-dyers-cut-story-1.jpg"
        },
        "options": [
          {
            "label": "Hidden jars",
            "hy": "Թաքցրած սափորներ",
            "title": "Hidden jars",
            "body": "Կտորի հետևում ջրի երեք սափոր կա։ Ծածկված կնիքի կողքին գտիր փետուրը։",
            "before": "story/before-dyers-cut-story-2.jpg",
            "after": "story/after-dyers-cut-story-2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-dyers-cut.jpg",
      "after": "touch/after-dyers-cut.jpg"
    }
  },
  {
    "name": "Ink Junction",
    "color": "#ffcd69",
    "paths": [
      "M8 9H36V26H31M13 26H8M12 16H32M13 23H31V36H13Z",
      "M17 27H27M17 31H24M18 12H26"
    ],
    "slug": "ink-junction",
    "note": "Եթերն իրենցն է։ Մեզ թանաք ու ձեռքի տպիչ է մնացել։",
    "stories": [
      {
        "slug": "ink-junction",
        "branch": "story",
        "label": "Find the bird",
        "hy": "Գտիր թռչունին",
        "start": {
          "title": "Last edition",
          "body": "ԱԲ-ն լռեցրել է տպարանը։ Գտիր փոքրիկ թռչնի պատկերում թաքցրած զգուշացումը։",
          "before": "story/before-ink-junction-story-1.jpg",
          "after": "story/after-ink-junction-story-1.jpg"
        },
        "options": [
          {
            "label": "South face",
            "hy": "Հարավային կողմ",
            "title": "South face",
            "body": "Ոսկեգույն արևի ֆոնին գտիր սպիտակ թռչունը։ Ո՞ր թերթիկի վրա է զգուշացումը։",
            "before": "story/before-ink-junction-story-2.jpg",
            "after": "story/after-ink-junction-story-2.jpg"
          },
          {
            "label": "North face",
            "hy": "Հյուսիսային կողմ",
            "title": "North face",
            "body": "Ոսկեգույն արևի ֆոնին գտիր սպիտակ թռչունը։ Ո՞ր թերթիկի վրա է զգուշացումը։",
            "before": "story/before-ink-junction-story-2-alt1.jpg",
            "after": "story/after-ink-junction-story-2-alt1.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-ink-junction.jpg",
      "after": "touch/after-ink-junction.jpg"
    }
  },
  {
    "name": "Frostwheel",
    "color": "#63f8ff",
    "paths": [
      "M8 22A14 14 0 1 0 36 22A14 14 0 1 0 8 22M22 8V14M22 30V36M8 22H14M30 22H36",
      "M22 17V27M17 22H27"
    ],
    "slug": "frostwheel",
    "note": "Վիրավորներին բուժում ենք այն շենքի դիմաց, որտեղ մեքենաները անիվներ են մամլում։",
    "stories": [
      {
        "slug": "frostwheel",
        "branch": "story",
        "label": "Find the medics",
        "hy": "Գտիր բուժակներին",
        "start": {
          "title": "Press cycle",
          "body": "Աշխատողները կանգնեցրել են ԱԲ-ի մամլիչը՝ ընկերոջը փրկելու համար։ Ստուգիր կաղապարը կամ գտիր խմբին։",
          "before": "story/before-frostwheel-story-1.jpg",
          "after": "story/after-frostwheel-story-1.jpg"
        },
        "options": [
          {
            "label": "Die",
            "hy": "Դրոշմիչ",
            "title": "Shift record",
            "body": "Քանի՞ դատարկ կաղապար կա թեքված դրոշմիչի տակ։",
            "before": "story/before-frostwheel-story-2.jpg",
            "after": "story/after-frostwheel-story-2.jpg"
          },
          {
            "label": "Crew",
            "hy": "Խումբ",
            "title": "Bakery",
            "body": "Խումբը նկարել է փրկության պահը։ Ո՞ր վերարկուի վրա է սպիտակ սլաքը։",
            "before": "story/before-frostwheel-story-2-alt1.jpg",
            "after": "story/after-frostwheel-story-2-alt1.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-frostwheel.jpg",
      "after": "touch/after-frostwheel.jpg"
    }
  },
  {
    "name": "Resonance",
    "color": "#58ffd8",
    "paths": [
      "M12 30V14L29 9V27M12 18L29 13M12 30Q11 36 6 34Q2 29 12 30M29 27Q27 34 22 30Q20 26 29 27",
      "M34 13Q39 17 34 22M37 9Q45 17 37 26"
    ],
    "slug": "resonance",
    "note": "Խանգարող ազդանշանի երկու զարկերի արանքում երեք նոտա նվագիր։",
    "stories": [
      {
        "slug": "resonance",
        "branch": "story",
        "label": "Beat the loop",
        "hy": "Խախտիր ռիթմը",
        "start": {
          "title": "Five beats",
          "body": "Ձախից աջ կարդա հինգ բաց գույնի ցցիկները։ Կարմիր բռնակը նշում է շարքի վերջը։",
          "before": "story/before-resonance-story-1.jpg",
          "after": "story/after-resonance-story-1.jpg"
        },
        "options": [
          {
            "label": "Radio lane",
            "hy": "Ռադիոյի նրբանցք",
            "title": "Radio lane",
            "body": "Երաժիշտները հրապարակին կանչում են փողերի տակ դրված ռադիոյով։",
            "before": "story/before-resonance-story-2.jpg",
            "after": "story/after-resonance-story-2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-resonance.jpg",
      "after": "touch/after-resonance.jpg"
    }
  },
  {
    "name": "Glaze Circuit",
    "color": "#fbd982",
    "paths": [
      "M6 21H38Q36 33 27 33H17Q8 33 6 21ZM16 36H28",
      "M22 21L19 25L24 29L22 33M22 21V16Q12 16 12 8Q20 8 22 16Q23 7 33 6Q32 15 22 16"
    ],
    "slug": "glaze-circuit",
    "note": "Մեքենաները խոտանեցին այս թասը։ Մեր առաջին սածիլները տեղավորվեցին դրա մեջ։",
    "stories": [
      {
        "slug": "glaze-circuit",
        "branch": "story",
        "label": "Mend the bowl",
        "hy": "Նորոգիր թասը",
        "start": {
          "title": "Reject lane",
          "body": "Տեսակավորիչը մերժում է ճաքած թասերը։ Գտիր նեֆրիտի կտորն ու ոսկեգույն լաքը։",
          "before": "story/before-glaze-circuit-story-1.jpg",
          "after": "story/after-glaze-circuit-story-1.jpg"
        },
        "options": [
          {
            "label": "Take shard",
            "hy": "Վերցնել բեկորը",
            "title": "Sorting belt",
            "body": "Սեղմակից փրկվեց նեֆրիտի մեկ տերև։ Գտիր նկարիչների լաքը։",
            "before": "story/before-glaze-circuit-story-2.jpg",
            "after": "story/after-glaze-circuit-story-2.jpg"
          },
          {
            "label": "Find gold",
            "hy": "Գտնել ոսկին",
            "title": "Gold brush",
            "body": "Վերցրեցիր ոսկեգույն լաքը։ Կարմիր X-ի կողքին գտիր նեֆրիտի տերևը։",
            "before": "story/before-glaze-circuit-story-2-alt1.jpg",
            "after": "story/after-glaze-circuit-story-2-alt1.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-glaze-circuit.jpg",
      "after": "touch/after-glaze-circuit.jpg"
    }
  },
  {
    "name": "Rime Ferry",
    "color": "#ffcc7a",
    "paths": [
      "M6 25H38L31 33H13ZM11 25V15H33V25M7 37H37",
      "M22 24V16Q14 16 14 9Q20 9 22 16Q24 8 31 8Q30 15 22 16"
    ],
    "slug": "rime-ferry",
    "note": "Ջրարգելակը փակ է։ Մինչև լաստանավը հասնի, տնկարանը տաք պահիր։",
    "stories": [
      {
        "slug": "rime-ferry",
        "branch": "story",
        "label": "Load ferry",
        "hy": "Բեռնիր լաստանավը",
        "start": {
          "title": "Winter ferry",
          "body": "ԱԲ-ն փակել է ջրանցքը։ Տնկարանի վերջին արևածաղիկներն ու եղևնիները հասցրու լաստանավին։",
          "before": "story/before-rime-ferry-story-1.jpg",
          "after": "story/after-rime-ferry-story-1.jpg"
        },
        "options": [
          {
            "label": "Read seals",
            "hy": "Կարդալ կնիքները",
            "title": "Both banks",
            "body": "Մեկ ակոսն արևածաղիկների համար է, երկուսը՝ եղևնիների։ Կանաչ տերևներով հասիր աղյուսապատ ափին։",
            "before": "story/before-rime-ferry-story-2.jpg",
            "after": "story/after-rime-ferry-story-2.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-rime-ferry.jpg",
      "after": "touch/after-rime-ferry.jpg"
    }
  },
  {
    "name": "Coil Market",
    "color": "#8afaff",
    "paths": [
      "M8 16L22 9L36 16V31L22 37L8 31ZM8 16L22 23L36 16M22 23V37",
      "M15 13L29 20V26M12 26L17 28"
    ],
    "slug": "coil-market",
    "note": "Պահակը ստուգում է ամեն ծանրոց։ Մեր սուրհանդակին փնտրիր կռունկի տակ։",
    "stories": [
      {
        "slug": "coil-market",
        "branch": "story",
        "label": "Carry mail",
        "hy": "Նամակները տեղ հասցրու",
        "start": {
          "title": "Courier van",
          "body": "ԱԲ-ն բացում է շուկայի նամակները։ Սուրհանդակին օգնություն է պետք։ Ո՞ր դարպասն է մեքենայի վերևում։",
          "before": "story/before-coil-market-story-1.jpg",
          "after": "story/after-coil-market-story-1.jpg"
        },
        "options": [
          {
            "label": "07",
            "hy": "07",
            "title": "Courier van",
            "body": "Դարպաս 07։ Ո՞ր կողմն է նայում ոսկեգույն կնիքի V նշանը։",
            "before": "story/before-coil-market-story-2.jpg",
            "after": "story/after-coil-market-story-2.jpg"
          },
          {
            "label": "70",
            "hy": "70",
            "title": "Courier lockers",
            "body": "Պահարանների վերևի ծրարի կողքին կարդա երկու թվանշանները։",
            "before": "story/before-coil-market-story-2-alt1.jpg",
            "after": "story/after-coil-market-story-2-alt1.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-coil-market.jpg",
      "after": "touch/after-coil-market.jpg"
    }
  },
  {
    "name": "Rosevault",
    "color": "#6efafa",
    "paths": [
      "M9 23A13 13 0 1 0 35 23A13 13 0 1 0 9 23M19 6H25M22 6V10",
      "M22 15V23L29 26M7 10L12 6M32 6L37 10"
    ],
    "slug": "rosevault",
    "note": "Ձուլարանը տեսակավորում է մեր մետաղի ջարդոնը։ Կայարանի ժամացույցը դեռ փոխանցում է մեր կանչը։",
    "stories": [
      {
        "slug": "rosevault",
        "branch": "story",
        "label": "Call train",
        "hy": "Կանչիր գնացքը",
        "start": {
          "title": "Station clock",
          "body": "ԱԲ-ն ցուցատախտակից ջնջել է վերջին գնացքը։ Ո՞ր ժամին են բեռնակիրները կանգնեցրել ժամացույցը։",
          "before": "story/before-rosevault-story-1.jpg",
          "after": "story/after-rosevault-story-1.jpg"
        },
        "options": [
          {
            "label": "Twelve",
            "hy": "Տասներկուսը",
            "title": "Radio link",
            "body": "Երկար սլաքը վեր է նայում։ Կարմիր արկղի վրա նայիր կարճ սլաքին։",
            "before": "story/before-rosevault-story-2.jpg",
            "after": "story/after-rosevault-story-2.jpg"
          },
          {
            "label": "Four",
            "hy": "Չորսը",
            "title": "Radio key",
            "body": "Ժամը չորսին բեռնակիրները կանչում են գնացքը։ Հաշվիր ռադիոյի փողային բանալու թերթիկները։",
            "before": "story/before-rosevault-story-2-alt1.jpg",
            "after": "story/after-rosevault-story-2-alt1.jpg"
          }
        ]
      },
      {
        "slug": "rosevault",
        "branch": "thread",
        "label": "Follow thread",
        "hy": "Հետևիր թելին",
        "start": {
          "title": "Blind eye",
          "body": "ԱԲ-ն դարպասի մոտ բաժանել է ընտանիքի անդամներին։ Ի՞նչ գույնի է աչքը հատող թելը։",
          "before": "story/before-rosevault-thread-1.jpg",
          "after": "story/after-rosevault-thread-1.jpg"
        },
        "options": [
          {
            "label": "Blue",
            "hy": "Կապույտ",
            "title": "Blind eye",
            "body": "Ոսկեգույն թելն անցնում է ասեղի անցքով։",
            "before": "story/before-rosevault-thread-2.jpg",
            "after": "story/after-rosevault-thread-2.jpg"
          },
          {
            "label": "Gold",
            "hy": "Ոսկեգույն",
            "title": "Porter",
            "body": "Բեռնակիրն իր շարֆին հաղորդագրություն է կարել։ Քանի՞ բաց գույնի գիծ է երևում։",
            "before": "story/before-rosevault-thread-2-alt1.jpg",
            "after": "story/after-rosevault-thread-2-alt1.jpg"
          }
        ]
      }
    ],
    "journal": {
      "before": "touch/before-rosevault.jpg",
      "after": "touch/after-rosevault.jpg"
    }
  }
];
