import { sectors } from "./assets/sector-profiles.js";

// Small enamel signs for the public entrance. Each pairs a crew tool with
// a local obstacle. The two paths are the outline and its coloured detail.
const signs = {
  depot: [
    "We can run one more tram before the press takes the rails.",
    "M11 26V12Q11 8 15 8H29Q33 8 33 12V26L30 31H14ZM11 21H33M16 31L12 36M28 31L32 36M22 8V4",
    "M16 13H28V18H16ZM16 26H18M26 26H28"
  ],
  observatory: [
    "Send the rescue call between sweeps of the glass eye.",
    "M9 16L28 35Q9 36 9 16ZM19 26L29 16M27 14L31 18M16 32L12 37M9 37H24",
    "M23 11Q32 10 34 21M23 5Q38 5 40 21"
  ],
  harbor: [
    "The machines took the batteries. Our tug still has fresh water.",
    "M5 24H39L33 32H12ZM11 24V16H28L33 24M16 16V10H22V16M9 37Q14 34 20 37T34 37",
    "M16 20H19M23 20H26M32 6Q26 14 32 14Q38 14 32 6Z"
  ],
  "kiln-arcade": [
    "The furnaces cast steel limbs. We have one crate of splints.",
    "M8 14H36V34H8ZM17 14V9H27V14M8 18H36",
    "M19 21H25V24H29V29H25V32H19V29H15V24H19Z"
  ],
  "rain-gardens": [
    "Hide the seedlings under canvas when the scanner turns.",
    "M7 29L19 13H25L37 29M10 33H34M22 14V6M16 6H28",
    "M22 34V28Q10 27 14 21Q21 21 22 28Q25 20 31 22Q30 28 22 28"
  ],
  "salt-archive": [
    "Listen for our old transmitter under the battery hum.",
    "M7 15H37V34H7ZM12 15L27 5M12 21H22M12 25H22M12 29H22",
    "M27 25A3 3 0 1 0 33 25A3 3 0 1 0 27 25M30 25L34 21"
  ],
  "tideglass-works": [
    "Keep the float crew supplied while the machines strip the gates.",
    "M13 35H30M17 35V13H26V35M10 9H26L34 14M17 19H8V23",
    "M8 26Q2 34 8 34Q14 34 8 26ZM21 17H22M21 22H22"
  ],
  "reedline-conservatory": [
    "The hall went dark. We carried the last cuttings out in jars.",
    "M9 34V19Q9 8 22 7Q35 8 35 19V34M6 35H38M19 7V4H25V7",
    "M22 33V18M22 23Q22 13 30 14Q30 23 22 23M22 28Q13 28 14 20Q22 20 22 28"
  ],
  "opal-viaduct": [
    "Stay below the sentry. Our survey van marks the safe pier.",
    "M5 14H39M5 18H39M9 18V35M35 18V35M12 27Q22 12 32 27",
    "M16 35V29H24L28 32V35ZM18 37H19M25 37H26"
  ],
  "cinder-library": [
    "The relay jams our calls. Pass the next message inside a book.",
    "M22 34Q15 29 7 31V13Q16 11 22 16Q28 11 37 13V31Q29 29 22 34ZM22 16V34",
    "M12 19L19 21M12 24L19 26M26 21L32 19M26 26L32 24M22 10V5"
  ],
  "saffron-tideworks": [
    "The charger has the crane. Take the first aid kit to the dock.",
    "M6 8H36L29 15H6M10 15V36M16 15V36M6 36H20M30 15V20M24 21H36V34H24Z",
    "M27 27H33M30 24V30M13 11H17M22 11H26"
  ],
  "cloudbell-conservatory": [
    "We ration every drop since the relay took over the rain.",
    "M7 22Q3 13 13 13Q19 2 28 12Q39 11 37 22ZM13 27V30M31 27V30",
    "M22 25Q12 37 22 38Q32 37 22 25Z"
  ],
  "kestrel-cableway": [
    "Find the stranded car by our beacon before the lookout swings back.",
    "M4 16L40 6M22 11V18M12 18H32L35 31L31 35H13L9 31ZM11 28H33M22 19V28",
    "M15 23H18M26 23H29M19 31H25"
  ],
  "cape-town": [
    "Our tap still runs beneath the captured dock radio.",
    "M6 29H38L31 35H13ZM21 28V6L10 24H21M25 13L34 24H25Z",
    "M29 6Q36 6 37 13M29 10Q33 10 33 13M18 32H26"
  ],
  gyumri: [
    "We packed the last warm pots before the machines cut kiln power.",
    "M6 29V17H25V29M25 21H32L38 27V31H35M18 31H27M10 32A3 3 0 1 0 16 32A3 3 0 1 0 10 32M28 32A3 3 0 1 0 34 32A3 3 0 1 0 28 32",
    "M11 8H22L20 11Q25 15 18 17H14Q8 15 13 11Z"
  ],
  lisbon: [
    "The repeater froze the lift. Our medics have the queue moving.",
    "M9 10H35V35H9ZM22 10V35M14 6H30",
    "M12 23L16 19L19 23M25 21L28 25L32 21"
  ],
  marrakesh: [
    "The towers scan the wash line. Our water is under the indigo.",
    "M5 11Q22 16 39 11M11 13V28L18 30V14M25 14V26H34V12",
    "M22 25Q13 37 22 37Q31 37 22 25ZM14 8V13M30 8V13"
  ],
  melbourne: [
    "They control the broadcast. We still have ink and a hand press.",
    "M8 9H36V26H31M13 26H8M12 16H32M13 23H31V36H13Z",
    "M17 27H27M17 31H24M18 12H26"
  ],
  montreal: [
    "We mend the injured across from the machine wheel press.",
    "M8 22A14 14 0 1 0 36 22A14 14 0 1 0 8 22M22 8V14M22 30V36M8 22H14M30 22H36",
    "M22 17V27M17 22H27"
  ],
  "rio-de-janeiro": [
    "Play three notes between the pulses of the jamming tone.",
    "M12 30V14L29 9V27M12 18L29 13M12 30Q11 36 6 34Q2 29 12 30M29 27Q27 34 22 30Q20 26 29 27",
    "M34 13Q39 17 34 22M37 9Q45 17 37 26"
  ],
  seoul: [
    "The machines rejected this bowl. Our first seedlings fit inside.",
    "M6 21H38Q36 33 27 33H17Q8 33 6 21ZM16 36H28",
    "M22 21L19 25L24 29L22 33M22 21V16Q12 16 12 8Q20 8 22 16Q23 7 33 6Q32 15 22 16"
  ],
  stockholm: [
    "The sluice is locked. Keep the nursery warm until the ferry comes.",
    "M6 25H38L31 33H13ZM11 25V15H33V25M7 37H37",
    "M22 24V16Q14 16 14 9Q20 9 22 16Q24 8 31 8Q30 15 22 16"
  ],
  tokyo: [
    "The sentry checks every parcel. Look for our courier under the crane.",
    "M8 16L22 9L36 16V31L22 37L8 31ZM8 16L22 23L36 16M22 23V37",
    "M15 13L29 20V26M12 26L17 28"
  ],
  yerevan: [
    "The foundry sorts our scrap. A station clock still sends our call.",
    "M9 23A13 13 0 1 0 35 23A13 13 0 1 0 9 23M19 6H25M22 6V10",
    "M22 15V23L29 26M7 10L12 6M32 6L37 10"
  ]
};

export function showSectorBrief(world){
  const sign=signs[world], profile=sectors[world];
  if(!sign || !profile)return;
  const [line,outline,detail]=sign;
  const brief=document.getElementById("inspect-brief");
  brief.style.setProperty("--signal",profile.glow);
  brief.querySelector("strong").textContent=profile.name;
  brief.querySelector("span").textContent=line;
  brief.querySelector(".sign-outline").setAttribute("d",outline);
  brief.querySelector(".sign-detail").setAttribute("d",detail);
}
