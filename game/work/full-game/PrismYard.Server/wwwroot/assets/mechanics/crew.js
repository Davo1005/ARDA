// Metres. Ground Y=0, forward +Z. Pivots are offsets from the parent joint.
// A parent's transform is inherited before the child's translation and rotation.
// See the exported crewModels and sampleCrewPose below for mesh and pose data.
import {box, face, mesh, strut} from '../depot/geometry.js';
import {getWayfinderModel} from './wayfinder.js';

const swatches = {
  fitter: {
    cloth: '#263f53', folds: '#324e63', panel: '#546e77', trim: '#c7c8b5',
    trousers: '#344955', stitch: '#91ada7', strap: '#574337', leather: '#795743',
    skin: '#ac7050', lightSkin: '#be8462', hair: '#342723', lid: '#57777e',
    lining: '#152832', boot: '#3b342e', glove: '#795e49'
  },
  signal: {
    cloth: '#915f3f', folds: '#a17554', panel: '#bb9466', trim: '#dbd3b1',
    trousers: '#47504a', stitch: '#c6b294', strap: '#463931', leather: '#6d4d33',
    skin: '#be8a68', lightSkin: '#c99979', hair: '#443a33', lid: '#dfcc9a',
    lining: '#3a372f', boot: '#483a2f', glove: '#594a3d'
  }
};

// Each elliptical section is [height, half width, half depth, fore/aft offset].
// Neighbouring sections share vertices so sleeves and trouser legs taper continuously.
function tailor(part, material, sections, sides = 12, centerX = 0) {
  const rings = sections.map(([height, width, depth, offset = 0]) => {
    const ring = [];
    for (let i = 0; i < sides; i++) {
      const angle = (i + 0.5) * 2 * Math.PI / sides;
      ring.push(part.vertices.length);
      part.vertices.push([centerX + width * Math.sin(angle), height, offset + depth * Math.cos(angle)]);
    }
    return ring;
  });
  part.faces.push({material, indices: [...rings[0]].reverse()});
  for (let j = 1; j < rings.length; j++) {
    for (let i = 0; i < sides; i++) {
      const next = (i + 1) % sides;
      part.faces.push({material, indices: [rings[j - 1][i], rings[j - 1][next], rings[j][next], rings[j][i]]});
    }
  }
  part.faces.push({material, indices: rings[rings.length - 1]});
}

// Raised fabric patches stay legible from either end of the main passage.
function teamPatch(part, team, z, centerY, radius) {
  if (!team) return;
  const front = Math.sign(z);
  const shape = team === 'cyan' ? [[0,1],[-1,0],[0,-1],[1,0]] : [[0,1],[-1,-0.75],[1,-0.75]];
  for (const [material, size, standOff] of [['badgeBorder',1,0],['teamInk',0.76,0.002]]) {
    const corners = shape.map(([x, y]) => [x * radius * size, centerY + y * radius * size, z + standOff * front]);
    face(part, material, front > 0 ? corners : corners.reverse());
  }
}

function sewTorso(part, modelId, team) {
  const fitter = modelId === 'fitter';
  const shoulder = fitter ? 0.236 : 0.252;
  tailor(part, 'cloth', [[0.006,.167,.119],[.095,.182,.126],[.262,shoulder-.012,.143],
    [.366,shoulder,.124],[.412,.147,.098]], 16);
  tailor(part, 'panel', [[.286,shoulder,.143],[.36,shoulder+.003,.128],[.395,.169,.115]], 16);
  tailor(part, 'folds', [[.004,.17,.124],[.027,.174,.126]]);
  tailor(part, 'lining', [[.385,.106,.094],[.435,.091,.086]]);
  // A trouser belt carries real silhouette details at hip height.
  tailor(part, 'strap', [[.062,.18,.135],[.1,.183,.137]], 16);
  box(part,'metal',0,.082,.138,.053,.03,.012);
  box(part,'leather',-.174,.056,-.008,.089,.125,.088);
  box(part,'strap',-.181,.095,-.008,.092,.043,.094);
  if (fitter) {
    box(part,'panel',-.095,.205,.132,.126,.102,.016);
    box(part,'folds',-.095,.249,.14,.13,.026,.012);
    for (const x of [-.117,-.092]) box(part,'metal',x,.261,.143,.009,.041,.009);
    // A ratchet handle and socket hang in the side belt loop.
    strut(part,'metal',[.177,.106,.046],[.213,-.04,.021],.019);
    box(part,'metal',.178,.115,.047,.037,.027,.034);
  } else {
    for (const side of [-1,1]) {
      strut(part,'stitch',[side*.204,.35,.087],[side*.124,.117,.109],.027,.015);
      box(part,'leather',side*.136,.077,.102,.078,.104,.055);
    }
    strut(part,'metal',[.177,.014,.02],[.213,.132,.02],.014);
    strut(part,'lining',[.177,.014,.02],[.19,-.046,.024],.023);
    strut(part,'metal',[.184,.032,.02],[.162,.127,.03],.012);
  }
  teamPatch(part,team,.145,.312,.096);
  teamPatch(part,team,-.145,.286,.108);
}

function makeHead(part, modelId) {
  tailor(part,'skin',[[-.026,.062,.062],[.052,.067,.071]]);
  tailor(part,'skin',[[.034,.052,.069,.016],[.064,.082,.087,.013],
    [.119,.099,.099,.005],[.181,.105,.096],[.224,.09,.087],[.252,.062,.058]],16);
  for (const side of [-1,1]) {
    tailor(part,'lightSkin',[[.092,.012,.018],[.114,.021,.024],[.141,.016,.021]],8,side*.097);
    box(part,'hair',side*.045,.156,.096,.046,.009,.008);
    box(part,'eye',side*.045,.141,.099,.029,.009,.009);
  }
  // A tapered nose and inset jaw create a recognisable three-quarter profile.
  tailor(part,'lightSkin',[[.09,.016,.014,.105],[.103,.025,.023,.109],[.15,.011,.012,.097]],8);
  box(part,'lip',0,.075,.094,.052,.008,.007);
  if (modelId === 'fitter') {
    tailor(part,'hair',[[.052,.068,.063,-.061],[.113,.088,.064,-.053],[.172,.096,.062,-.053]]);
    tailor(part,'hair',[[.047,.039,.034,-.11],[.076,.054,.049,-.123],[.113,.038,.04,-.112]]);
    tailor(part,'lid',[[.169,.116,.114],[.194,.118,.118],[.221,.105,.105,-.009],[.243,.075,.073,-.015]],16);
    tailor(part,'lining',[[.169,.114,.149,.026],[.179,.118,.151,.027]],16);
    box(part,'trim',0,.198,.113,.046,.013,.008);
  } else {
    for (const side of [-1,1]) box(part,'hair',side*.094,.135,-.009,.014,.042,.061);
    box(part,'hair',0,.086,.102,.056,.011,.009);
    tailor(part,'lid',[[.172,.128,.143,.006],[.183,.133,.149,.008],[.194,.114,.117],
      [.244,.105,.106],[.273,.073,.079],[.283,.043,.051]],16);
    box(part,'panel',0,.258,.006,.039,.052,.16);
    box(part,'lining',0,.20,.11,.064,.039,.014);
    box(part,'ivory',0,.20,.12,.042,.021,.008);
  }
}

function makeArm(add, side, modelId, team) {
  const fitter = modelId === 'fitter';
  const suffix = side < 0 ? 'L' : 'R';
  const upper = add('upperArm'+suffix,'torso',[side*(fitter ? .223 : .238),.402,0]);
  tailor(upper,'cloth',[[-.273,.06,.062],[-.213,.069,.071],[-.069,.085,.089],[.013,.083,.081],[.052,.054,.058]]);
  tailor(upper,team ? 'teamInk' : 'panel',[[-.094,.083,.089],[-.055,.087,.092]]);
  const forearm = add('forearm'+suffix,'upperArm'+suffix,[0,-.266,0]);
  if (fitter) {
    tailor(forearm,'folds',[[-.226,.043,.05],[-.176,.051,.059],[-.079,.065,.07],[.017,.061,.063]]);
    tailor(forearm,'trim',[[-.188,.053,.06],[-.172,.054,.061]]);
  } else {
    tailor(forearm,'skin',[[-.226,.039,.043],[-.151,.048,.053],[-.052,.061,.064],[.019,.06,.061]]);
    tailor(forearm,'folds',[[-.082,.065,.068],[-.043,.069,.071],[.018,.065,.068]]);
  }
  const hand = add('hand'+suffix,'forearm'+suffix,[0,-.224,0]);
  tailor(hand,'glove',[[-.105,.032,.037,.011],[-.075,.047,.049,.007],[-.022,.048,.052],[.015,.044,.048]]);
  tailor(hand,'glove',[[-.087,.018,.019,.043],[-.043,.025,.024,.038]],8,-side*.029);
}

function makeLeg(add, side, modelId, thighLength, shinLength) {
  const suffix = side < 0 ? 'L' : 'R';
  const thigh = add('thigh'+suffix,'root',[side*.101,0,0]);
  tailor(thigh,'trousers',[[-thighLength-.012,.075,.077],[-thighLength+.095,.089,.092],
    [-.105,.101,.113],[.032,.094,.104]]);
  if ((modelId === 'fitter') === (side < 0)) {
    box(thigh,'folds',side*.083,-.206,.012,.042,.144,.099);
    box(thigh,'cloth',side*.093,-.153,.012,.034,.037,.109);
  }
  const shin = add('shin'+suffix,'thigh'+suffix,[0,-thighLength,0]);
  tailor(shin,'trousers',[[-shinLength+.036,.061,.064],[-shinLength+.108,.065,.072],
    [-.15,.079,.087,-.012],[.016,.074,.077]]);
  box(shin,'folds',0,-.042,.068,.094,.092,.024);
  tailor(shin,'trim',[[-shinLength+.096,.067,.076],[-shinLength+.115,.067,.077]]);
  const foot = add('foot'+suffix,'shin'+suffix,[0,-shinLength,0]);
  tailor(foot,'boot',[[-.089,.069,.137,.044],[-.066,.074,.144,.047],[-.035,.072,.132,.046],
    [.008,.065,.086,.003],[.073,.062,.069,-.001]],12);
  tailor(foot,'sole',[[-.101,.071,.141,.045],[-.084,.074,.144,.046]],12);
  for (const y of [-.026,-.01,.006]) box(foot,'stitch',0,y,.091-y*.6,.056,.006,.009);
}

function makeCrew(modelId, team) {
  const fitter = modelId === 'fitter';
  const colors = {...swatches[modelId],metal:'#aab0a8',ivory:'#e7dfbe',eye:'#302b2c',
    lip:'#81594c',sole:'#292c2b',badgeBorder:'#1a252b',teamInk:team === 'cyan' ? '#55f1e5' : '#ffb140'};
  const materials = Object.fromEntries(Object.entries(colors).map(([key,color]) => [key,{color}]));
  const parts = [];
  function add(id,parent,pivot) {
    const model = mesh(modelId+'-'+id);
    parts.push({id,parent,pivot,mesh:model});
    return model;
  }
  const thighLength = fitter ? .419 : .44;
  const shinLength = fitter ? .389 : .406;
  const hip = add('root',null,[0,thighLength+shinLength+.101,0]);
  tailor(hip,'trousers',[[-.077,.151,.101],[-.025,.181,.119],[.08,.168,.111]]);
  const chest = add('torso','root',[0,.047,0]);
  sewTorso(chest,modelId,team);
  for (const vertex of chest.vertices) vertex[1] *= 1.2;
  makeHead(add('head','torso',[0,.503,0]),modelId);
  for (const side of [-1,1]) {
    makeArm(add,side,modelId,team);
    makeLeg(add,side,modelId,thighLength,shinLength);
  }
  return {modelId,team,materials,parts};
}

const wardrobe = Object.fromEntries(Object.keys(swatches).map(modelId => [modelId,{
  cyan: makeCrew(modelId,'cyan'), amber: makeCrew(modelId,'amber'), neutral: makeCrew(modelId,null)
}]));

// An unassigned preview keeps the outfit and omits both team badges.
export function getCrewModel(modelId, team = null) {
  if (modelId === 'wayfinder') return getWayfinderModel(team);
  return wardrobe[modelId]?.[team ?? 'neutral'];
}

export const crewModels = {cyan:getCrewModel('fitter','cyan'), amber:getCrewModel('signal','amber')};

// Signed X flexion swings limbs fore/aft. Root facing comes exclusively from
// the server yaw, so a standing turn does not start a walking cycle.
export function sampleCrewPose(team, timeSeconds = 0, phaseRadians = 0, stride01 = 0) {
  const gait = Math.max(0,Math.min(stride01,1));
  const breath = Math.sin(timeSeconds*1.8+(team === 'cyan' ? .4 : 1.6));
  const swing = Math.sin(phaseRadians);
  const pose = {
    root:[0,0,0],
    torso:[.014+.009*breath, .048*swing*gait, .012*swing*gait],
    head:[-.012-.006*breath,-.035*swing*gait,0]
  };
  for (const side of [-1,1]) {
    const suffix = side < 0 ? 'L' : 'R';
    const step = side*swing*gait;
    const knee = Math.max(0,side*Math.cos(phaseRadians))*.62*gait;
    pose['thigh'+suffix]=[-step*.56,0,0];
    pose['shin'+suffix]=[knee,0,0];
    pose['foot'+suffix]=[step*.56-knee,0,0];
    pose['upperArm'+suffix]=[step*.45-.038,0,side*(.084+.014*gait)];
    pose['forearm'+suffix]=[-.15-Math.max(0,-step)*.21-.008*breath,0,0];
    pose['hand'+suffix]=[.022,0,0];
  }
  return pose;
}

