"use strict";
const stops = [
  ["approach", "Խոհանոց", "Կարմիր լապտերի տակ", "Որտե՞ղ է թաքնված նամակը", "Վերևի վահանակի ձուկը ոսկե կնիքով նամակ է տանում։ Նույն կնիքը փնտրիր վաճառասեղանի փայտե տախտակներին ու կողքի հովանոցի տակ։"],
  ["harbour", "Նավակ", "Վաճառասեղան", "Կնիքը ծալքի մեջ է", "Սպիտակ նավակի առագաստը ծալված նամակ է։ Կնիքի երկու գծիկները նույնն են, ինչ ձկան բերանի մոտ գտնվող ծրարի վրա։"],
  ["bow", "Ալիքներ", "Սեղանի կողքից", "Լույսերը վառ են", "Նավահանգստի երեք շենքերի պատուհաններն են լույս տալիս։ Նայիր ջրի վրայի սլաքին ու գտիր այն պատկերը, որտեղ նավակը երկրորդ անգամ է հայտնվում։"],
  ["joint", "Բացվածք", "Դեպի սեղանի ծայրը", "Տախտակի նոր եզրը", "Առաջ ու հիմա կոճակներով համեմատիր սյան ու սեղանի միացման տեղը։ Վաճառասեղանի վերևի փեղկը վերջանում է ծայրից 31 սմ առաջ։"],
  ["marker", "Ելք", "Կողային պատ", "Նամակը հասել է հովանոցին", "Նայիր դեղին սլաքի տակ։ Փոքր նավակը ցույց է տալիս, որ այս դարպասից է դուրս եկել նամակը։"],
  ["crest", "Կնիք", "Ուղիղ հայացք", "Փայտի մեջ նստած ցուցանակը", "Կքանստած դիրքում համեմատիր ցուցանակի աջ եզրը։ Տախտակների վրայից առաջ եկող շերտերը բարակեցրել ենք, որ կողքի բացվածքից դիտելն ավելի հեշտ լինի։"],
  ["letter", "Երթուղի", "Խոհանոցի կողմից", "Նրբանցք տանող նշանը", "Սպիտակ լապտերի մոտից անցիր բազրիքի բացվածքով։ Նրբանցքը շրջանցում է խոհանոցը և տանում դեպի հովանոցների բակ։"],
  ["below", "Աչք", "Հետ նայելիս", "Ոսկեգույն պատնեշը", "Կապույտ աչքից եկող երեք գծերը կոտրվում են նավակի ճանապարհից վերև։ Նայիր՝ ինչպես է նամակն անցնում դրանց տակով։"]
];
const byId = id => document.getElementById(id);
const choices = [1, 0, 0];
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
  image.src = "views/after/webgl/" + name + "-low.webp";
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
  "beam-webgl.webp": {
    "box": [
      324,
      129,
      60,
      190
    ],
    "counts": {
      "before": 1568,
      "after": 1568
    },
    "metres": 4.421781827154463
  },
  "beam-canvas.webp": {
    "box": [
      324,
      130,
      60,
      189
    ],
    "counts": {
      "before": 1456,
      "after": 1456
    },
    "metres": 4.421781827154463
  },
  "beam-low-webgl.webp": {
    "box": [
      323,
      133,
      62,
      147
    ],
    "counts": {
      "before": 732,
      "after": 803
    },
    "metres": 1.2215000000031064
  },
  "beam-low-canvas.webp": {
    "box": [
      323,
      134,
      62,
      146
    ],
    "counts": {
      "before": 678,
      "after": 753
    },
    "metres": 1.2215000000031064
  },
  "beam-edge-webgl.webp": {
    "box": [
      331,
      132,
      52,
      188
    ],
    "counts": {
      "before": 934,
      "after": 934
    },
    "metres": 1.2215280237903248
  },
  "beam-edge-canvas.webp": {
    "box": [
      331,
      133,
      52,
      187
    ],
    "counts": {
      "before": 811,
      "after": 811
    },
    "metres": 1.2215280237903248
  },
  "rim-webgl.webp": {
    "box": [
      316,
      96,
      57,
      184
    ],
    "counts": {
      "before": 1037,
      "after": 1137
    },
    "metres": 1.1546818681472666
  },
  "rim-canvas.webp": {
    "box": [
      316,
      96,
      56,
      183
    ],
    "counts": {
      "before": 944,
      "after": 1045
    },
    "metres": 1.1546818681472666
  },
  "rim-low-webgl.webp": {
    "box": [
      318,
      161,
      44,
      119
    ],
    "counts": {
      "before": 224,
      "after": 366
    },
    "metres": 1.1806585780627346
  },
  "rim-low-canvas.webp": {
    "box": [
      318,
      161,
      44,
      119
    ],
    "counts": {
      "before": 183,
      "after": 334
    },
    "metres": 1.1806585780627346
  },
  "rim-85-webgl.webp": {
    "box": [
      318,
      161,
      43,
      119
    ],
    "counts": {
      "before": 185,
      "after": 349
    },
    "metres": 1.1743123291000581
  },
  "rim-85-canvas.webp": {
    "box": [
      318,
      161,
      43,
      119
    ],
    "counts": {
      "before": 97,
      "after": 292
    },
    "metres": 1.1743123291000581
  },
  "rim-90-webgl.webp": {
    "box": [
      317,
      161,
      42,
      119
    ],
    "counts": {
      "before": 23,
      "after": 309
    },
    "metres": 1.1550127664014653
  },
  "rim-90-canvas.webp": {
    "box": [
      317,
      161,
      42,
      119
    ],
    "counts": {
      "before": 15,
      "after": 243
    },
    "metres": 1.1550127664014653
  },
  "rim-95-webgl.webp": {
    "box": [
      319,
      142,
      40,
      136
    ],
    "counts": {
      "before": 23,
      "after": 211
    },
    "metres": 1.2003120058623369
  },
  "rim-95-canvas.webp": {
    "box": [
      319,
      142,
      40,
      138
    ],
    "counts": {
      "before": 15,
      "after": 157
    },
    "metres": 1.2003120058623369
  },
  "lip-webgl.webp": {
    "box": [
      302,
      174,
      57,
      148
    ],
    "counts": {
      "before": 740,
      "after": 1003
    },
    "metres": 2.781337459430495
  },
  "lip-canvas.webp": {
    "box": [
      302,
      175,
      57,
      146
    ],
    "counts": {
      "before": 659,
      "after": 924
    },
    "metres": 2.781337459430495
  },
  "lip-edge-webgl.webp": {
    "box": [
      316,
      198,
      43,
      124
    ],
    "counts": {
      "before": 285,
      "after": 455
    },
    "metres": 2.8839844879219316
  },
  "lip-edge-canvas.webp": {
    "box": [
      316,
      198,
      43,
      123
    ],
    "counts": {
      "before": 145,
      "after": 353
    },
    "metres": 2.8839844879219316
  },
  "gap-clear-webgl.webp": {
    "box": [
      349,
      129,
      30,
      83
    ],
    "counts": {
      "before": 2379,
      "after": 2379
    },
    "metres": null
  },
  "gap-clear-canvas.webp": {
    "box": [
      349,
      129,
      30,
      83
    ],
    "counts": {
      "before": 2360,
      "after": 2360
    },
    "metres": null
  },
  "lane-return-webgl.webp": {
    "box": [
      296,
      155,
      45,
      108
    ],
    "counts": {
      "before": 2621,
      "after": 2621
    },
    "metres": null
  },
  "lane-return-canvas.webp": {
    "box": [
      296,
      155,
      45,
      108
    ],
    "counts": {
      "before": 2513,
      "after": 2513
    },
    "metres": null
  }
};
const controls = ["line", "strip", "engine"].map(byId);
const names = {before: "Նախկին", after: "Նոր"};
function showTest() {
  const [line, strip, engine] = controls.map(el => el.value);
  const name = line + "-" + engine + ".webp";
  const {box, counts, metres} = observations[name];
  const [x, y, width, height] = box || [320, 180, 0, 0];
  const left = Math.max(0, Math.min(480, Math.round(x + width / 2) - 80));
  const portion = {top: 0, middle: .5, bottom: 1}[strip];
  const start = height < 40 ? y + height / 2 - 20 : y + portion * (height - 40);
  const top = Math.max(0, Math.min(320, Math.round(start)));
  byId("distance").textContent = metres === null
    ? "Ստուգման դիրք։ Երկու տարբերակներում էլ ուղին բաց է։"
    : "Հին տարբերակում դեկորի հետ առաջին հատումը դիտորդից " +
      metres.toLocaleString("hy-AM", {minimumFractionDigits: 2, maximumFractionDigits: 2}) + " մ հեռավորության վրա էր։";
  ["before", "after"].forEach(side => {
    const img = byId("test-" + side);
    const context = byId("detail-" + side).getContext("2d");
    byId("label-" + side).textContent = names[side] + " · " + counts[side] + " պիքսել";
    img.alt = names[side] + " · " + controls[0].selectedOptions[0].textContent + " · " + engine;
    const src = "edges/photos/" + side + "/" + name;
    img.onload = () => context.drawImage(img, left, top, 160, 40, 0, 0, 160, 40);
    if (img.getAttribute("src") !== src) img.src = src;
    else if (img.complete && img.naturalWidth) img.onload();
  });
}
for (const control of controls) control.onchange = showTest;
showTest();
