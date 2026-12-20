"use strict";
const stops = [
  ["entry", "Մուտք", "Բրուտների նրբանցք · բակից", "Ո՞ւր է թռչում արտույտը", "Վարպետները փակել են մեքենայի աչքը։ Արտույտն իր կտուցով նռան մի հատիկ է հասցնում բակի տներին։ Սահեցրու գիծը՝ տեսնելու համար, թե ինչ են նկարել հին սալիկի շուրջը։"],
  ["turn", "Անկյուն", "Հյուսիսային դարպաս", "Շրջադարձի երեք երեսները", "«ԿԱՐԱՍ» գրության կողքին արտույտն է։ Նեղ եզրին նույն թռչունն է իջնում դեպի նուռը։ Անցիր մյուս կողմը և փնտրիր նրա կարմիր շարֆը։"],
  ["north", "Շարֆ", "Դարպասի արտաքին կողմը", "Կարմիր նշանը", "Կապույտ թևերի տակ կարմիր շարֆն է, իսկ կտուցի մոտ՝ փոքրիկ հատիկը։ Մոտեցրու պատկերը՝ երկուսն էլ տեսնելու համար։"],
  ["arc", "Անցում", "Միջանցքի շեմը", "Դեպի կավե սափորները", "Արտույտի տակ ծալված երկնագույն գիծը ցույց է տալիս ճանապարհը։ Դռան արանքից արդեն երևում են արհեստանոցի կավե սափորները։"],
  ["south", "Դռնակ", "Արհեստանոցի հարավային եզրը", "Երեք հատիկ", "Նեղ սյունակի վրա երկու կարմիր կետերի արանքում մեկ ոսկեգույն կետ կա։ Նայիր աջ՝ այդ նույն պատկերով դարպասը գտնելու համար։"],
  ["west", "Նուռ", "Արհեստանոցի դրսի կողմը", "Բրուտների կնիքը", "Այստեղ արտույտի փոխարեն բացված նուռն է։ Կքանստիր՝ տեսնելու համար, թե որ կողմ է ուղղված ներքևի սլաքը։"],
  ["kiln", "Եզր", "Դարակի անկյունը", "Երկու նուռը", "Այս անկյունից նշանը երևում է պատի երկու երեսներին էլ։ Մեկը «ԿԱՐԱՍ» սալիկի տակ է, մյուսը՝ նեղ եզրին։"],
  ["pots", "Սափոր", "Դարակի ներսի կողմը", "Որտեղ է ավարտվում ուղին", "Նռան կողքի մեծ սափորի վրա փնտրիր բաց գույնի շերտը։ Դարակից հետ նայիր դեպի դարպասը, որ նորից գտնես արտույտին։"]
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
  "north-idle-0-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      },
      "after": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-walk-0-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      },
      "after": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-idle-3-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 24,
        "ձեռք": 0,
        "իրան": 24
      },
      "after": {
        "մարմին": 24,
        "ձեռք": 0,
        "իրան": 24
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-walk-3-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 177,
        "ձեռք": 12,
        "իրան": 167
      },
      "after": {
        "մարմին": 177,
        "ձեռք": 12,
        "իրան": 167
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-idle-4-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 423,
        "ձեռք": 69,
        "իրան": 364
      },
      "after": {
        "մարմին": 423,
        "ձեռք": 69,
        "իրան": 364
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-walk-4-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 860,
        "ձեռք": 177,
        "իրան": 614
      },
      "after": {
        "մարմին": 860,
        "ձեռք": 177,
        "իրան": 614
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-idle-5-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 1558,
        "ձեռք": 233,
        "իրան": 781
      },
      "after": {
        "մարմին": 1558,
        "ձեռք": 233,
        "իրան": 781
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-walk-5-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 3591,
        "ձեռք": 381,
        "իրան": 1273
      },
      "after": {
        "մարմին": 3591,
        "ձեռք": 381,
        "իրան": 1273
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "shelf-idle-0-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      },
      "after": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-walk-0-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      },
      "after": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-idle-3-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 18,
        "ձեռք": 0,
        "իրան": 18
      },
      "after": {
        "մարմին": 18,
        "ձեռք": 0,
        "իրան": 18
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-walk-3-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 85,
        "ձեռք": 5,
        "իրան": 82
      },
      "after": {
        "մարմին": 85,
        "ձեռք": 5,
        "իրան": 82
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-idle-4-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 83,
        "ձեռք": 2,
        "իրան": 81
      },
      "after": {
        "մարմին": 83,
        "ձեռք": 2,
        "իրան": 81
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-walk-4-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 214,
        "ձեռք": 39,
        "իրան": 184
      },
      "after": {
        "մարմին": 214,
        "ձեռք": 39,
        "իրան": 184
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-idle-5-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 155,
        "ձեռք": 20,
        "իրան": 140
      },
      "after": {
        "մարմին": 155,
        "ձեռք": 20,
        "իրան": 140
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-walk-5-webgl.webp": {
    "counts": {
      "before": {
        "մարմին": 530,
        "ձեռք": 91,
        "իրան": 316
      },
      "after": {
        "մարմին": 530,
        "ձեռք": 91,
        "իրան": 316
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "north-idle-0-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      },
      "after": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-walk-0-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      },
      "after": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-idle-3-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 20,
        "ձեռք": 0,
        "իրան": 20
      },
      "after": {
        "մարմին": 20,
        "ձեռք": 0,
        "իրան": 20
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-walk-3-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 168,
        "ձեռք": 10,
        "իրան": 159
      },
      "after": {
        "մարմին": 168,
        "ձեռք": 10,
        "իրան": 159
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-idle-4-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 412,
        "ձեռք": 67,
        "իրան": 352
      },
      "after": {
        "մարմին": 412,
        "ձեռք": 67,
        "իրան": 352
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-walk-4-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 807,
        "ձեռք": 171,
        "իրան": 591
      },
      "after": {
        "մարմին": 807,
        "ձեռք": 171,
        "իրան": 591
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-idle-5-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 1421,
        "ձեռք": 226,
        "իրան": 760
      },
      "after": {
        "մարմին": 1421,
        "ձեռք": 226,
        "իրան": 760
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "north-walk-5-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 3473,
        "ձեռք": 361,
        "իրան": 1240
      },
      "after": {
        "մարմին": 3473,
        "ձեռք": 361,
        "իրան": 1240
      }
    },
    "victim": "c1",
    "centreVictim": null
  },
  "shelf-idle-0-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      },
      "after": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-walk-0-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      },
      "after": {
        "մարմին": 0,
        "ձեռք": 0,
        "իրան": 0
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-idle-3-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 18,
        "ձեռք": 0,
        "իրան": 18
      },
      "after": {
        "մարմին": 18,
        "ձեռք": 0,
        "իրան": 18
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-walk-3-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 84,
        "ձեռք": 4,
        "իրան": 81
      },
      "after": {
        "մարմին": 84,
        "ձեռք": 4,
        "իրան": 81
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-idle-4-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 50,
        "ձեռք": 0,
        "իրան": 50
      },
      "after": {
        "մարմին": 50,
        "ձեռք": 0,
        "իրան": 50
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-walk-4-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 213,
        "ձեռք": 35,
        "իրան": 183
      },
      "after": {
        "մարմին": 213,
        "ձեռք": 35,
        "իրան": 183
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-idle-5-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 152,
        "ձեռք": 18,
        "իրան": 137
      },
      "after": {
        "մարմին": 152,
        "ձեռք": 18,
        "իրան": 137
      }
    },
    "victim": "a1",
    "centreVictim": null
  },
  "shelf-walk-5-canvas.webp": {
    "counts": {
      "before": {
        "մարմին": 501,
        "ձեռք": 84,
        "իրան": 312
      },
      "after": {
        "մարմին": 501,
        "ձեռք": 84,
        "իրան": 312
      }
    },
    "victim": "a1",
    "centreVictim": null
  }
};
const ticks = [...document.querySelectorAll(".ticks button")];
const names = {before: "Նախկին", after: "Նոր"};
let step = 3;

function showTest() {
  const line = byId("line").value;
  const engine = byId("engine").value;
  const name = line + "-" + step + "-" + engine + ".webp";
  const {counts, victim, centreVictim} = observations[name];
  ticks.forEach(b => b.setAttribute("aria-pressed", Number(b.textContent) === step));

  const result = id => id ? id.toUpperCase() : "վրիպում";
  byId("distance").textContent = "Քայլ " + step + "  ·  Շեղ նշանառությամբ՝ " + result(victim) +
    "  ·  Կենտրոնով՝ " + result(centreVictim);
  for (const side of ["before", "after"]) {
    const img = byId("test-" + side);
    const ctx = byId("detail-" + side).getContext("2d");
    const label = Object.entries(counts[side]).map(([id,n]) => id + "՝ " + n);
    byId("label-" + side).textContent = names[side] + " · " + label.join(" · ") + " պիքսել";
    img.alt = [names[side], byId("line").selectedOptions[0].textContent, step, engine].join(" · ");
    const src = "edges/photos/" + side + "/" + name;
    // Keep the same rectangle for both sides, even when the target is entirely hidden.
    img.onload = () => ctx.drawImage(img, 228, 128, 160, 80, 0, 0, 160, 80);
    if (img.getAttribute("src") !== src) img.src = src;
    else if (img.complete && img.naturalWidth) img.onload();
  }
}
for (const b of ticks) b.onclick = () => {step = Number(b.textContent); showTest();};
for (const key of ["line", "engine"]) byId(key).onchange = showTest;
showTest();
