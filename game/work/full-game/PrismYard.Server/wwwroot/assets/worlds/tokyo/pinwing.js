import { face } from "../../depot/geometry.js";

// The market runners stitch two rows of folded kingfisher feathers onto their
// rain capes. The outer braid shows the crew colour from either side of a post.
const dyes = {
  pinwingInk:   {color:"#142837"},
  pinwingTeal:  {color:"#175469"},
  pinwingBlue:  {color:"#28839a"},
  pinwingGold:  {color:"#d49a52"},
  pinwingIvory: {color:"#ffebbe"}
};

function shoulder(mesh, side) {
  // Sections run from the neck outwards. Each fold has its own ridge and
  // slopes to both faces of the cloak, with a contrasting turned-under edge.
  function pleat(rows, shades) {
    const rings = rows.map(([x,y,depth,drop]) => [
      [side*x,y-drop,-depth], [side*x,y,0], [side*x,y-drop,depth],
      [side*x,y-drop-.018,depth*.92], [side*x,y-drop-.018,-depth*.92]
    ]);
    const sew = (ink, points) => face(mesh,ink,side < 0 ? points : points.reverse());
    sew("pinwingInk",rings[0].slice());
    for (let i=1; i<rings.length; i++) {
      const a=rings[i-1], b=rings[i];
      for (let j=0; j<5; j++) {
        const k=(j+1)%5;
        const ink=j<2 ? shades[i-1] : j===3 ? "pinwingInk" : "pinwingGold";
        sew(ink,[a[j],b[j],b[k],a[k]]);
      }
    }
    sew("pinwingInk",rings.at(-1).slice().reverse());
  }

  pleat([[.221,.400,.123,.066],[.343,.327,.114,.069],
         [.395,.240,.080,.084],[.422,.200,.040,.075]],
        ["pinwingInk","pinwingBlue","teamInk"]);
  pleat([[.156,.461,.091,.058],[.280,.424,.142,.087],
         [.367,.394,.107,.091],[.391,.382,.088,.084],
         [.419,.362,.052,.096],[.437,.326,.018,.076]],
        ["pinwingTeal","pinwingBlue","pinwingIvory","teamInk","teamInk"]);
}

// Dress a copy before the vest and held item are attached. Shared avatars,
// their joint pivots, the preview and the pulse origin all stay untouched.
export function marketMantle(model) {
  if (!model.team) return model;
  const parts = model.parts.map(part => {
    if (part.id !== "torso") return part;
    const mesh = {...part.mesh, vertices:part.mesh.vertices.slice(), faces:part.mesh.faces.slice()};
    shoulder(mesh,-1);
    shoulder(mesh,1);
    return {...part,mesh};
  });
  return {...model,materials:{...model.materials,...dyes},parts};
}
