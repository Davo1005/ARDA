"use strict";
const stops = [
  ["up", "Մոտեցում", "Գրանցամատյանի մոտ", "Ջրհորը նորից ջուր ունի", "Մարդիկ պահարանի կողին նկարել են այն ջրհորը, որը մեքենան ջնջել էր գրանցամատյանից։ Փնտրիր ծալված թղթից աղվեսին ու կապույտ հոսանքը։"],
  ["east", "Կնիք", "Արևելյան երես", "Մի կնիք, երկու աղվես", "Ներքևի կարմիր կնիքը պահապանների հին նշանն է։ Հիմա դրա վերևում աղվեսը ցույց է տալիս, թե ուր է գնում ջուրը։"],
  ["near", "Ջուր", "Վերին վահանակ", "Մեքենայի աչքը", "Կարմիր գիծը հատում է մեքենայի կապույտ աչքը։ Ջրհորի տակից դուրս եկող կրկնակի ալիքը հասցնում է ոսկե սլաքի մոտ։"],
  ["south", "Դարակներ", "Հարավային երես", "Ինչ են թաքցրել ներսում", "Կիսաբաց դարակից թուղթ է երևում։ Աջ եզրի նեղ շերտի վրայի նշանները հուշում են, թե որ գրառումն է փրկվել։"],
  ["south-edge", "Ծալք", "Հարավային եզր", "Թղթից պահապանը", "Աղվեսի այտերին երևում է թղթի բաց երեսը։ Կքանստիր, որ տեսնես՝ ինչ է պատկերված աղվեսի տակ։"],
  ["north-edge", "Հետք", "Հյուսիսային եզր", "Նույն նշանը մյուս կողմից", "Փնտրիր փոքր ոսկեգույն շեղանկյունները։ Դրանք բաժանում են աղվեսի, ջրհորի ու հոսանքի նշանները։"],
  ["down", "Շրջադարձ", "Վերադարձի ճանապարհ", "Երկու շերտերի միացումը", "Անկյունից միասին երևում են ջրհորի պատկերը և նեղ շերտի նշանները։ Սահեցրու գիծը՝ տեսնելու համար, թե ինչպես են փոխվել կարմիր եզրերը։"],
  ["north", "Ստվեր", "Հյուսիսային երես", "Շենքի ստվերում", "Նայիր ձախ եզրին։ Մուգ ֆոնի վրա բաց ծալքն ու ջրի կապույտ գծերը հուշում են, թե որ կողմից շրջանցել պահարանը։"]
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
  "contact-a2-267-webgl.webp": {
    "box": [
      304,
      207,
      22,
      54
    ],
    "victim": null,
    "counts": {
      "before": {
        "c5": 322,
        "c7": 212
      },
      "after": {
        "c5": 322,
        "c7": 212
      }
    }
  },
  "contact-a2-267-canvas.webp": {
    "box": [
      304,
      208,
      22,
      53
    ],
    "victim": null,
    "counts": {
      "before": {
        "c5": 283,
        "c7": 200
      },
      "after": {
        "c5": 283,
        "c7": 200
      }
    }
  },
  "contact-c5-267-webgl.webp": {
    "box": [
      311,
      131,
      23,
      52
    ],
    "victim": null,
    "counts": {
      "before": {
        "a2": 352
      },
      "after": {
        "a2": 352
      }
    }
  },
  "contact-c5-267-canvas.webp": {
    "box": [
      311,
      132,
      23,
      50
    ],
    "victim": null,
    "counts": {
      "before": {
        "a2": 330
      },
      "after": {
        "a2": 330
      }
    }
  },
  "contact-a2-268-webgl.webp": {
    "box": [
      304,
      208,
      22,
      54
    ],
    "victim": "c5",
    "counts": {
      "before": {
        "c5": 405,
        "c7": 214
      },
      "after": {
        "c5": 405,
        "c7": 214
      }
    }
  },
  "contact-a2-268-canvas.webp": {
    "box": [
      304,
      208,
      22,
      53
    ],
    "victim": "c5",
    "counts": {
      "before": {
        "c5": 366,
        "c7": 198
      },
      "after": {
        "c5": 366,
        "c7": 198
      }
    }
  },
  "contact-c5-268-webgl.webp": {
    "box": [
      311,
      131,
      23,
      52
    ],
    "victim": "a2",
    "counts": {
      "before": {
        "a2": 391
      },
      "after": {
        "a2": 391
      }
    }
  },
  "contact-c5-268-canvas.webp": {
    "box": [
      311,
      132,
      23,
      50
    ],
    "victim": "a2",
    "counts": {
      "before": {
        "a2": 376
      },
      "after": {
        "a2": 376
      }
    }
  },
  "release-a2-312-webgl.webp": {
    "box": [
      303,
      207,
      21,
      48
    ],
    "victim": "c7",
    "counts": {
      "before": {
        "c5": 286,
        "c7": 144
      },
      "after": {
        "c5": 286,
        "c7": 144
      }
    }
  },
  "release-a2-312-canvas.webp": {
    "box": [
      303,
      207,
      21,
      48
    ],
    "victim": "c7",
    "counts": {
      "before": {
        "c5": 235,
        "c7": 127
      },
      "after": {
        "c5": 235,
        "c7": 127
      }
    }
  },
  "release-c5-312-webgl.webp": {
    "box": [
      316,
      134,
      14,
      49
    ],
    "victim": null,
    "counts": {
      "before": {
        "a2": 152
      },
      "after": {
        "a2": 152
      }
    }
  },
  "release-c5-312-canvas.webp": {
    "box": [
      316,
      134,
      14,
      48
    ],
    "victim": null,
    "counts": {
      "before": {
        "a2": 139
      },
      "after": {
        "a2": 139
      }
    }
  },
  "release-a2-313-webgl.webp": {
    "box": [
      303,
      207,
      21,
      48
    ],
    "victim": "c5",
    "counts": {
      "before": {
        "c5": 342,
        "c7": 110
      },
      "after": {
        "c5": 342,
        "c7": 110
      }
    }
  },
  "release-a2-313-canvas.webp": {
    "box": [
      303,
      207,
      21,
      48
    ],
    "victim": "c5",
    "counts": {
      "before": {
        "c5": 305,
        "c7": 93
      },
      "after": {
        "c5": 305,
        "c7": 93
      }
    }
  },
  "release-c5-313-webgl.webp": {
    "box": [
      316,
      134,
      14,
      49
    ],
    "victim": "a2",
    "counts": {
      "before": {
        "a2": 368
      },
      "after": {
        "a2": 368
      }
    }
  },
  "release-c5-313-canvas.webp": {
    "box": [
      316,
      134,
      14,
      48
    ],
    "victim": "a2",
    "counts": {
      "before": {
        "a2": 359
      },
      "after": {
        "a2": 359
      }
    }
  },
  "parked-a2-313-webgl.webp": {
    "box": [
      304,
      206,
      20,
      48
    ],
    "victim": "c7",
    "counts": {
      "before": {
        "c5": 279,
        "c7": 97
      },
      "after": {
        "c5": 279,
        "c7": 97
      }
    }
  },
  "parked-a2-313-canvas.webp": {
    "box": [
      304,
      207,
      19,
      46
    ],
    "victim": "c7",
    "counts": {
      "before": {
        "c5": 237,
        "c7": 92
      },
      "after": {
        "c5": 237,
        "c7": 92
      }
    }
  },
  "parked-c5-313-webgl.webp": {
    "box": [
      316,
      134,
      14,
      48
    ],
    "victim": null,
    "counts": {
      "before": {
        "a2": 226
      },
      "after": {
        "a2": 226
      }
    }
  },
  "parked-c5-313-canvas.webp": {
    "box": [
      317,
      135,
      13,
      47
    ],
    "victim": null,
    "counts": {
      "before": {
        "a2": 172
      },
      "after": {
        "a2": 172
      }
    }
  },
  "parked-a2-314-webgl.webp": {
    "box": [
      303,
      206,
      21,
      48
    ],
    "victim": "c5",
    "counts": {
      "before": {
        "c5": 362,
        "c7": 95
      },
      "after": {
        "c5": 362,
        "c7": 95
      }
    }
  },
  "parked-a2-314-canvas.webp": {
    "box": [
      304,
      206,
      20,
      48
    ],
    "victim": "c5",
    "counts": {
      "before": {
        "c5": 331,
        "c7": 87
      },
      "after": {
        "c5": 331,
        "c7": 87
      }
    }
  },
  "parked-c5-314-webgl.webp": {
    "box": [
      316,
      134,
      14,
      49
    ],
    "victim": "a2",
    "counts": {
      "before": {
        "a2": 406
      },
      "after": {
        "a2": 406
      }
    }
  },
  "parked-c5-314-canvas.webp": {
    "box": [
      317,
      135,
      13,
      47
    ],
    "victim": "a2",
    "counts": {
      "before": {
        "a2": 394
      },
      "after": {
        "a2": 394
      }
    }
  }
};
const controls = ["line", "strip", "engine"].map(byId);
const names = {before: "Նախկին", after: "Նոր"};
function showTest() {
  const [line, strip, engine] = controls.map(el => el.value);
  const name = line + "-" + engine + ".webp";
  const {box, counts, victim} = observations[name];
  const [x, y, width, height] = box || [320, 180, 0, 0];
  const left = Math.max(0, Math.min(480, Math.round(x + width / 2) - 80));
  const portion = {top: 0, middle: .5, bottom: 1}[strip];
  const start = height < 40 ? y + height / 2 - 20 : y + portion * (height - 40);
  const top = Math.max(0, Math.min(320, Math.round(start)));
  byId("distance").textContent = victim ? "Հարվածը ստանում է " + victim.toUpperCase() + "-ը։" : "Այս քայլին հարված չի գրանցվել։";
  ["before", "after"].forEach(side => {
    const img = byId("test-" + side);
    const context = byId("detail-" + side).getContext("2d");
    byId("label-" + side).textContent = names[side] + " · " + Object.entries(counts[side]).map(([id,n]) => id.toUpperCase() + "՝ " + n).join(" · ") + " պիքսել";
    img.alt = names[side] + " · " + controls[0].selectedOptions[0].textContent + " · " + engine;
    const src = "edges/photos/" + side + "/" + name;
    img.onload = () => context.drawImage(img, left, top, 160, 40, 0, 0, 160, 40);
    if (img.getAttribute("src") !== src) img.src = src;
    else if (img.complete && img.naturalWidth) img.onload();
  });
}
for (const control of controls) control.onchange = showTest;
showTest();
