import { sectors } from "./assets/sector-profiles.js";

// Pocket prints made by each crew. Coordinates use a 120 by 76 print block.
// The three cutouts hold the silhouette, the exposed paper and the second ink.
const prints = {
  "cloudbell-conservatory": [
    "Growers", "The relay locked the glass roof. We can still feel the heat through our gloves.",
    "M14 63V46A43 35 0 0 1 100 46V63H14M50 13V6H64V13",
    "M18 44Q20 21 49 16Q32 26 31 44ZM35 44Q36 23 54 15V44ZM59 44V15Q77 23 78 44ZM82 44Q82 27 66 16Q93 22 96 44Z",
    "M19 48H31V56H19ZM35 48H48V56H35ZM65 48H78V56H65ZM82 48H95V56H82ZM52 48H61V63H52Z"
  ],
  depot: [
    "Drivers", "When the patrol closes the line, our last tram runs with its lights down.",
    "M16 59V26L22 21H76L91 30V57L73 64H23ZM36 21L47 8L61 20H55L47 13L41 21ZM26 61H33L14 76H4ZM65 61H71L80 76H70Z",
    "M22 28H34V40H22ZM38 28H50V40H38ZM54 28H68V40H54ZM74 28L86 33V43L74 40Z",
    "M16 44H70L91 47V52L70 49H16ZM25 52H32V57H25ZM55 52H62V57H55Z"
  ],
  observatory: [
    "Hill post", "The scanner reads the whole valley. We pass letters in the seconds it turns away.",
    "M13 21L80 51Q28 69 13 21ZM38 49H48L60 66H27ZM25 63H65V68H25ZM42 37L71 11L74 14L48 41ZM64 10L69 5L81 18L76 23Z",
    "M19 28L69 50Q36 54 19 28ZM40 60L44 54L48 60Z",
    "M82 11Q93 14 94 26L90 26Q89 18 82 15ZM82 4Q100 7 101 26H98Q96 10 82 7Z"
  ],
  harbor: [
    "Tug crew", "The AI stripped the cells. We saved one tank of clean water for the quay.",
    "M7 45H110L94 61H20ZM23 46V34H74L86 45ZM37 34V23H70V34ZM45 23V11H54V23ZM76 44V16H79V44Z",
    "M42 26H51V32H42ZM55 26H65V32H55ZM27 37H69V41H27ZM79 16L98 21L79 26Z",
    "M11 49H105L101 53H14ZM8 65H62V68H8ZM73 63H108V66H73ZM24 71H92V73H24Z"
  ],
  "kiln-arcade": [
    "Night shift", "The furnace feeds the AI assembly line. Our clinic waits for a single splint.",
    "M8 63V33L22 22V33L42 22V34L56 25V63ZM15 27L17 9H23L25 26ZM35 29L37 5H43L45 29ZM59 61V33H103V61ZM69 34V26H93V34H88V30H74V34Z",
    "M14 40H21V49H14ZM26 40H33V49H26ZM38 40H45V49H38ZM77 37H85V44H93V51H85V58H77V51H69V44H77Z",
    "M17 12H23V16H17ZM37 9H43V13H37ZM58 33H104V37H58Z"
  ],
  "rain-gardens": [
    "Seed bank", "We count the survey sweeps by the shadows they cast on the canvas.",
    "M8 63L36 24H69L108 63ZM39 27Q16 24 21 6Q41 7 39 27ZM40 25Q40 8 62 10Q59 29 40 25Z",
    "M17 59L37 31L55 59H48L37 42L24 59ZM44 29H68L96 57H64Z",
    "M48 32H54L73 56H67ZM61 32H67L91 56H84ZM29 61L37 48L43 61Z"
  ],
  "salt-archive": [
    "Surveyors", "A well has vanished from the AI survey. We still have the original paper.",
    "M18 65V35H26V65ZM78 65V35H86V65ZM7 36L51 9L98 36ZM23 50H80V65H23ZM49 32H53V49H49ZM41 43H61L58 57H44Z",
    "M24 31L51 15L80 31H72L51 21L33 31ZM45 46H57L55 51H47Z",
    "M29 55H40V58H29ZM61 55H75V58H61ZM31 61H52V64H31ZM57 61H70V64H57Z"
  ],
  "tideglass-works": [
    "Lock crew", "The machine took the gate motors. The old wheel still moves by hand.",
    "M8 65V17H20V65ZM87 65V17H99V65ZM6 17H102V24H6ZM53 21A23 23 0 1 0 53 67A23 23 0 1 0 53 21",
    "M51 27V40L39 34Q43 28 51 27ZM56 27Q64 28 67 35L56 41ZM69 39Q73 44 69 51L58 44ZM67 54Q63 60 56 61V48ZM51 61Q43 60 39 54L51 48ZM37 50Q33 44 37 38L48 44Z",
    "M7 14H101V18H7ZM5 54H26V57H5ZM79 55H113V58H79ZM48 42H57V47H48Z"
  ],
  "reedline-conservatory": [
    "Nursery", "The sorter flagged our moths as pests. The night flowers need them.",
    "M57 56Q9 70 13 32L6 11Q39 8 56 34L58 25L50 13L54 11L61 23L69 10L73 12L64 27L65 34Q86 7 114 12L105 35Q110 65 65 56L61 67Z",
    "M18 19Q39 20 51 38Q30 37 18 19ZM72 38Q83 19 103 19Q91 37 72 38Z",
    "M25 44Q32 33 44 46Q37 58 25 44ZM77 46Q86 34 96 44Q87 58 77 46ZM59 34H63V55H59Z"
  ],
  "opal-viaduct": [
    "Bridge watch", "The AI cleared a broken span. We left a signal for the stranded families.",
    "M0 43H120V51H0ZM6 50H16V65H6ZM48 50H58V65H48ZM97 50H107V65H97ZM12 43V32L16 29H41L46 33V43ZM66 19L85 5L100 20L80 37ZM80 35L73 40L77 44H72L69 39L79 32Z",
    "M17 32H26V38H17ZM29 32H37V38H29ZM71 19L83 10L81 20ZM84 22H94L83 32Z",
    "M0 45H120V48H0ZM85 11L96 19H84ZM72 22H80L79 31Z"
  ],
  "cinder-library": [
    "Binders", "Our radio hours change every week. The relay never thinks to read the margins.",
    "M9 24L54 33L59 38L66 33L111 24V61L67 66L62 70H54L49 66L9 61ZM19 23V13L52 22L59 30L68 21L101 13V24L63 32L59 36L52 31Z",
    "M15 31L51 38L56 42V62L48 58L15 55ZM64 42L69 38L105 31V55L71 58L64 62Z",
    "M21 37L48 42V45L21 40ZM21 45L47 49V52L21 48ZM72 42L98 37V40L72 45ZM72 50L90 46V49L72 53Z"
  ],
  "saffron-tideworks": [
    "Medics", "The patrol reads every cargo tag. Our case has to reach the clinic before dusk.",
    "M14 65L23 27H51L59 65ZM17 27V22H56V27ZM22 23V13L36 3L50 13V23ZM63 46H103V64H63ZM73 46V40H93V46H89V43H77V46Z",
    "M28 14H44V22H28ZM26 33H49L51 40H24ZM21 51H54V57H20ZM51 15L114 5V29L51 21Z",
    "M81 48H86V52H91V57H86V62H81V57H76V52H81Z"
  ],
  "kestrel-cableway": [
    "Rescue team", "The lookout tracks the cable. Our spotters watch for a hand at the window.",
    "M0 23L120 1V5L0 27ZM46 17L64 13L66 19L59 21V29H80L88 40V59L81 65H34L27 58V40L35 29H53V22L47 23Z",
    "M35 36H52V49H32V41ZM59 36H77L83 42V49H59Z",
    "M31 53H84V57H31ZM48 15L66 12V16L48 19Z"
  ],
  "cape-town": [
    "Sailmakers", "The dock relay counts our barrels. A sail can carry a message past it.",
    "M7 53H110L93 65H23ZM53 7H57V55H53ZM49 12V49H11ZM62 13Q90 24 105 49H62Z",
    "M45 24V44H25ZM67 22Q89 34 95 44H67Z",
    "M14 56H101L96 60H20ZM6 69H49V71H6ZM65 68H98V70H65ZM32 45L45 30V36L38 45Z"
  ],
  gyumri: [
    "Potters", "The kiln went cold when the machines took the power. We saved the unfired clay.",
    "M37 9H82V16H74V24C86 29 94 38 88 50L78 65H41L31 51C24 37 35 28 45 24V16H37Z",
    "M42 11H77V14H42ZM49 25H70L81 34H39ZM36 49H83L78 57H41Z",
    "M60 26L55 36L63 41L57 50L64 62H59L52 50L58 42L50 37L55 26ZM41 39L48 43L41 47L35 43ZM76 39L83 43L76 47L69 43Z"
  ],
  lisbon: [
    "Porters", "The cable controls answer to the relay. The clinic still needs a lift.",
    "M0 67L120 21V28L0 74ZM29 55V29L72 12L91 19V35L48 55ZM48 23L55 10L70 14Z",
    "M34 33L43 29V41L34 45ZM48 27L57 24V36L48 39ZM62 22L71 18V30L62 34ZM76 18L87 22V30L76 27Z",
    "M30 49L74 32L89 34L47 51ZM6 71L115 29V32L6 74Z"
  ],
  marrakesh: [
    "Dyers", "The scanners can read a cart seal. They have yet to learn our knots.",
    "M9 12L58 19L110 10V14L101 16V58L78 64V20L68 22V56H43V21L34 20V62L13 56V16H9Z",
    "M23 25L32 39L23 51L15 37ZM55 25L66 37L55 50L45 37ZM89 24L99 35L89 51L80 39Z",
    "M23 33L27 39L23 44L19 38ZM55 31L60 37L55 43L50 37ZM89 32L94 37L89 43L85 38Z"
  ],
  melbourne: [
    "Printers", "The relay buried our warning. Every hand press in the lane has a copy.",
    "M7 57L39 39L23 29L12 8L50 19L64 32Q70 18 84 20L112 29L87 30Q80 48 62 52L44 66L49 52L15 68L29 54Z",
    "M23 16L48 24L59 38L40 32ZM72 26L78 23L82 27L76 30Z",
    "M42 42L76 35L59 46L26 59ZM70 18L83 13L80 18Z"
  ],
  montreal: [
    "Couriers", "The wheel press is stamping out metal legs. We ride supplies past the line by night.",
    "M10 45A18 18 0 1 0 46 45A18 18 0 1 0 10 45M70 45A18 18 0 1 0 106 45A18 18 0 1 0 70 45M25 43L44 17H50L31 46ZM40 14H57V19H40ZM67 11H80L93 51H88L76 16H67Z",
    "M15 45A13 13 0 1 0 41 45A13 13 0 1 0 15 45M75 45A13 13 0 1 0 101 45A13 13 0 1 0 75 45",
    "M25 47L43 21H79L56 48ZM34 43H54L70 26H46ZM42 19H47L58 48H53ZM76 19H81L91 46H86Z"
  ],
  "rio-de-janeiro": [
    "Musicians", "The relay plays the same bar on every street. Listen for someone playing back.",
    "M8 26H33V64H8ZM86 26H111V64H86ZM52 16L78 9V42Q66 54 63 44Q61 38 73 37V22L57 26V51Q46 62 41 53Q39 46 52 45Z",
    "M14 48A7 7 0 1 0 28 48A7 7 0 1 0 14 48M91 48A7 7 0 1 0 105 48A7 7 0 1 0 91 48",
    "M15 31H26V35H15ZM92 31H104V35H92ZM39 64V59H43V64ZM47 64V57H51V64ZM55 64V54H59V64ZM63 64V57H67V64ZM71 64V59H75V64Z"
  ],
  seoul: [
    "Glazers", "A cracked bowl goes down the reject belt. We keep the shards for the nursery.",
    "M9 29H108Q102 55 72 59V65H43V59Q16 54 9 29ZM22 25Q15 9 40 8Q43 22 22 25ZM76 24Q77 8 101 11Q100 25 76 24Z",
    "M16 33H101L98 39H19ZM46 57H70V60H46Z",
    "M52 29H59L53 39L66 46L58 57H51L59 47L47 41ZM66 45L81 35H87L69 49Z"
  ],
  stockholm: [
    "Ferry crew", "The AI held the lock shut overnight. We wrapped the nursery pots in wool.",
    "M4 48H114L99 63H17ZM21 48V34H95V48ZM31 34V22H72V34ZM36 22V12H43V22ZM80 35V8H83V35Z",
    "M27 38H37V44H27ZM43 38H53V44H43ZM59 38H69V44H59ZM75 38H85V44H75ZM36 26H49V31H36ZM54 26H67V31H54Z",
    "M83 8L103 14L83 19ZM12 54H107L103 58H15ZM4 69L18 65L40 70ZM62 71L83 65L114 68L96 71Z"
  ],
  tokyo: [
    "Market post", "The sentry opens every parcel. We tuck letters into the folds of the wrapping.",
    "M13 29L56 10L101 27V52L58 68L13 53ZM0 13L24 5V9L0 17ZM97 7L120 16V20L97 11Z",
    "M20 29L56 15L93 27L58 41ZM19 34L54 45V61L19 49Z",
    "M33 20L42 17L84 33V54L77 57V35ZM37 55V38L76 18L84 21L44 41V58Z"
  ],
  yerevan: [
    "Station crew", "The AI wiped the board. We still set every watch by the station clock.",
    "M11 65V34L58 8L105 34V65H89V38L58 20L27 38V65ZM32 37A26 26 0 1 0 84 37A26 26 0 1 0 32 37",
    "M37 37A21 21 0 1 0 79 37A21 21 0 1 0 37 37",
    "M56 19H60V36L73 44L70 48L56 39ZM40 35H45V39H40ZM71 35H76V39H71ZM56 51H60V56H56Z"
  ]
};

function illustration(world) {
  const {sky, hazeColor, paint, glow} = sectors[world];
  const [, , silhouette, paper, accent] = prints[world];
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("viewBox", "0 0 120 76");
  svg.setAttribute("aria-hidden", "true");
  // Only local artwork and palette values enter the drawing.
  svg.innerHTML = `
    <defs>
      <linearGradient id="log-sky" x2="0" y2="1">
        <stop stop-color="${sky}"/><stop offset=".75" stop-color="${hazeColor}"/>
      </linearGradient>
    </defs>
    <path fill="url(#log-sky)" d="M0 0H120V76H0Z"/>
    <circle cx="95" cy="20" r="13" fill="#fff0bf"/>
    <path fill="#fff4cc" opacity=".68" d="M0 9H31L44 12H0ZM73 25H120V27H65ZM5 20H22V21H5Z"/>
    <path fill="${paint}" opacity=".64" d="M0 40L16 29L39 43L63 31L87 37L110 24L120 34V76H0Z"/>
    <path fill="${sky}" d="M0 53V45H8V40H15V49H30V45H45V52H76V44H93V48H104V35H110V49H120V76H0Z"/>
    <path fill="${hazeColor}" d="M0 57H120V76H0Z"/>
    <path fill="#122336" d="M0 64H120V76H0Z M0 60H34V61H0ZM91 59H120V61H91Z"/>
    <path fill="#122336" d="${silhouette}"/>
    <path fill="#fff2c9" d="${paper}"/>
    <path fill="${glow}" fill-rule="evenodd" d="${accent}"/>
    <path stroke="${hazeColor}" stroke-width="1.5" d="M4 68H19M35 68H53M82 68H114M17 72H38M65 72H83"/>
  `;
  return svg;
}

// Use the source step and branch, never the caption alone. Two readings can
// have the same label but move the needle to different levels.
function decisionAt(progress) {
  if (progress?.storyStep == null) return null;
  const branch = progress.atHall ? "hall" : progress.onTrail ? "trail" : "story";
  return branch + "/" + progress.storyStep;
}

export function markRecentChoice(button, progress, choice) {
  const here = decisionAt(progress);
  const entries = progress?.log;
  const last = here && choice && entries?.findLast(entry =>
    entry.from === here && entry.action === choice.label && entry.to === choice.step);
  if (!last) {
    delete button.dataset.tried;
    button.removeAttribute("title");
    button.removeAttribute("aria-description");
    return;
  }
  const stop = last === entries.at(-1) ? progress.departure.destination.name : last.title;
  const note = "Tried here on choice " + last.number + " → " + stop;
  button.dataset.tried = last.number;
  button.title = note;
  button.setAttribute("aria-description", note);
}

// The route belongs to this visit, like the camera. Keep six decisions, even on long retries.
export function nextLog(progress, choice, destination) {
  const entries = progress?.log ?? [];
  // A timed arrival can replace the original stop before the next choice.
  const recent = entries.slice(-5);
  if (recent.length) recent[recent.length - 1] = {...recent.at(-1), title: progress.departure.destination.name};
  return [...recent, {
    number: (entries.at(-1)?.number ?? 0) + 1,
    from: decisionAt(progress),
    to: choice.step,
    action: choice.label ?? destination.name,
    title: destination.name
  }];
}

export function connectCrewLog(panel, filter, toggle) {
  const header = panel.querySelector(".journal-header");
  const instruction = panel.querySelector("#journal-instruction");
  const log = document.createElement("section");
  log.id = "crew-log";
  log.setAttribute("aria-label", "Crew log");
  log.hidden = true;
  header.after(log);
  let sector, visit;

  function node(tag, text) {
    const item = document.createElement(tag);
    item.textContent = text;
    return item;
  }

  function show() {
    const active = visit?.log?.length && prints[sector] && filter.value === "all";
    log.hidden = !active;
    if (!active) {
      if (log.contains(instruction)) header.prepend(instruction);
      log.replaceChildren();
      return;
    }
    const [crew, message] = prints[sector];
    const latest = visit.log.at(-1);
    const cover = document.createElement("div");
    const caption = document.createElement("div");
    caption.append(node("small", crew + " / " + String(latest.number).padStart(2, "0")),
      node("strong", visit.departure.destination.name));
    cover.append(illustration(sector), caption);
    const list = document.createElement("ol");
    list.setAttribute("aria-label", "Recent choices, latest first");
    for (const entry of [...visit.log].reverse()) {
      const row = document.createElement("li");
      row.value = entry.number;
      row.append(node("b", entry.action), node("span", entry === latest ? visit.departure.destination.name : entry.title));
      list.append(row);
    }
    log.style.setProperty("--ink", sectors[sector].glow);
    const history = document.createElement("section");
    history.append(node("h3", "Recent choices"), list);
    log.replaceChildren(cover, node("p", message), history, instruction);
    panel.scrollTop = 0;
  }

  toggle.addEventListener("click", () => { if (!panel.hidden) show(); });
  filter.addEventListener("change", show);
  return (world, progress) => {
    sector = world;
    visit = progress?.log ? progress : null;
    if (!visit || !panel.hidden) show();
  };
}
