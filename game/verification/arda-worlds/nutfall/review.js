"use strict";
const stops = [
  ["outside", "Մուտք", "Արևմտյան դուռ", "Ժամագործի նշանը", "Դռան երկու կողմերում նույն ոսկեգույն անիվն է։ Նայիր ուղիղ՝ սեղանի ժամացույցից այն կողմ։ Պատի գծագիրը հուշում է, թե ինչ է հավաքել վարպետը։"],
  ["work", "Թռչուն", "Հետևի պատ", "Ինչպես է աշխատում թևը", "Ժամացույցի անիվները շարժում են թռչնի թևը։ Կտուցի դիմաց կարմիր վահանն է։ Այն կտրում է ԱԲ-ի կապույտ աչքի տեսադաշտը։"],
  ["inside", "Ելք", "Սեղանի մոտ", "Դեպի բրուտների նրբանցք", "Հետ շրջվիր։ Դռան շրջանակի միջով երևում է սափորով ցուցանակը։ Դուրս եկ ու հետևիր ցուցանակի սլաքին։"],
  ["socket", "Անիվ", "Շեմի վրա", "Կրկնվող նախշը", "Անիվի կենտրոնը կարմիր է։ Ձախ կողմի վահանակին նույն թռչունն արդեն ճանապարհ է ընկել դեպի բրուտների բակը։"],
  ["oblique", "Կողքից", "Դրսից դեպի ներս", "Փայտի և քարի սահմանը", "Տես՝ որտեղ է վերջանում քարը։ Նոր փայտե եզրը գրեթե հավասար է պատին։ Ներքևի փորձից ընտրիր «Նրբանցքից» ու համեմատիր երկու տարբերակները։"],
  ["shop", "Փողոց", "Կայարանի կողմից", "Երկրորդ մուտքը", "Հարավային դռան երկու կողմերում էլ փայտը նստեցրել ենք պատի մեջ։ Մուտքն անցնելուց հետո սեղանի մոտից թեքվիր ձախ։"],
  ["shelf", "Սափորներ", "Բրուտների մոտ", "Կավի ճանապարհը", "Այստեղից կարելի է հետևել արհեստանոցի թռչնի հետքերին։ Նայիր նաև դեպի հյուսիս՝ դարպասների կողմը։"],
  ["north", "Դարպաս", "Հյուսիսային անցում", "Քարե եզրը", "Դարպասի սյուներն այժմ ավելի մոտ են պատին։ Պատի ծայրից նայելիս երևացող նեղ շերտը կարող ես ստուգել ներքևում։"]
];
const byId = id => document.getElementById(id);
const choices = [0, 0, 0];
let current = 0;
const keys = ["", "-low", "-close", "-near"];
const groups = Array.from(document.querySelectorAll(".box"), (group, i) =>
  Array.from(group.querySelectorAll("button"), (button, j) => {
    button.onclick = () => { choices[i] = j; display(); };
    return button;
  })
);
const options = stops.map(([name, label], i) => {
  const button = document.createElement("button");
  const image = new Image();
  image.alt = "";
  image.src = "views/after/webgl/" + name + ".webp";
  const caption = document.createElement("span");
  caption.textContent = (i + 1) + "  " + label;
  button.append(image, caption);
  button.onclick = () => { current = i; display(); };
  document.querySelector("nav").append(button);
  return button;
});
function display() {
  const [name, label, kicker, title, copy] = stops[current];
  const [low, close, canvas] = choices;
  const filename = (canvas ? "canvas/" : "webgl/") + name + keys[low + close * 2] + ".webp";
  for (const side of ["before", "after"]) {
    byId(side).src = "views/" + side + "/" + filename;
    byId(side).alt = label + (side === "before" ? "՝ առաջ" : "՝ հիմա");
  }
  byId("count").textContent = "0" + (current + 1) + " / 08";
  byId("kicker").textContent = kicker;
  byId("title").textContent = title;
  byId("copy").textContent = copy;
  options.forEach((btn, i) => btn.setAttribute("aria-pressed", current === i));
  groups.forEach((buttons, i) => buttons.forEach((btn, j) => btn.setAttribute("aria-pressed", choices[i] === j)));
}
const slider = byId("compare");
function split(value) {
  slider.value = value;
  slider.setAttribute("aria-valuetext", value + "% նոր տեսարան");
  byId("photos").style.setProperty("--split", 100 - value + "%");
  byId("edge").hidden = value === 0 || value === 100;
  byId("old").setAttribute("aria-pressed", value === 0);
  byId("new").setAttribute("aria-pressed", value === 100);
}
slider.oninput = () => split(slider.valueAsNumber);
byId("old").onclick = () => split(0);
byId("new").onclick = () => split(100);
display();
split(100);


// [left, top, width, height] of visible pixels and measured counts from edges/receipt.json.
const observations = {
  "relay-in-webgl.webp": {
    "box": [
      317,
      153,
      9,
      128
    ],
    "counts": {
      "before": 0,
      "pilot": 284,
      "after": 284
    }
  },
  "relay-in-canvas.webp": {
    "box": [
      317,
      154,
      9,
      127
    ],
    "counts": {
      "before": 0,
      "pilot": 265,
      "after": 265
    }
  },
  "relay-out-webgl.webp": {
    "box": [
      318,
      156,
      4,
      35
    ],
    "counts": {
      "before": 0,
      "pilot": 61,
      "after": 61
    }
  },
  "relay-out-canvas.webp": {
    "box": [
      318,
      156,
      4,
      35
    ],
    "counts": {
      "before": 0,
      "pilot": 59,
      "after": 59
    }
  },
  "relay-back-webgl.webp": {
    "box": [
      320,
      186,
      2,
      9
    ],
    "counts": {
      "before": 0,
      "pilot": 14,
      "after": 14
    }
  },
  "relay-back-canvas.webp": {
    "box": [
      320,
      186,
      2,
      8
    ],
    "counts": {
      "before": 0,
      "pilot": 13,
      "after": 13
    }
  },
  "relay-step-webgl.webp": {
    "box": [
      320,
      180,
      5,
      16
    ],
    "counts": {
      "before": 0,
      "pilot": 56,
      "after": 56
    }
  },
  "relay-step-canvas.webp": {
    "box": [
      320,
      180,
      5,
      16
    ],
    "counts": {
      "before": 0,
      "pilot": 56,
      "after": 56
    }
  },
  "relay-low-webgl.webp": {
    "box": [
      313,
      152,
      9,
      100
    ],
    "counts": {
      "before": 0,
      "pilot": 266,
      "after": 266
    }
  },
  "relay-low-canvas.webp": {
    "box": [
      313,
      153,
      9,
      99
    ],
    "counts": {
      "before": 0,
      "pilot": 254,
      "after": 254
    }
  },
  "clock-webgl.webp": {
    "box": [
      316,
      151,
      6,
      39
    ],
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 150
    }
  },
  "clock-canvas.webp": {
    "box": [
      316,
      152,
      6,
      38
    ],
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 145
    }
  },
  "north-west-webgl.webp": {
    "box": [
      320,
      186,
      4,
      14
    ],
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 46
    }
  },
  "north-west-canvas.webp": {
    "box": [
      320,
      185,
      4,
      15
    ],
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 46
    }
  },
  "north-east-webgl.webp": {
    "box": [
      315,
      146,
      7,
      177
    ],
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 264
    }
  },
  "north-east-canvas.webp": {
    "box": [
      315,
      146,
      7,
      177
    ],
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 245
    }
  },
  "north-control-webgl.webp": {
    "box": null,
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 0
    }
  },
  "north-control-canvas.webp": {
    "box": null,
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 0
    }
  },
  "fired-south-webgl.webp": {
    "box": [
      318,
      156,
      4,
      116
    ],
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 65
    }
  },
  "fired-south-canvas.webp": {
    "box": [
      318,
      156,
      4,
      117
    ],
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 60
    }
  },
  "fired-north-webgl.webp": {
    "box": [
      320,
      183,
      3,
      9
    ],
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 23
    }
  },
  "fired-north-canvas.webp": {
    "box": [
      320,
      182,
      3,
      10
    ],
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 24
    }
  },
  "fired-control-webgl.webp": {
    "box": null,
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 0
    }
  },
  "fired-control-canvas.webp": {
    "box": null,
    "counts": {
      "before": 0,
      "pilot": 0,
      "after": 0
    }
  }
};
const controls = ["line", "trial", "engine"].map(byId);
const names = {before: "Նախկին", after: "Նոր", pilot: "Փորձնական"};
function showTest() {
  const [line, trial, engine] = controls.map(el => el.value);
  const name = line + "-" + engine + ".webp";
  const {box, counts} = observations[name];
  const [x, y, width, height] = box || [320, 180, 0, 0];
  const left = Math.max(0, Math.min(480, Math.round(x + width / 2) - 80));
  const top = Math.max(0, Math.min(320, Math.round(y + Math.min(20, height / 2)) - 20));
  trial.split("-").forEach((stage, i) => {
    const side = ["before", "after"][i];
    const img = byId("test-" + side);
    const context = byId("detail-" + side).getContext("2d");
    byId("label-" + side).textContent = names[stage] + " · " + counts[stage] + " պիքսել";
    img.alt = names[stage] + " · " + controls[0].selectedOptions[0].textContent + " · " + engine;
    img.onload = () => context.drawImage(img, left, top, 160, 40, 0, 0, 160, 40);
    img.src = "edges/photos/" + stage + "/" + name;
  });
}
for (const control of controls) control.onchange = showTest;
showTest();
