// Rebuild the offline atlas after collecting server and browser receipts.
import {readFileSync,writeFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {strict as assert} from "node:assert";
import {sectors} from "../work/full-game/PrismYard.Server/wwwroot/assets/sector-profiles.js";

const base=new URL("../verification/arda-worlds/frontlines/",import.meta.url);
const read=name=>JSON.parse(readFileSync(new URL(name+".json",base),"utf8"));
const web=read("webgl").sectors,cpu=read("fallback").sectors,lighting=read("lighting");
const bots=read("bot-navigation"), tactics=read("tactics"),balance=read("balance");
const layout=readFileSync(new URL("../work/full-game/PrismYard.Server/wwwroot/assets/frontlines.json",import.meta.url));
const geometry=JSON.parse(layout), sha=createHash("sha256").update(layout).digest("hex");
for(const digest of [bots.sectorGeometrySha256,tactics.sha256,balance.layoutSha256])assert.equal(digest,sha);
const count=Object.keys(sectors).length;
assert.equal(count,24);
assert.equal(bots.failures.length,0);
assert.equal(tactics.spawnPositionsChecked,384);
assert.equal(tactics.teamTraversals,48);
const n=value=>String(value).padStart(2,"0");
const median=values=>{
  const sorted=[...values].sort((a,b)=>a-b),middle=(sorted.length-1)/2;
  return Number(((sorted[Math.floor(middle)]+sorted[Math.ceil(middle)])/2).toFixed(2));
};
const escape=text=>text.replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;");
const total=balance.totals;
const cards=[],rows=[];
let draws=0,reference=0;
for(const [world,sector] of Object.entries(sectors)){
  const graphic=lighting.worlds.find(row=>row.world===world);
  const nav=bots.worlds.find(row=>row.world===world);
  const test=balance.sectors.find(row=>row.world===world);
  const shot=web[world],pic=shot.comparison;
  const deck=geometry[world].walkSurfaces[1];
  const barriers=geometry[world].cover.length;
  assert.equal(sector.name,shot.name);
  assert.equal(nav.teamSeats,16);
  assert(nav.reachableCover&&nav.stalledRouteReplans&&nav.alternateLaneCells>0);
  assert.equal(nav.deckRays,4);
  for(const revision of [graphic.revision,nav.mapRevision,cpu[world].revision])assert.equal(shot.revision,revision);
  assert.notEqual(shot.beforeRevision,shot.revision);
  assert.equal(shot.weather,sector.weather);
  assert(readFileSync(new URL(pic,base)).length>4000);
  for(const heading of graphic.headings){
    assert.equal(heading.culledPixelDifferences+heading.cachedPixelDifferences,0);
    draws+=heading.draws;reference+=heading.unculledDraws;
  }
  const [cyan,amber]=test.deckRouteM.map(group=>group[1]);
  const [old,,current]=test.openingPairs;
  const id=n(cards.length+1);
  const path=deck.axis==="x"?"east–west":"north–south";
  const heading=id+"  /  "+sector.name;
  const stats=[[deck.startY+" m",path+" deck"],[barriers,"new solids"],[old+" → "+current,"openings of 64"],
    [cyan+" / "+amber+" m","Cyan / Amber median"],[nav.traversals,"bot routes passed"]];
  cards.push(`<article id="s${id}" hidden>
<header><h2>${escape(heading)}</h2><span>${sector.weather}</span></header>
<p class="brief">${escape(sector.dispatch)}</p>
<a href="${pic}"><img width="1602" height="500" loading="lazy" src="${pic}" alt="${escape(sector.name)} from the same player position before and after the change"></a>
<dl>${stats.map(([a,b])=>"<div><dt>"+escape(b)+"</dt><dd>"+a+"</dd></div>").join("")}</dl>
<p>${escape(test.strength)} <b>Watch for</b> · ${escape(test.risk)}</p>
</article>`);
  rows.push(`| [${sector.name}](${pic}) | ${sector.dispatch} | ${sector.weather}, ${path} ${deck.startY} m | ${barriers} | ${old} → ${current} | ${cyan} / ${amber} | ${nav.traversals} | ${test.risk} |`);
}
const pct=((1-draws/reference)*100).toFixed(1);
const intro=`# ARDA · Frontlines

Open the [offline comparison viewer](index.html) or use the sector names below to see both frames. Each pair shows the same eye position, heading, field of view and 800 × 450 viewport in the prior release (568ef29) and this build. In the game, select a sector, open **Explore world**, then choose **Visit front line**. The journal retains its historical labels and destinations.

## Sector review

Each sector retains its authored rooms and routes. An improvised station faces autonomous equipment. The story describes the two sides. Each raised crossing has two ramps, plus a tested ground route. Solids count the two stations and any new protective screens. Openings count unobstructed shots between 64 opposing starting pairs before and after the change. Route medians give metres from the eight starting slots on each side to the deck. Each bot trip uses actual server movement.

| Same-view comparison | Field report | Weather and deck | Solids | Openings | Cyan / Amber (m) | Bot trips | Remaining risk |
|---|---|---|---:|---:|---:|---:|---|
${rows.join("\n")}

## Verification and limits

- [Team movement](tactics.json) covers ${tactics.coverObjects} added solids, ${tactics.walkSurfaces} floor sections, 48 team traversals, 384 spawn seats, 224 landmark traversals, 10 furnished homes and 19 guided walks. Legacy corridors and base map files remain in place. Outlying towers and service buildings are skyline scenery beyond the playable boundary.
- [Balance](balance.json) counts ${total.openingPairsBase} direct pairs before and ${total.openingPairsFinal} after across 1,536 pairings. The largest remaining median gap to a deck is ${total.maximumFinalMedianDeckGapM} m. Path length and visibility help identify risk. Win rates, camping and player perception still need human matches with teams switching sides.
- [Navigation](bot-navigation.json) covers ${bots.traversals.toLocaleString("en-US")} simulated trips and ${bots.liveRooms.length} short in-process rooms. A 40 cm ground graph routes to designated rooms, spawns, decks and objectives. Cover, replanning, recovery and 96 sector pulse tests are included. Tests sample destinations and routes. They cannot rule out a snag at every point. Old barrier hit rules are retained. New solids and ramps have height-aware traces.
- [WebGL](webgl.json) and [Canvas fallback](fallback.json) both rendered all sectors. [Lighting checks](lighting.json) compared 48 views with and without culling. The same pixels required ${draws} static draws versus ${reference} with culling disabled (${pct}% fewer). The settled-camera cache skips geometry draws for an unchanged view without actors or live effects. Median camera sweep times were ${median(Object.values(web).flatMap(s=>s.times))} ms in WebGL and ${median(Object.values(cpu).flatMap(s=>s.times))} ms in software. These short local timings include a canvas readback. GPU drivers, long matches, network latency and low-end phones need separate measurements.
- The existing low-poly renderer uses surface grain, roughness and highlights, a static sun visibility map, local contact shading, rain tint, emissive surfaces, a depth-tested service hologram and distance haze. It does not compute full global illumination, ray-traced reflections or volumetric fog. The fallback has simpler lighting. Motion reduction disables airborne particles and holograms. High, Balanced and Low adjust shading and effects without changing collision or visibility of cover.
- [Audio](audio.json) is opt-in for machinery and weather, separately for local footsteps. The sample walk checks the weather filter, stereo position, step surfaces, room return, cue ducking, mute and background-tab cutoff. The engine synthesizes these sounds and uses a short delay for interiors. The acoustic test samples one exterior and hall. All new meshes, effects and synthesized sounds were created for this project.

## Repeat the checks

Publish the prior and current server to separate directories. Run each on a distinct loopback port with isolated storage. Use the project’s browser QA environment with Playwright and Chrome. From the repository root, replace the example publication directories and URLs with the two builds. The balance command produces raw measurements. The annotated balance and tactics files also include notes from review.

\`\`\`text
dotnet run -c Release --project game/work/full-game/checks/CityDistrictRoutes -- --frontlines CURRENT
dotnet run -c Release --project game/work/full-game/checks/CityDistrictRoutes -- --balance PRIOR CURRENT raw-balance.json
node game/work/full-game/checks/CityDistrictRoutes/frontline-walks.mjs CURRENT/wwwroot
dotnet run -c Release --project game/qa/BotNavigationChecks -- CURRENT/wwwroot bot-check.json
python game/qa/frontline_render_check.py CURRENT_URL PRIOR_URL OUTPUT
python game/qa/frontline_lighting_check.py CURRENT_URL --output OUTPUT/lighting.json
python game/qa/frontline_audio_check.py CURRENT_URL --output OUTPUT/audio.json --waiting-room
python game/qa/world_link_check.py CURRENT_URL
\`\`\`
`;
writeFileSync(new URL("README.md",base),intro);
const options=Object.values(sectors).map((s,index)=>`<option value="s${n(index+1)}">${n(index+1)} · ${escape(s.name)}</option>`).join("");
const page=`<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARDA / Frontlines · Field review</title>
<style>
*{box-sizing:border-box}
html{color-scheme:dark;background:#0e161c;color:#e6eef1;font:16px/1.5 system-ui,sans-serif}
body{max-width:1650px;margin:auto;padding:clamp(14px,3vw,48px)}
nav,header,form{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
nav{border-bottom:1px solid #38505d;padding:0 0 20px;margin-bottom:24px}
h1,header span,b{font:700 13px/1.5 ui-monospace,monospace;text-transform:uppercase;letter-spacing:.1em;color:#8fe6cf}
h1{margin:0;font-size:15px}
h2{font-size:clamp(23px,3.4vw,48px);line-height:1.16;letter-spacing:-.04em;margin:0}
p{max-width:81ch;color:#c0cfd8}.brief{font-size:clamp(16px,1.5vw,21px);margin-bottom:24px}
button,select{background:#1b2a33;border:1px solid #4a626f;color:#fcfcf5;cursor:pointer;min-height:44px;border-radius:5px;padding:0 14px;font:600 15px system-ui}
select{min-width:0;max-width:100%;flex:1}
form{flex-wrap:nowrap;max-width:100%}
button:hover,select:hover{background:#263e47}
:focus-visible{outline:2px solid #8fe6cf;outline-offset:3px}
img{width:100%;height:auto;display:block;border-radius:5px}
dl{display:flex;gap:14px 32px;flex-wrap:wrap;margin:22px 0}
dl div{display:flex;flex-direction:column-reverse;min-width:125px}
dt{color:#a4bcc8;font-size:13px}dd{font-size:clamp(18px,1.7vw,24px);font-weight:600;margin:0;font-variant-numeric:tabular-nums}
footer{border-top:1px solid #38505d;padding-top:16px;margin-top:24px;color:#adc1cd;font-size:14px}
a{color:#89e6d7}
@media(max-width:740px){form{width:100%}article>a{display:block;overflow:auto}img{width:196%;max-width:none}button{padding:0 10px}}
</style>
<nav><h1>ARDA / Frontlines · 24 sectors</h1>
<form onsubmit="return false"><button type="button" aria-label="Previous sector" id="back">←</button>
<select aria-label="Sector" id="sector">${options}</select><button type="button" id="next" aria-label="Next sector">→</button></form></nav>
<main aria-live="polite">${cards.join("\n")}</main>
<footer>Each pair shows the same view. Open a frame for full size. Openings count clear shots across 64 opposing start pairs.
Median distances measure each team’s route to the deck. The tests used automated players. <a href="README.md">All results and limitations</a></footer>
<script>
const menu=document.querySelector("#sector"),articles=Array.from(document.querySelectorAll("article"));
function render(){
  const index=Math.max(0,articles.findIndex(card=>"#"+card.id===location.hash));
  menu.selectedIndex=index;
  articles.forEach((card,i)=>card.hidden=i!==index);
}
function step(direction){location.hash=articles[(menu.selectedIndex+direction+articles.length)%articles.length].id}
document.querySelector("#back").onclick=()=>step(-1);
document.querySelector("#next").onclick=()=>step(1);
menu.onchange=()=>step(0);
window.onhashchange=render;
window.onkeydown=event=>{
  if(event.target===menu||event.altKey||event.ctrlKey||event.metaKey)return;
  if(event.key==="ArrowLeft"||event.key==="ArrowRight"){event.preventDefault();step(event.key==="ArrowLeft"?-1:1);}
};
render();
</script></html>
`;
writeFileSync(new URL("index.html",base),page);
console.log({count,draws,reference,pct});
