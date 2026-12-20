"use strict";
const stops = [
  ["bend", "Շրջադարձ", "Աղի պահոց · արևելյան ծայր", "Ո՞վ է լույսը տանում", "Գրանցամատյանները հսկող մեքենաներից հեռու մարդիկ ճանապարհը նշում են փոքրիկ լապտերներով։ Այս պահարանի անկյունից միանգամից երկուսը կտեսնես։"],
  ["keeper", "Պահապան", "Պահարանի ծայրը", "Լեռների պահապանը", "Նայիր դեղին լուսնի տակ։ Պահապանը լապտերը պահում է ձողից կախված։ Կքանստիր՝ տեսնելու համար, թե որտեղից է սկսվում ճանապարհի ոսկե թելը։"],
  ["moon", "Աչք", "Լեռնանցք", "Մեքենայի կապույտ հայացքը", "Լեռան սուր գագաթը կտրում է մեքենայի լուսարձակն ու ստվեր գցում պահապանի վրա։ Ձողի ծայրին փնտրիր լույսի փոքր դեղին կետը։"],
  ["thread", "Ոսկեթել", "Պատկերի ներքևում", "Երեք հանգույց", "Կքանստած դիրքում սահեցրու գիծը։ Լապտերի տակ ոսկեգույն ճանապարհին կարմիր հանգույցներ կան։ Առաջինն ու երրորդը ցույց են տալիս լեռնանցքի երկու կողմերը։"],
  ["south", "Հարավ", "Հարավային դարակներ", "Լույսը՝ ընթերցիչի կողքին", "Դարակների սառը երկնագույն գծերի կողքին մարդկանց լապտերն է։ Ոսկե թելով կապել են այն պահարանի վերևին։"],
  ["north", "Հյուսիս", "Հյուսիսային դարակներ", "Հակառակ կողմի նշանը", "Նույն լապտերը երևում է նաև հակառակ կողմից։ Ներքևի բաց կապույտ գիծը հուշում է, թե որ ծայրից շրջանցել պահարանը։"],
  ["return", "Վերադարձ", "Դեպի մյուս անցումը", "Երկու լույսերը միասին", "Հարավային կողմից մոտենալիս երևում է նաև լեռնանցքի պատկերը։ Փոխիր դիտման դիրքը՝ վերևի արծաթագույն շերտից մինչև լապտերի տակի գիծը տեսնելու համար։"],
  ["drawers", "Պահոց", "Մեկնարկի կողմից", "Ո՞ր դարակների մոտ է լույսը", "Անցումից նայիր դարակների աջ ծայրին։ Լապտերի տաք գույնը տարբերում է այս պահարանը կողքի պահարաններից։ Մոտեցրու պատկերը՝ ոսկե թելը տեսնելու համար։"]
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


// Each entry pairs the visible body samples with the occupied server's recipient.
const observations = {
  "a2-c5-12-webgl.webp": {
    "victim": "c2",
    "duel": "c5",
    "counts": {
      "before": {
        "c2": 0,
        "c5": 213,
        "c7": 107
      },
      "after": {
        "c2": 0,
        "c5": 213,
        "c7": 107
      }
    }
  },
  "c5-a2-12-webgl.webp": {
    "victim": "a2",
    "duel": "a2",
    "counts": {
      "before": {
        "a2": 208
      },
      "after": {
        "a2": 208
      }
    }
  },
  "a2-c2-12-webgl.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "c2": 0
      },
      "after": {
        "c2": 0
      }
    }
  },
  "c2-a2-12-webgl.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "a2": 0
      },
      "after": {
        "a2": 0
      }
    }
  },
  "a2-c5-13-webgl.webp": {
    "victim": "c2",
    "duel": "c5",
    "counts": {
      "before": {
        "c2": 0,
        "c5": 263,
        "c7": 82
      },
      "after": {
        "c2": 0,
        "c5": 263,
        "c7": 82
      }
    }
  },
  "c5-a2-13-webgl.webp": {
    "victim": "a2",
    "duel": "a2",
    "counts": {
      "before": {
        "a2": 282
      },
      "after": {
        "a2": 282
      }
    }
  },
  "a2-c2-13-webgl.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "c2": 0
      },
      "after": {
        "c2": 0
      }
    }
  },
  "c2-a2-13-webgl.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "a2": 0
      },
      "after": {
        "a2": 0
      }
    }
  },
  "a2-c5-14-webgl.webp": {
    "victim": "c2",
    "duel": "c5",
    "counts": {
      "before": {
        "c2": 0,
        "c5": 265,
        "c7": 64
      },
      "after": {
        "c2": 0,
        "c5": 265,
        "c7": 64
      }
    }
  },
  "c5-a2-14-webgl.webp": {
    "victim": "a2",
    "duel": "a2",
    "counts": {
      "before": {
        "a2": 311
      },
      "after": {
        "a2": 311
      }
    }
  },
  "a2-c2-14-webgl.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "c2": 0
      },
      "after": {
        "c2": 0
      }
    }
  },
  "c2-a2-14-webgl.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "a2": 0
      },
      "after": {
        "a2": 0
      }
    }
  },
  "a2-c5-15-webgl.webp": {
    "victim": "c5",
    "duel": "c5",
    "counts": {
      "before": {
        "c2": 26,
        "c5": 265,
        "c7": 38
      },
      "after": {
        "c2": 26,
        "c5": 265,
        "c7": 38
      }
    }
  },
  "c5-a2-15-webgl.webp": {
    "victim": "a2",
    "duel": "a2",
    "counts": {
      "before": {
        "a2": 321
      },
      "after": {
        "a2": 321
      }
    }
  },
  "a2-c2-15-webgl.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "c2": 14
      },
      "after": {
        "c2": 14
      }
    }
  },
  "c2-a2-15-webgl.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "a2": 5
      },
      "after": {
        "a2": 5
      }
    }
  },
  "a2-c5-12-canvas.webp": {
    "victim": "c2",
    "duel": "c5",
    "counts": {
      "before": {
        "c2": 0,
        "c5": 178,
        "c7": 79
      },
      "after": {
        "c2": 0,
        "c5": 178,
        "c7": 79
      }
    }
  },
  "c5-a2-12-canvas.webp": {
    "victim": "a2",
    "duel": "a2",
    "counts": {
      "before": {
        "a2": 188
      },
      "after": {
        "a2": 188
      }
    }
  },
  "a2-c2-12-canvas.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "c2": 0
      },
      "after": {
        "c2": 0
      }
    }
  },
  "c2-a2-12-canvas.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "a2": 0
      },
      "after": {
        "a2": 0
      }
    }
  },
  "a2-c5-13-canvas.webp": {
    "victim": "c2",
    "duel": "c5",
    "counts": {
      "before": {
        "c2": 0,
        "c5": 258,
        "c7": 58
      },
      "after": {
        "c2": 0,
        "c5": 258,
        "c7": 58
      }
    }
  },
  "c5-a2-13-canvas.webp": {
    "victim": "a2",
    "duel": "a2",
    "counts": {
      "before": {
        "a2": 271
      },
      "after": {
        "a2": 271
      }
    }
  },
  "a2-c2-13-canvas.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "c2": 0
      },
      "after": {
        "c2": 0
      }
    }
  },
  "c2-a2-13-canvas.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "a2": 0
      },
      "after": {
        "a2": 0
      }
    }
  },
  "a2-c5-14-canvas.webp": {
    "victim": "c2",
    "duel": "c5",
    "counts": {
      "before": {
        "c2": 0,
        "c5": 258,
        "c7": 35
      },
      "after": {
        "c2": 0,
        "c5": 258,
        "c7": 35
      }
    }
  },
  "c5-a2-14-canvas.webp": {
    "victim": "a2",
    "duel": "a2",
    "counts": {
      "before": {
        "a2": 287
      },
      "after": {
        "a2": 287
      }
    }
  },
  "a2-c2-14-canvas.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "c2": 0
      },
      "after": {
        "c2": 0
      }
    }
  },
  "c2-a2-14-canvas.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "a2": 0
      },
      "after": {
        "a2": 0
      }
    }
  },
  "a2-c5-15-canvas.webp": {
    "victim": "c5",
    "duel": "c5",
    "counts": {
      "before": {
        "c2": 23,
        "c5": 260,
        "c7": 18
      },
      "after": {
        "c2": 23,
        "c5": 260,
        "c7": 18
      }
    }
  },
  "c5-a2-15-canvas.webp": {
    "victim": "a2",
    "duel": "a2",
    "counts": {
      "before": {
        "a2": 306
      },
      "after": {
        "a2": 306
      }
    }
  },
  "a2-c2-15-canvas.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "c2": 11
      },
      "after": {
        "c2": 11
      }
    }
  },
  "c2-a2-15-canvas.webp": {
    "victim": null,
    "duel": null,
    "counts": {
      "before": {
        "a2": 5
      },
      "after": {
        "a2": 5
      }
    }
  }
};
const ticks = [...document.querySelectorAll(".ticks button")];
const names = {before: "Նախկին", after: "Նոր"};
let step = 12;

function showTest() {
  const line = byId("line").value;
  const engine = byId("engine").value;
  const name = line + "-" + step + "-" + engine + ".webp";
  const {counts, victim, duel} = observations[name];
  ticks.forEach(b => b.setAttribute("aria-pressed", Number(b.textContent) === step));

  const result = id => id ? id.toUpperCase() : "վրիպում";
  byId("distance").textContent = "Քայլ " + step + "  ·  16 խաղացողով՝ " + result(victim) +
    "  ·  Մենամարտում՝ " + result(duel);
  for (const side of ["before", "after"]) {
    const img = byId("test-" + side);
    const ctx = byId("detail-" + side).getContext("2d");
    const label = Object.entries(counts[side]).map(([id,n]) => id.toUpperCase() + "՝ " + n);
    byId("label-" + side).textContent = names[side] + " · " + label.join(" · ") + " պիքսել";
    img.alt = [names[side], byId("line").selectedOptions[0].textContent, step, engine].join(" · ");
    const src = "edges/photos/" + side + "/" + name;
    // Keep the same rectangle for both sides, even when the target is entirely hidden.
    img.onload = () => ctx.drawImage(img, 240, 160, 160, 80, 0, 0, 160, 80);
    if (img.getAttribute("src") !== src) img.src = src;
    else if (img.complete && img.naturalWidth) img.onload();
  }
}
for (const b of ticks) b.onclick = () => {step = Number(b.textContent); showTest();};
for (const key of ["line", "engine"]) byId(key).onchange = showTest;
showTest();
