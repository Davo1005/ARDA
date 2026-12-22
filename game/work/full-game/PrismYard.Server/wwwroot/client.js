import {connectExhibitSwitch,showExhibit} from "./exhibit-switch.js";
import {connectPlateExposure} from "./plate-exposure.js";
import {connectPinnedPostcards} from "./pinned-postcards.js";
import { ArenaView } from "./arena.js";
import { drawScopeGlass } from "./long-emitter-feedback.js";
import { connectExploreTouch, connectExploreDragLook } from "./explore-touch.js";
import {connectFieldJournal} from "./field-journal.js";
import {connectCityWalk} from "./city-walk-guide.js";
import {atDestinationBlind,locatePostcardPlaces} from "./postcard-places.js";
import {connectJournalPhotoViewer} from "./journal-photo-viewer.js";
import {connectSectorAtlas} from "./sector-atlas.js";
import {connectExplorePostcard} from "./explore-postcard.js";
import { mountPanorama } from "./assets/arda/main-menu/panorama.js";
import { lobbyLandmarkPose } from "./assets/lobby-look/landmark-poses.js";
import { prepareLobbyReturn } from "./assets/lobby-look/world-stage.js";
import { renderModes } from "./assets/arda/mode-picker.js";
import { mountRankedRating } from "./assets/arda/ranked/rating.js";
import { mountArdaPass } from "./assets/arda/pass/pass.js";
import { RemotePlayers } from "./rival-motion.js";
import { connectLoadout } from "./loadout-hud.js";
import { HeldTrigger } from "./held-trigger.js";
import { zoneResultReason } from "./zone-hud.js";
import { connectObjectiveHud } from "./objective-renderer.js";
import { deviceSkin } from "./device-ui.js";
import { playableTiles, defaultWeaponSlot, knifeSlot, scopeSlot, isFirearm } from "./assets/loadout/ui/device-tiles.js";
import { renderLobbyWeaponIcons } from "./assets/loadout/ui/lobby-weapons.js";
import { GameAudio } from "./game-audio.js";
import { DeviceImpacts } from "./device-impacts.js";
import { updateRosterReport } from "./roster-report.js";
import { initGameReconnect, isConfirmedBanClose } from "./game-reconnect.js";

import {stanceKeys, crouchHeld, sprintHeld, connectMatchTouch, createTouchActions} from "./movement-stance.js";

const element=id=>document.getElementById(id);
const canvas=element("arena-view"), manual=element("manual");
const touchScope=element("touch-scope");
const hasTouch=navigator.maxTouchPoints>0;
let touchLook=null;
const manualReturn=element("manual-return");
let manualOpener=null;
const form=element("join-form"), nameField=element("player-name"), roomField=element("room-code");
const rankedRating=mountRankedRating();
mountArdaPass(element("arda-pass"));
const joinLabel=element("join").firstElementChild;
const postRoundShop=element("post-round-shop"), shopFrame=element("post-round-shop-frame");
joinLabel.setAttribute("aria-live","polite");
const roomShare=element("room-share"), roomLink=element("room-link"), copyStatus=element("copy-room-status");
const practiceButton=element("practice-bot"), practiceStatus=element("practice-status");
const practiceCommand="bot add 1";
const roomNotice=element("room-notice");
const friendSeatButton=element("open-friend-seat"), removeBotCommand="bot remove 1";
let seatRemoval=null, fullRoomError=null;
let botCommandSource=null, pendingPractice=null, practiceNoticeTimer=null;
const validRoomCode=room=>typeof room==="string"&&/^[A-Za-z0-9-]{1,16}$/.test(room);
const accountDraftKey="prism-yard.lobby-account-draft";
function takeAccountReturn(fromHistory){
  let draft=null;
  try{
    const saved=sessionStorage.getItem(accountDraftKey);
    sessionStorage.removeItem(accountDraftKey);
    if(saved)draft=JSON.parse(saved);
  }catch{}
  const url=new URL(location.href);
  const backLink=url.hash==="#account-return";
  const entryState={...history.state};
  const backToOpener=fromHistory && entryState.lobbyAccountOpener===true;
  const restoring=(backToOpener || (backLink && !url.searchParams.has("room"))) &&
    typeof draft?.name==="string" && typeof draft.room==="string";
  if(backLink || entryState.lobbyAccountOpener){
    delete entryState.lobbyAccountOpener;
    if(backLink)url.hash="";
    if(restoring && backLink && draft.invite && validRoomCode(draft.room)){
      url.searchParams.set("room",draft.room.toUpperCase());
      if(typeof draft.invite.world==="string")url.searchParams.set("world",draft.invite.world);
    }
    history.replaceState(entryState,"",url);
  }
  return restoring?draft:null;
}
const accountReturn=takeAccountReturn(performance.getEntriesByType("navigation")[0]?.type==="back_forward");
const inviteParams=new URLSearchParams(location.search);
const inviteRooms=inviteParams.getAll("room");
const inviteWorlds=inviteParams.getAll("world");
const linkedWorld=inviteRooms.length===0 && inviteWorlds.length===1 ? inviteWorlds[0] : null;
const inviteRoom=inviteRooms.length===1&&validRoomCode(inviteRooms[0])?inviteRooms[0].toUpperCase():null;
if(inviteRoom)roomField.value=inviteRoom;
const worldField=element("world"), sizeField=element("team-size"), outfits=element("outfit");
const outfitLabels=new Map(Array.from(outfits.querySelectorAll('input[name="modelId"]'),
  radio=>[radio.value,radio.labels[0].textContent.trim()]));
const selectedModel=()=>form.elements.namedItem("modelId").value;
const defaultConfig={world:"depot",teamSize:1,mode:"classic"};
const modeField=element("game-mode"), modeHint=element("mode-hint");
const zoneWorlds=new Set(["opal-viaduct","cinder-library"]);
let modeChoices=[];
const modeName=mode=>modeChoices.find(choice=>choice.key===mode)?.name??(mode==="classic"?"Classic":mode);
import {sectors} from "./assets/sector-profiles.js";
import {showSectorBrief} from "./sector-brief.js";
import {connectCrewLog, markRecentChoice, nextLog} from "./crew-log.js";
import {eyeHeight} from "./movement-stance.js";
import {coverView,crewView,districtView,frontlineStops,machineLog,platformViews,returnCrossing,fieldStory,storyOptions,waymarkStory,breaklineStory,gullwingStory,wickglassStory,kitewireStory,scallopStory,afterrainStory,wellmarkStory,skiffStory,paperMothStory,moonwakeStory,bellowsStory} from "./frontline-tour.js";
import cityCatalog from "./assets/cities.json" with {type:"json"};
const cityCountries = new Map(Object.entries(cityCatalog).map(([key, city]) => [key, city.country]));
const archiveButton=element("world-archive");
let archiveOpen=false;
let worldChoices=[],creationMode="casual",creationWorld=linkedWorld || "yerevan",preferredTeamSize=sizeField.value;
let worldListRequest=null;
const accessField=element("room-access-mode"), accessStatus=element("room-access-status");
let admissionRequest=null, admissionTimer, inheritedAccess=false, creationAccess="open";
let roomLookupStatus="idle";
let hostConfig=null;
let roomConfig=defaultConfig, layoutReady=false, pendingState=null;
const arena=new ArenaView(canvas);
const audio=new GameAudio();
const detail=element("sector-detail");
const smoothing=element("small-screen-smoothing");
try {
  smoothing.checked=localStorage.getItem("arda.smallScreenSmoothing")==="true";
  const saved=localStorage.getItem("arda.environment.detail");
  if(["1","0.5","0"].includes(saved))detail.value=saved;
}catch{}
function configureScene(view) {
  view.environmentDetail=Number(detail.value);
  view.environmentAudio=audio.environment;
}
configureScene(arena);
function applyEdgeSetting(view) {
  // Ink Junction's second screen hides the last C5 → A5 pixel in portrait.
  // Re-evaluate on rotation without overwriting the player's preference.
  const {canvas,world}=view;
  view.smoothSmallScreens=smoothing.checked &&
    (world!=="melbourne" || canvas.clientWidth>=canvas.clientHeight);
}
function updateGraphics(key,value) {
  try{localStorage.setItem(key,value);}catch{}
  configureScene(arena);
  if(inspectionArena)configureScene(inspectionArena);
}
detail.addEventListener("change",()=>updateGraphics("arda.environment.detail",detail.value));
smoothing.addEventListener("change",()=>updateGraphics("arda.smallScreenSmoothing",String(smoothing.checked)));
const mute=element("mute-audio"), volume=element("audio-volume");
mute.checked=audio.muted;
volume.value=String(Math.round(audio.volume*100));
mute.addEventListener("change",()=>audio.setMuted(mute.checked));
volume.addEventListener("input",()=>audio.setVolume(Number(volume.value)/100));
// Another open tab can change mute or the two environment switches while
// this one is in a match. Reflect those choices without echoing a new write.
window.addEventListener("storage",event=>{
  if(event.storageArea!==localStorage || !audio.restoreSettings(event.key))return;
  mute.checked=element("lobby-mute").checked=audio.muted;
  volume.value=element("lobby-volume").value=String(Math.round(audio.volume*100));
});
let lobbyProfileId, outfitEdited=Boolean(accountReturn?.modelId);
let suggestedName="", nameEdited=Boolean(accountReturn?.name);
nameField.addEventListener("input",()=>{nameEdited=true;});
outfits.addEventListener("change",()=>{outfitEdited=true;});
function applyAccountProfile(profileId,modelId,displayName){
  if(lobbyProfileId!==undefined && profileId!==lobbyProfileId)outfitEdited=false;
  lobbyProfileId=profileId;
  renderRoomAccessStatus();
  if(!identity && !nameEdited && (!nameField.value || nameField.value===suggestedName)){
    suggestedName=profileId && typeof displayName==="string"?displayName.trim().slice(0,nameField.maxLength):"";
    nameField.value=suggestedName;
  }
  if(identity || outfitEdited || !profileId || !outfitLabels.has(modelId) || selectedModel()===modelId)return;
  form.elements.namedItem("modelId").value=modelId;
  refreshPreview();
}
const panorama=mountPanorama({readJson,mute,volume,applyAccountProfile});
const lobbyInspect=element("inspect-lobby");
for(const control of [element("join"),element("reconnect-game"),element("resume"),manualReturn,canvas,mute,volume,lobbyInspect,element("inspect-waiting")]){
  function activateAudio(event){
    // A silent solo visit needs neither an audio context nor combat cues.
    if(control===lobbyInspect && !audio.environment.bed && !audio.environment.steps)return;
    if(!event.repeat)void audio.activate(event);
  }
  control.addEventListener("click",activateAudio);
  control.addEventListener("keydown",activateAudio);
}
const remotePlayers=new RemotePlayers();
// Use the pose after both horizontal and vertical interpolation.
arena.movement.onPeers=(peers,now)=>arena.longEmitterFeedback.presentPeers(peers,now);
const deviceImpacts=new DeviceImpacts();
const trigger=new HeldTrigger();
const {bindTouchAction,cancelTouches}=createTouchActions();
const weaponActions=createTouchActions();
const updateLoadout=connectLoadout(canvas,send,resumeControls,bindTouchAction);
const updateZoneHud=connectObjectiveHud(element("zone-hud"),arena);
const equipmentShortcuts=new Map([["KeyK",knifeSlot]]);
const keys=new Set();
const pad=hasTouch ? connectMatchTouch(element("stage"),{
  bindTouchAction,
  ready:()=>snapshot?.phase==="playing" && !manual.open && !postRoundShop.open && !pauseStaleInput(performance.now()),
  resume:resumeControls, changed:()=>sendInput(), jump:jumpIfGrounded
}) : null;
let touchFire=null;
const replayActivationKeys=new Set(["Space","Enter","NumpadEnter"]);
const replayKeysDown=new Set();
const controls=new Set(["KeyW","KeyA","KeyS","KeyD","ArrowLeft","ArrowRight","ArrowUp","ArrowDown","Space",...stanceKeys]);
let inspection=null;
let inspectionRequest=0;
const inspectionPanel=element("inspect-panel"), inspectionView=element("inspect-view");
const inspectionHeading=element("inspect-heading");
const compassPoints=["N","NE","E","SE","S","SW","W","NW"];
function updateInspectionHeading(yaw) {
  const octant=Math.round(yaw/(Math.PI/4));
  const label=Number.isFinite(yaw) ? "Facing "+compassPoints[(octant%8+8)%8] : "";
  if(inspectionHeading.textContent!==label){
    inspectionHeading.textContent=label;
    inspectionHeading.setAttribute("aria-label",label ? "Face north. "+label : "Face north");
    inspectionHeading.hidden=!label;
  }
}
inspectionHeading.addEventListener("click",()=>{
  if(!inspection?.ready)return;
  inspection.faceNorth();
  inspectionView.focus({preventScroll:true});
});
const expandViewButton=element("inspect-expand");
const gridButton=element("inspect-grid");
gridButton.addEventListener("click",()=>{
  gridButton.setAttribute("aria-pressed",String(gridButton.getAttribute("aria-pressed")!=="true"));
  inspectionView.focus({preventScroll:true});
});

function setExpandedView(expanded) {
  inspectionPanel.classList.toggle("expanded-view",expanded);
  const action=expanded ? "Restore view" : "Expand view";
  expandViewButton.setAttribute("aria-label",action);
  expandViewButton.title=action+" (F)";
}

expandViewButton.addEventListener("click",()=>{
  if(!inspection?.ready)return;
  setExpandedView(!inspectionPanel.classList.contains("expanded-view"));
  focusInspectionAfterTravel();
});

const explorePace=element("inspect-pace");
const exploreTouch=connectExploreTouch(element("inspect-touch"),explorePace);
const releaseExploreDrag=connectExploreDragLook(inspectionView,delta=>{
  if(!inspection?.ready)return;
  inspection.beginTurn();
  inspection.camera.turn(inspectionArena.exploreMagnified ? delta/2 : delta);
},on=>inspection?.magnify?.(on),point=>inspection?.pickDetail?.(point));
const frontlineVisit=element("inspect-frontline");
const districtVisit=element("inspect-district");
const coverVisit=element("inspect-cover");
const platformVisit=element("inspect-platform");
const threadVisit=element("inspect-thread");
const hallVisit=element("inspect-hall");
const storyButtons=[element("inspect-story"),element("inspect-story-other"),element("inspect-story-third")];
const crewVisit=element("inspect-crew");
const machineVisit=element("inspect-machine");
const reverseVisit=element("inspect-reverse");
const visitPlace=element("inspect-place"), sideVisit=element("inspect-side-place");
const scenicButton=element("inspect-scenic");
const scenicReturn=element("inspect-scenic-return");
function clearScenicReturn() {
  if (inspection) inspection.scenicDeparture=null;
  scenicReturn.hidden=true;
}
const magnifyButton=element("inspect-magnify");
const previousCityButton=element("journal-city-return");
const arrival=element("inspect-arrival"), arrivalText=element("inspect-arrival-text");
function clearArrivalClue() {
  arrival.hidden=true;
  arrivalText.textContent="";
}
element("inspect-arrival-dismiss").addEventListener("click",()=>{
  clearArrivalClue();
  inspectionView.focus({preventScroll:true});
});
const sectorAtlas=connectSectorAtlas({
  openButton:element("journal-atlas-open"),
  currentWorld:()=>inspection?.world,
  canVisit:key=>Boolean(inspection?.ready && (inspection.world===key ||
    (inspection.opener===lobbyInspect && !socket && worldChoices.some(choice=>choice.key===key)))),
  travel:travelFromJournal
});
const photoViewer=connectJournalPhotoViewer({
  dialog:element("postcard-preview"), image:element("postcard-preview-image"), title:element("postcard-preview-label"),
  save:element("journal-download-png"), close:element("postcard-preview-close"), zoom:element("journal-photo-zoom"), viewport:element("journal-photo-viewport")
});
const pinnedPostcards=connectPinnedPostcards({
  pin:element("journal-pin"), list:element("journal-pins"), empty:element("journal-pins-empty"),
  status:element("journal-pin-status"), section:element("journal-latest"), panel:element("field-journal"),
  journalButton:element("journal-toggle"), filter:element("journal-filter"), photoViewer
});
const postcard=connectExplorePostcard(inspectionView,element("inspect-postcard"),element("postcard-status"),{
  empty:element("journal-latest-empty"), open:element("journal-postcard-open"), thumb:element("journal-postcard-thumb"),
  label:element("journal-postcard-label"), photoViewer, pinnedPostcards
});
const journal=connectFieldJournal({
  button:element("journal-toggle"), panel:element("field-journal"), list:element("journal-places"),
  progress:element("journal-progress"), status:element("journal-status"),
  filter:element("journal-filter"), instruction:element("journal-instruction"), empty:element("journal-empty"), latestPostcard:element("journal-latest"),
  landmarkSearch:element("journal-landmark-search"), walkSearch:element("journal-walk-search"),
  photoViewer, travel:travelFromJournal, describeWalk:world=>walkGuide.describe(world)
});
const showCrewLog=connectCrewLog(element("field-journal"),element("journal-filter"),element("journal-toggle"));
const walkGuide=connectCityWalk({
  button:element("station-walk-toggle"), panel:element("station-walk"), stop:element("station-walk-stop"),
  clue:element("station-walk-clue"), bearing:element("station-walk-bearing"), arrow:element("station-walk-arrow"),
  distance:element("station-walk-distance"), restart:element("station-walk-restart"),
  cameraPose:()=>inspection.camera, focusView:focusInspectionAfterTravel,
  onOpen:()=>{journal.escape(); clearArrivalClue(); clearScenicReturn()}
});
element("journal-toggle").addEventListener("click",()=>{if(!element("field-journal").hidden)walkGuide.hide()});
let inspectionArena;
function setMagnification(on) {
  if(inspectionArena)inspectionArena.exploreMagnified=on;
  magnifyButton.setAttribute("aria-pressed",String(on));
}
function clearMagnifier() {
  setMagnification(false);
  magnifyButton.disabled=true;
  magnifyButton.onclick=null;
}
const inspectionHelp=element("inspect-hint").textContent;

function inspectionWorldName(key) {
  return worldChoices.find(world=>world.key===key)?.name ?? key;
}
function lobbyInspectionTarget() {
  const room=roomField.value.trim().toUpperCase();
  if(inheritedAccess && worldChoices.some(choice=>choice.key===hostConfig?.world))
    return {world:hostConfig.world,kind:"invite"};
  const newRoom=admissionRequest?.room===room && admissionRequest.exists===false;
  if(!newRoom && room===inviteRoom && inviteWorlds.length===1 && worldChoices.some(world=>world.key===inviteWorlds[0]))
    return {world:inviteWorlds[0],kind:"invite"};
  return {world:worldField.value,kind:validRoomCode(room)&&!newRoom?"sample":"selected"};
}
function updateInspectionLabels() {
  const {world,kind}=lobbyInspectionTarget();
  const worldName=sectors[world]?.name??inspectionWorldName(world);
  lobbyInspect.dataset.worldKey=world;
  lobbyInspect.dataset.worldName=worldName;
  lobbyInspect.dataset.previewKind=kind;
  lobbyInspect.textContent=worldName
    ? (kind==="sample"?"Explore sample world · ":"Explore world · ")+worldName : "Explore world";
  if(!inspection)return;
  if(inspection.opener===lobbyInspect && !inspection.fromJournal)inspection.sample=inspection.world!==world || kind==="sample";
  const display=inspection.frontline ? sectors[inspection.world].name : inspection.name;
  const title=(inspection.sample?"Sample world · ":"Explore ")+display;
  element("inspect-title").textContent=title;
  inspectionView.setAttribute("aria-label",title);
}

function focusInspectionAfterTravel() {
  inspectionView.focus({preventScroll:true});
  // Arrival clues and the walk panel can resize the view on a phone.
  inspection?.renderArrivalFrame?.();
}

function clearVisitPlaces() {
  showCrewLog(null,null);
  for(const button of storyButtons)markRecentChoice(button, null);
  inspectionPanel.removeAttribute("data-entrance");
  inspectionPanel.removeAttribute("data-atlas-arrival");
  inspectionPanel.removeAttribute("data-story-opening");
  inspectionPanel.removeAttribute("data-story");
  inspectionPanel.removeAttribute("data-tug");
  inspectionPanel.removeAttribute("data-single-choice");
  for(const button of [visitPlace,sideVisit,frontlineVisit,...storyButtons,threadVisit,hallVisit,districtVisit,reverseVisit,coverVisit,platformVisit,crewVisit,machineVisit]){
    button.hidden=true;
    button.onclick=null;
  }
}

function closeInspection(restoreFocus=true,{keepPostcard=false}={}) {
  ++inspectionRequest;
  const current=inspection;
  inspection=null;
  if(!current)return;
  audio.environment.stop();
  setExpandedView(false);
  inspectionPanel.removeAttribute("data-skiff");
  inspectionPanel.removeAttribute("data-imprint");
  gridButton.setAttribute("aria-pressed","false");
  expandViewButton.hidden=true;
  clearMagnifier();
  current.restoreStoryScene?.();
  if(!keepPostcard && current.ready && !current.failed && current.opener===lobbyInspect){
    prepareLobbyReturn(inspectionArena);
  }
  inspectionArena?.releaseTray();
  current.exhibitSwitch?.close();
  previousCityButton.hidden=true;
  updateInspectionHeading();
  clearArrivalClue();
  exploreTouch.clear();
  releaseExploreDrag();
  sectorAtlas.dismiss();
  photoViewer.dismiss(false);
  postcard.clear(keepPostcard);
  clearVisitPlaces();
  scenicButton.hidden=true;
  scenicButton.onclick=null;
  clearScenicReturn();
  scenicReturn.onclick=null;
  walkGuide.close();
  journal.close();
  current.camera?.clear();
  cancelAnimationFrame(current.frame);
  const panel=element("inspect-panel");
  if(panel?.open)panel.close();
  if(restoreFocus&&current.opener.isConnected)current.opener.focus({preventScroll:true});
}

function travelFromJournal(world, destination="entrance") {
  if(inspection?.world===world && !inspection.failed){
    if(destination==="walk"){ walkGuide.startFromJournal(); return; }
    if(destination==="landmark"){ scenicButton.click(); return; }
    if(destination.startsWith("atlas-")){ inspection.visitAtlas?.(destination); return; }
  }
  if(inspection?.opener!==lobbyInspect || socket || !worldChoices.some(choice=>choice.key===world))return;
  let previousVisit=inspection.previousVisit;
  if((inspection.ready || (!previousVisit && !inspection.fromJournal)) && world!==inspection.world){
    previousVisit={world:inspection.world,fromJournal:inspection.fromJournal,
      camera:inspection.camera,revision:inspection.revision,atScenicView:inspection.atScenicView,
      frontline:inspection.frontline,
      // Closing inspection clears the clue and lowers the cloth on the live exhibit.
      atlas:destination.startsWith("atlas-") ? {
        clue:arrival.hidden ? "" : arrivalText.textContent,
        lifted:inspection.frontline?.departure?.lifted
      } : null,
      magnified:(destination==="landmark" || destination.startsWith("atlas-")) && inspectionArena?.exploreMagnified};
  }
  if(previousVisit?.world===world)previousVisit=null;
  closeInspection(false,{keepPostcard:true});
  void openInspection(lobbyInspect,{world,previousVisit,destination});
}

previousCityButton.addEventListener("click",()=>{
  const previousVisit=inspection?.previousVisit;
  if(!previousVisit || socket)return;
  closeInspection(false,{keepPostcard:true});
  void openInspection(lobbyInspect,{world:previousVisit.world,previousVisit,returning:true});
});

async function openInspection(opener,{world:destinationWorld,previousVisit=null,returning=false,destination="entrance"}={}) {
  if(inspection||connecting||!worldField.value||(socket&&(snapshot?.phase!=="waiting"||snapshot.players.length!==1)))return;
  const request=++inspectionRequest;
  const world=destinationWorld??identity?.roomConfig?.world??lobbyInspectionTarget().world;
  const fromJournal=returning ? previousVisit.fromJournal : Boolean(destinationWorld);
  const current={opener,world,name:inspectionWorldName(world),fromJournal,previousVisit,ready:false,sample:false,camera:null,frame:0};
  inspection=current;
  explorePace.value="walk";
  previousCityButton.hidden=!previousVisit;
  previousCityButton.disabled=returning;
  if(previousVisit)previousCityButton.textContent="Back to "+inspectionWorldName(previousVisit.world);
  const destinations=opener===lobbyInspect && !socket ? new Map(worldChoices.map(choice=>[choice.key,choice.name])) : null;
  // Overlap the fresh area request with building the journal and laying out the dialog.
  const area=Promise.all([import("./solo-camera.js"),readJson("/api/arena?world="+encodeURIComponent(world))]);
  journal.begin(world,current.name,destinations);
  // A reused canvas must not display the previous world while the next layout is loading.
  if(inspectionArena)inspectionView.getContext("2d").reset();
  updateInspectionHeading();
  element("inspect-hint").textContent="Loading the area…";
  updateInspectionLabels();
  inspectionPanel.showModal();
  inspectionView.focus({preventScroll:true});
  try{
    const [{SoloCamera,walkSurfaceHeight},layout]=await area;
    if(request!==inspectionRequest)return;
    const landmark=opener===lobbyInspect ? lobbyLandmarkPose(layout.mapId) : null;
    inspectionArena??=new ArenaView(inspectionView);
    configureScene(inspectionArena);
    await inspectionArena.setArena(layout,true);
    if(request!==inspectionRequest)return;
    const displayPose=inspectionArena.scene?.exploreDisplayPose ?? {x:0,z:-8,yaw:0};
    const own=snapshot?.players.find(p=>p.id===identity?.id) ?? {
      id:"local-display",team:null,modelId:selectedModel(),...displayPose
    };
    const place=inspectionArena.scene?.explorePlace;
    const postcardPlace=locatePostcardPlaces(layout,place);
    let renderedPose, renderedAt;
    const scenicView=inspectionArena.scene?.scenicView;
    const scenicFloor=scenicView ? (walkSurfaceHeight(layout.walkSurfaces,scenicView.x,scenicView.z) ?? 0) : 0;
    function showScenicClue() {
      arrivalText.textContent=scenicView.note ? scenicView.name+". "+scenicView.note : scenicView.name;
      arrival.hidden=false;
    }
    const sameRevision=returning && previousVisit.revision===layout.mapRevision;
    const savedCamera=sameRevision ? previousVisit.camera : null;
    const atlasReturn=savedCamera && previousVisit.atlas;
    const startPose=(destination==="landmark" && scenicView) || (fromJournal && place) || landmark || {
      x:own.x+3*Math.sin(own.yaw),z:own.z+3*Math.cos(own.yaw),yaw:wrapYaw(own.yaw+Math.PI)
    };
    // Keep the original footing and heading only while the same geometry is loaded.
    const entranceCamera=savedCamera ?? new SoloCamera(layout,startPose);
    current.camera=entranceCamera;
    if(savedCamera && previousVisit.magnified)setMagnification(true);
    current.atScenicView=Boolean(scenicView && (destination==="landmark" || (savedCamera && previousVisit.atScenicView)));
    const stops=frontlineStops(world,inspectionArena.scene);
    const district=districtView(world);
    const cover=coverView(world,inspectionArena.scene);
    const platform=[false,true].map(reverse=>platformViews(world,inspectionArena.scene,cover,reverse));
    const crew=crewView(world,inspectionArena.scene);
    const machine=machineLog(world,inspectionArena.scene);
    const outposts=[crew,machine].filter(stop=>stop?.alternate);
    const story=fieldStory(world,crew,cover,machine,platform[0]);
    const trail=world==="yerevan" ? waymarkStory() :
      world==="cape-town" ? breaklineStory() :
      world==="lisbon" ? wickglassStory() :
      world==="cloudbell-conservatory" ? bellowsStory() :
      world==="reedline-conservatory" ? moonwakeStory() :
      world==="cinder-library" ? paperMothStory() :
      world==="saffron-tideworks" ? skiffStory() :
      world==="salt-archive" ? wellmarkStory() :
      world==="rain-gardens" ? afterrainStory() :
      world==="opal-viaduct" ? kitewireStory() : null;
    const hall=world==="cape-town" ? gullwingStory() : world==="opal-viaduct" ? scallopStory() : null;
    const currentStory=progress=>progress?.atHall ? hall : progress?.onTrail ? trail : story;
    function nextPanel(progress){
      if(progress?.storyStep!=null)return null;
      const departure=progress?.departure;
      const name=departure?.destination?.name;
      if(departure?.outpostReturn)return outposts.find(stop=>stop.alternate.name===name);
      const outpost=departure?.destination?.alternate && outposts.find(stop=>stop.name===name);
      if(outpost)return outpost.alternate;
      const stops=platform[progress?.reverse?1:0];
      // A new visit builds fresh stop objects, even on the same map revision.
      const target=departure?.destination;
      const current=stops.findIndex(stop=>target && stop.name===name && stop.x===target.x &&
        stop.z===target.z && stop.yaw===target.yaw);
      return current<0 ? null : stops[(current+1)%stops.length];
    }
    const reverseStop=returnCrossing(world,inspectionArena.scene);
    function setTour(progress){
      current.frontline=progress;
      showCrewLog(world,progress);
      inspectionPanel.removeAttribute("data-atlas-arrival");
      inspectionPanel.toggleAttribute("data-entrance",!progress);
      reverseVisit.hidden=!reverseStop || progress?.index!==1 || !!progress.departure;
      coverVisit.hidden=!cover || progress?.index!==1 || !!progress.departure;
      coverVisit.title=cover?.name??"";
      const panel=nextPanel(progress);
      platformVisit.hidden=!panel;
      platformVisit.title=panel?.name??"";
      platformVisit.textContent=panel?.action??"Next sign";
      crewVisit.hidden=!crew || progress?.index!==crew.index || !!progress.departure;
      crewVisit.title=crew?.name??"";
      machineVisit.hidden=!machine || progress?.index!==machine.index || !!progress.departure;
      machineVisit.title=machine?.name??"";
      reverseVisit.textContent=progress?.reverse ? "First side" : "Other side";
      const followingStory=progress?.storyStep!=null;
      for(const key of ["repair","haul","signal","kiln","ferry","beacon","sun","tram","seed"]){
        const badge=element("inspect-"+key);
        const stage=followingStory && progress.departure?.destination?.[key];
        if(stage)badge.dataset.stage=stage;
        else delete badge.dataset.stage;
      }
      const dial=progress?.departure?.destination;
      const opening=progress?.storyStep===0 && !progress.onTrail;
      inspectionPanel.toggleAttribute("data-story",followingStory);
      inspectionPanel.toggleAttribute("data-story-opening",opening);
      inspectionPanel.toggleAttribute("data-tug",opening && world==="harbor");
      inspectionPanel.toggleAttribute("data-skiff",!!dial?.skiff);
      inspectionPanel.toggleAttribute("data-imprint",!!dial?.imprint);
      inspectionView.toggleAttribute("data-upper-detail",!!(dial?.moonwake || dial?.bellows || dial?.haulback || (world==="reedline-conservatory" && followingStory && crew && dial?.name===crew.name)));
      inspectionPanel.toggleAttribute("data-jar-frame",world==="marrakesh" && followingStory && dial?.name==="Jar carving");
      const seedChoices=dial?.survey && ["water","packets","harvest"].includes(dial.survey);
      const options=storyOptions(currentStory(progress),progress);
      inspectionPanel.toggleAttribute("data-single-choice",followingStory && !!options[0] && !options[1] && !options[2]);
      storyButtons[0].parentElement.toggleAttribute("data-compact",!!dial?.skiff || !!dial?.glaze ||
        (world==="melbourne" && options.length===3) || dial?.kiln==="fired" && !dial.overview || progress?.onTrail && world==="yerevan" && progress.storyStep>=9 || !!seedChoices || !!dial?.seedPocket ||
        (followingStory && ["cinder-library","reedline-conservatory","cloudbell-conservatory"].includes(world)));
      if(dial?.sun){
        const degrees=30*(dial.mirror??1);
        element("inspect-sun").querySelector(".sun-ray").setAttribute("transform","rotate("+degrees+" 32 31)");
      }
      const notes=progress?.departure?.destination?.reply;
      element("inspect-beacon").querySelectorAll("g path").forEach((mark,i)=>{
        if(notes?.[i])mark.dataset.beat=notes[i];
        else delete mark.dataset.beat;
      });
      threadVisit.hidden=!trail || !!progress && (progress.atHall || progress.onTrail || progress.storyStep!==story.views.length-1);
      const showHall=world==="opal-viaduct" && !progress || progress?.onTrail && progress.storyStep===trail.views.length-1;
      hallVisit.hidden=!hall || !showHall;
      hallVisit.textContent=hall?.start??"";
      threadVisit.textContent=trail?.start??"";
      storyButtons.forEach((button,index)=>{
        button.hidden=!options[index];
        button.textContent=options[index]?.label??"";
        markRecentChoice(button, progress, options[index]);
      });
      districtVisit.hidden=!district || !progress || followingStory;
      districtVisit.textContent=progress?.departure ? "Back to route" : "District view";
      districtVisit.title=progress?.departure ? "Restore the previous camera and zoom" : district?.name??"";
      if(stops.length){
        const step=followingStory ? stops.length : progress ? progress.index+1 : 0;
        frontlineVisit.textContent=stops[step]?.action??"Return to start";
        frontlineVisit.title=stops[step]?.name??"Return to the view before the front line";
      }
      updateInspectionLabels();
    }
    function moveCamera(pose,progress=null) {
      setTour(progress);
      current.exhibitSwitch?.reset();
      clearExploreInput();
      clearArrivalClue();
      current.atScenicView=false;
      current.camera=new SoloCamera(layout,pose);
      setMagnification(false);
    }
    const motionPreference=matchMedia("(prefers-reduced-motion: reduce)");
    let flowerView=null,choiceView=null;
    function choiceSite(point){
      const rect=inspectionView.getBoundingClientRect();
      const focal=Math.min(rect.width*.77,rect.height*1.25)*(inspectionArena.exploreMagnified?2:1);
      const x=point.clientX-rect.left-rect.width/2,y=point.clientY-rect.top-rect.height/2;
      const {view,sites,radius=.16}=choiceView,s=Math.sin(view.yaw),c=Math.cos(view.yaw);
      let closest=Infinity,picked=-1;
      for(const [index,[u,v,w,slot=index]] of sites.entries()){
        const dx=u-view.x,dz=w-view.z,depth=dx*s+dz*c;
        if(depth<=0)continue;
        const scale=focal/depth;
        const distance=Math.hypot(x-(dx*c-dz*s)*scale,y-(eyeHeight(view)-v)*scale);
        if(distance<Math.max(22,radius*scale) && distance<closest){
          closest=distance;
          picked=slot;
        }
      }
      return picked;
    }
    current.pickDetail=choice=>{
      if(choiceView && current.ready && choiceView.stop===current.frontline?.departure?.destination){
        const slot=typeof choice==="number" ? choice : choiceSite(choice);
        if(choiceView.stop.underleaf==="lock"){
          if(slot<0 || slot>=5)return false;
          const leg=current.frontline.departure;
          const correct=slot===leg.order[leg.count];
          leg.count=correct?leg.count+1:0;
          leg.error=correct?null:slot;
          leg.started=performance.now();
          if(leg.count===3)current.openBed();
          else{
            arrivalText.textContent=(correct?"Pin "+leg.count+" of 3. ":"Wrong pin. Start again. ")+
              "Follow "+leg.order.map(i=>i+1).join(" → ")+".";
            arrival.hidden=false;
          }
          return true;
        }
        if(slot<0 || slot>=storyButtons.length || storyButtons[slot].hidden)return false;
        storyButtons[slot].click();
        return true;
      }
      const trip=current.frontline?.departure;
      if(!current.ready || !trip?.pollen || !flowerView)return false;
      const slot=typeof choice==="number" ? choice :
        inspectionArena.scene.flowerAt(flowerView,inspectionArena.exploreMagnified,inspectionView,choice);
      if(slot<0 || slot>4)return false;
      const visits=trip.pollen;
      if(visits.length===3)return true;
      if(visits.some(mark=>mark.slot===slot)){
        arrivalText.textContent="Already visited. Pick another flower. "+visits.length+"/3";
      }else{
        // Queue rapid taps. Each flight starts at the preceding flower.
        const seconds=(performance.now()-trip.started)/1000;
        const at=Math.max(seconds,(visits.at(-1)?.at??-1)+.75);
        trip.pollen=[...visits,{slot,at}];
        arrivalText.textContent=trip.pollen.length===3 ?
          "Three flowers pollinated. Lift the cloth under the blue drop." :
          "Flower "+(slot+1)+" visited. Guide the butterfly to another. "+trip.pollen.length+"/3";
      }
      arrival.hidden=false;
      return true;
    };
    // Swap the inspection scene once on arrival. The winch and the bowl
    // each have a temporary state that must also be cleared on exit.
    let ordinaryScene;
    current.restoreStoryScene=()=>{
      if(!ordinaryScene)return;
      showExhibit(inspectionArena,ordinaryScene);
      ordinaryScene=null;
    };
    function renderPose(pose,now) {
      flowerView=choiceView=null;
      current.exhibitSwitch?.update(pose);
      // Frame the overhead lettering or the low plates at 2× without changing
      // the visitor's footing, saved route camera or stance.
      let detail=current.frontline?.departure?.destination;
      const awaitingSeeds=detail?.repair==="joined" && inspectionArena.scene.joinedTrayScene;
      if(detail?.haulback || awaitingSeeds){
        if(!ordinaryScene){
          ordinaryScene=inspectionArena.scene;
          showExhibit(inspectionArena,awaitingSeeds ? ordinaryScene.joinedTrayScene() : ordinaryScene.haulbackView());
        }
      }else current.restoreStoryScene();
      if(detail?.haulback){
        const leg=current.frontline;
        if(detail.landing!=null && (motionPreference.matches ||
            now-leg.departure.started>=inspectionArena.scene.haulbackDuration)){
          const step=detail.landing;
          detail=story.views[step];
          setTour({...leg,storyStep:step,departure:{...leg.departure,destination:detail}});
          arrivalText.textContent=detail.arrivalClue;
        }
      }
      let view=pose;
      if(detail && inspectionArena.exploreMagnified && pose.x===detail.x && pose.z===detail.z && pose.y===0){
        if(detail.detailYaw!=null && !current.frontline.departure.freeLook)view={...pose,yaw:detail.detailYaw};
        else if(detail.detailHeight)view={...pose,y:detail.detailHeight};
        else if(detail.lowPanel ?? (detail.name===crew?.name || detail.name===machine?.name))
          view={...pose,crouching:true};
      }
      if((detail?.overview || detail?.haulback || detail?.pinion || detail?.bellows || detail?.moonwake || detail?.kite || detail?.irrigation || detail?.lantern) && detail.detailHeight && pose.x===detail.x && pose.z===detail.z && pose.y===0)
        view={...view,y:detail.detailHeight};
      if(detail?.kite || detail?.wick || detail?.gull || detail?.irrigation || detail?.lantern){
        const signal=detail.kite ? "kite" : detail.wick ? "wick" : detail.gull ? "gull" :
          detail.irrigation ? "irrigation" : "lantern";
        view={...view,[signal]:{stage:detail[signal],still:motionPreference.matches,
          elapsed:Math.max(0,now-current.frontline.departure.started)}};
      }
      if(detail?.bellows){
        const {started,pressure}=current.frontline.departure;
        const bellows={stage:detail.bellows,from:pressure,level:detail.level,still:motionPreference.matches,
          elapsed:Math.max(0,now-started)};
        view={...view,bellows};
        if(detail.bellows!=="bloom" && pose.x===detail.x && pose.z===detail.z)
          choiceView={view,sites:inspectionArena.scene.bellowsSites,radius:.4,stop:detail};
      }
      const key=detail?.moonwake ? "moonwake" : detail?.paperMoth ? "paperMoth" :
        detail?.skiff ? "skiff" : detail?.survey ? "survey" : null;
      if(key){
        view={...view,[key]:{stage:detail[key],slot:detail.slot,still:motionPreference.matches || !!detail.settled,
          elapsed:Math.max(0,now-current.frontline.departure.started)}};
        if(pose.x===detail.x && pose.z===detail.z){
          const scene=inspectionArena.scene;
          const sites=detail.moonwake==="shade" ? scene.moonwakeSites :
            detail.paperMoth==="fold" ? scene.mothSites : ["cargo","signal"].includes(detail.skiff) ? scene.skiffSites :
            detail.skiff==="answer" ? scene.skiffLamp :
            detail.survey==="map" ? scene.wellSites : detail.survey==="packets" ? scene.seedPackets :
            detail.survey==="wheel" ? scene.orchardWheel : null;
          if(sites)choiceView={view,sites,stop:detail};
        }
      }
      if(detail?.pinion){
        const {started,from}=current.frontline.departure;
        view={...view,pinion:{stage:detail.pinion,level:detail.level,from,
          elapsed:Math.max(0,now-started),still:motionPreference.matches}};
        if(pose.x===detail.x && pose.z===detail.z){
          const scene=inspectionArena.scene;
          choiceView={view,stop:detail,radius:.24,sites:detail.pinion==="wind"?scene.pinionKey:scene.pinionTiles};
        }
      }
      if(detail?.underleaf){
        const {order,count,error,started}=current.frontline.departure;
        view={...view,underleaf:{stage:detail.underleaf,order,count,error,
          elapsed:Math.max(0,now-started),still:motionPreference.matches}};
        if(detail.underleaf==="lock" && pose.x===detail.x && pose.z===detail.z)
          choiceView={view,sites:inspectionArena.scene.seedSites,stop:detail,radius:.187};
      }
      if(detail?.pollinate){
        const trip=current.frontline.departure;
        trip.pollen??=[];
        view.irrigation.pollen=trip.pollen;
        if(pose.x===detail.x && pose.z===detail.z && Math.cos(pose.yaw-detail.yaw)>.8)
          flowerView=view;
      }
      if(detail?.tug){
        view={...view,tug:{phase:detail.tug,still:motionPreference.matches,
          elapsed:Math.max(0,now-current.frontline.departure.started)}};
      }
      if(detail?.scarf){
        view={...view,scarf:{still:motionPreference.matches || detail.scarf==="still",
          elapsed:Math.max(0,now-current.frontline.departure.started)}};
      }
      if(detail?.bellflower){
        view={...view,bellflower:{stage:detail.bellflower,still:motionPreference.matches,
          elapsed:Math.max(0,now-current.frontline.departure.started)}};
      }
      if(detail?.waxwing){
        view={...view,waxwing:{stage:detail.waxwing,still:motionPreference.matches,
          elapsed:Math.max(0,now-current.frontline.departure.started)}};
      }
      if(detail?.imprint){
        const trip=current.frontline;
        const elapsed=Math.max(0,now-trip.departure.started);
        const {imprintSites,imprintDuration}=inspectionArena.scene;
        if(detail.landing!=null && (motionPreference.matches || elapsed>=imprintDuration)){
          const step=detail.landing;
          detail=story.views[step];
          setTour({...trip,storyStep:step,departure:{...trip.departure,destination:detail}});
          arrivalText.textContent=detail.arrivalClue;
        }
        view={...view,imprint:{stage:detail.imprint,elapsed,still:motionPreference.matches}};
        if(pose.x===detail.x && pose.z===detail.z)
          choiceView={view,sites:imprintSites[detail.imprint]??[],radius:.15,stop:detail};
      }
      if(detail?.glaze){
        const elapsed=Math.max(0,now-current.frontline.departure.started);
        view={...view,glaze:{stage:detail.glaze,elapsed,still:motionPreference.matches}};
        const sites=inspectionArena.scene.glazeSites[detail.glaze];
        if(sites && pose.x===detail.x && pose.z===detail.z)
          choiceView={view,sites,radius:.25,stop:detail};
      }
      if(detail?.haul && inspectionArena.scene.clinicLoad){
        const load=inspectionArena.scene.clinicLoad(current.frontline.departure,now,motionPreference.matches);
        if(load)view={...view,clinicLoad:load};
      }
      if(detail?.kiln==="fired"){
        view={...view,kilnFired:true,kilnStill:motionPreference.matches};
      }
      if(detail?.ferry==="load" || detail?.ferry==="safe" || detail?.ferry==="tow"){
        const elapsed=now-current.frontline.departure.started;
        const travel=detail.ferry==="safe" || motionPreference.matches ? 1 : Math.min(1,Math.max(0,elapsed/3600));
        view={...view,checkedSeal:detail.ferry==="safe",flaskTravel:detail.ferry==="load" ? 0 : travel};
      }
      if(detail?.haulback){
        view={...view,haulback:{stage:detail.haulback,code:detail.reply,still:motionPreference.matches,
          elapsed:Math.max(0,now-current.frontline.departure.started)}};
        if(pose.x===detail.x && pose.z===detail.z){
          // Select the passenger lamp to repeat the code or the drum to haul.
          const sites=detail.haulback==="clear" ? [[3,8.66,-6.7,0]] :
            detail.beacon==="send" ? [[22.12,7.69,-14.66,2]] : [];
          choiceView={view,sites,radius:1.4,stop:detail};
        }
      }else if(detail?.reply!=null){
        const elapsed=Math.max(0,now-current.frontline.departure.started);
        view={...view,rescueLamp:{stage:detail.beacon,code:detail.reply,elapsed,still:motionPreference.matches}};
      }
      if(detail?.slipmark){
        view={...view,slipmark:{...detail.slipmark,still:motionPreference.matches,
          elapsed:Math.max(0,now-current.frontline.departure.started)}};
      }
      if(detail?.seed && detail.load){
        view={...view,nurseryLoad:{...detail.load,stage:detail.seed,
          elapsed:Math.max(0,now-current.frontline.departure.started),still:motionPreference.matches}};
      }
      if(detail?.pulls!=null){
        view={...view,bellCord:{stage:detail.tram,pulls:detail.pulls,
          elapsed:Math.max(0,now-current.frontline.departure.started),still:motionPreference.matches}};
      }
      if(detail?.signal==="water" && inspectionArena.world==="harbor")view={...view,tugWater:true};
      if(detail?.mirror!=null){
        const {started,turning}=current.frontline.departure;
        view={...view,mirrorSignal:{stage:detail.sun,hour:detail.mirror,turning,
          elapsed:Math.max(0,now-started),still:motionPreference.matches}};
      }
      // A wide canvas clips the feather tip. Lower only the rendered eye
      // at the marked stop, leaving the visitor's footing and saved pose alone.
      if(detail && inspectionPanel.hasAttribute("data-jar-frame") && !inspectionArena.exploreMagnified &&
          !pose.crouching && pose.y===0 && pose.x===detail.x && pose.z===detail.z && pose.yaw===detail.yaw){
        const aspect=inspectionView.clientWidth/Math.max(1,inspectionView.clientHeight);
        if(aspect>1.53)view={...view,exploreEyeDrop:Math.min(.055,(aspect-1.53)*.7)};
      }
      applyEdgeSetting(inspectionArena);
      inspectionArena.render(view,[own],view.yaw,now,false);
      renderedPose=pose;
      renderedAt=now;
      updateInspectionHeading(view.yaw);
    }
    function renderArrivalFrame() {
      // A postcard saved before the next animation frame must show the new destination.
      renderPose(current.camera.step(0,exploreTouch),performance.now());
    }
    current.renderArrivalFrame=renderArrivalFrame;
    const redrawExhibit=()=>renderPose(renderedPose,renderedAt);
    const blindButton=element("inspect-blind");
    const spokeButton=element("inspect-spoke");
    const dispatchButton=element("inspect-dispatch");
    const weaveButton=element("inspect-weave");
    const trayButton=element("inspect-tray");
    const petalButton=element("inspect-petal");
    const mosaicRoom=layout.rooms?.find(room=>room.id==="mosaic-setters-workshop");
    const shelter=layout.rooms?.find(room=>room.id==="rush-weavers-shelter");
    const dispatchRoom=layout.rooms?.find(room=>room.id==="cableway-dispatch-office");
    const wheelYard=layout.rooms?.find(room=>room.id==="wheelwrights-yard");
    current.exhibitSwitch=connectPlateExposure(element("inspect-exposure"),inspectionArena,
      pose=>postcardPlace(pose)==="Photographic Plate Cabinet",redrawExhibit) ??
      connectExhibitSwitch(blindButton,inspectionArena,inspectionArena.scene?.destinationBlindScene,
        pose=>atDestinationBlind(pose) && postcardPlace(pose)==="Destination Blind Workshop",
        stop=>{blindButton.title=stop===1 ? "Showing Glasswing Arcade" : "Showing Feather Press";},redrawExhibit) ??
      connectExhibitSwitch(spokeButton,inspectionArena,inspectionArena.scene?.wheelwrightSpokeScene,
        pose=>wheelYard && Math.hypot(pose.x-(wheelYard.x-1.32),pose.z-(wheelYard.z+1.28))<=1.3 &&
          postcardPlace(pose)==="Wheelwright’s Yard",
        position=>{spokeButton.textContent=position===1 ? "Fit spoke" : "Remove spoke";},redrawExhibit) ??
      connectExhibitSwitch(dispatchButton,inspectionArena,inspectionArena.scene?.dispatchOfficeScene,
        pose=>!ordinaryScene && dispatchRoom && Math.abs(pose.x-dispatchRoom.x)<=2.32 &&
          pose.z>=dispatchRoom.z+.55 && pose.z<=dispatchRoom.z+2.15 && postcardPlace(pose)==="Cableway Dispatch Office",
        stop=>{dispatchButton.textContent=stop===1 ? "Send to summit" : "Return to valley";},redrawExhibit) ??
      connectExhibitSwitch(trayButton,inspectionArena,inspectionArena.scene?.hiddenTrayScene,
        pose=>{
          const stop=current.frontline?.departure?.destination;
          return !stop?.irrigation && !stop?.underleaf && inspectionArena.scene.facingTray(pose);
        },
        position=>{
          trayButton.textContent=position===1 ? "Lift cloth" : "Lower cloth";
          const leg=current.frontline?.departure;
          if(!leg?.destination?.seedPocket)return;
          leg.lifted=position===2;
          setTour(current.frontline);
          arrivalText.textContent=!leg.lifted?leg.destination.arrivalClue:leg.order.length===3?
            "The pollen tags fit the lock. Choose Bed 9.":"Pick three different flowers to unlock Bed 9.";
        },redrawExhibit) ??
      connectExhibitSwitch(weaveButton,inspectionArena,inspectionArena.scene?.weaveShelterScene,
        pose=>shelter && pose.x>=shelter.x-2.45 && pose.x<=shelter.x-.20 &&
          pose.z>=shelter.z+.42 && pose.z<=shelter.z+2.00 && postcardPlace(pose)==="Rush Weaver’s Shelter",
        position=>{weaveButton.textContent=position===1 ? "Weave strip" : "Lift strip";},redrawExhibit) ??
      connectExhibitSwitch(petalButton,inspectionArena,inspectionArena.scene?.mosaicPetalScene,
        pose=>mosaicRoom && pose.x>=mosaicRoom.x-2.16 && pose.x<=mosaicRoom.x &&
          pose.z>=mosaicRoom.z+.63 && pose.z<=mosaicRoom.z+2.31,
        position=>{petalButton.textContent=position===1 ? "Seat petal" : "Lift petal";},redrawExhibit);
    walkGuide.ready(layout,place,moveCamera);
    const clue=journal.locate(layout,place,walkSurfaceHeight,scenicView);
    if(destination==="landmark" && !scenicView)element("journal-status").textContent="This edition of "+current.name+" has no scenic view.";
    if(destinationWorld && !returning && destination==="entrance" && !place)element("journal-status").textContent="This edition of the city has no journal entrance.";
    const sidePlace=inspectionArena.scene?.exploreSidePlace;
    const offeredSide=sidePlace && layout.rooms?.some(room=>room.id===sidePlace.room) ? sidePlace : null;
    if(stops.length){
      showSectorBrief(world);
      setTour(savedCamera ? previousVisit.frontline : null);
      if(reverseStop)reverseVisit.onclick=()=>{
        const progress=current.frontline;
        if(progress?.index!==1 || progress.departure)return;
        journal.escape();
        walkGuide.leavePath();
        const reverse=!progress.reverse, destination=reverse ? reverseStop : stops[1];
        moveCamera(destination,{...progress,reverse});
        arrivalText.textContent=destination.arrivalClue;
        arrival.hidden=false;
        focusInspectionAfterTravel();
      };
      function saveDetourCamera(){
        return {camera:current.camera,magnified:inspectionArena.exploreMagnified,
          atScenicView:current.atScenicView,clue:arrival.hidden?"":arrivalText.textContent};
      }
      function restoreDetourCamera(saved,leg){
        clearExploreInput();
        current.exhibitSwitch?.reset();
        current.camera=saved.camera;
        current.atScenicView=saved.atScenicView;
        setTour(leg);
        setMagnification(saved.magnified);
        arrivalText.textContent=saved.clue;
        arrival.hidden=!saved.clue;
      }
      // Detours restore the exact route stop, camera and zoom.
      function visitDetour(destination){
        const progress=current.frontline;
        if(!progress)return;
        journal.escape();
        const {departure,...leg}=progress;
        if(departure){
          restoreDetourCamera(departure,leg);
        }else{
          const saved={destination,...saveDetourCamera()};
          walkGuide.leavePath();
          moveCamera(destination,{...leg,departure:saved});
          arrivalText.textContent=destination.arrivalClue;
          arrival.hidden=false;
        }
        focusInspectionAfterTravel();
      }
      if(district)districtVisit.onclick=()=>visitDetour(district);
      if(cover)coverVisit.onclick=()=>visitDetour(cover);
      if(platform[0].length || outposts.length)platformVisit.onclick=()=>{
        const progress=current.frontline, destination=nextPanel(progress);
        if(!destination)return;
        journal.escape();
        const {outpostReturn,...departure}=progress.departure;
        departure.destination=destination;
        if(outpostReturn){
          restoreDetourCamera(outpostReturn,{...progress,departure});
        }else{
          if(outposts.some(stop=>stop.alternate===destination))departure.outpostReturn=saveDetourCamera();
          moveCamera(destination,{...progress,departure});
          arrivalText.textContent=destination.arrivalClue;
          arrival.hidden=false;
        }
        focusInspectionAfterTravel();
      };
      if(crew)crewVisit.onclick=()=>visitDetour(crew);
      if(machine)machineVisit.onclick=()=>visitDetour(machine);
      function tourOrigin(){
        return {...saveDetourCamera(),scenicDeparture:current.scenicDeparture};
      }
      function visitTourStop(destination,progress){
        clearScenicReturn();
        walkGuide.leavePath();
        moveCamera(destination,progress);
        arrivalText.textContent=destination.arrivalClue;
        arrival.hidden=false;
      }
      function followStory(sequence,choice){
        if(!choice)return;
        journal.escape();
        const progress=current.frontline;
        const destination=sequence.views[choice.step];
        // Restore the visitor's detail level after an overview, even on a retry.
        const closeUp=progress?.resumeZoom ?? (!progress || inspectionArena.exploreMagnified);
        const resumeZoom=destination.overview ? closeUp : undefined;
        const turning=destination.sun==="aim" && progress?.departure?.destination?.mirror!=null;
        const departure={destination,started:performance.now(),turning};
        if(destination.haul && inspectionArena.scene.clinicLoad){
          // A second tug or a reversal starts at the height already reached.
          departure.clinicFrom=inspectionArena.scene.clinicLoad(
            progress?.departure,departure.started,motionPreference.matches)?.level;
        }
        if(destination.pinion==="wind" && destination.level){
          // Keep a fast second wind continuous even during the first turn.
          const prior=progress.departure;
          const t=motionPreference.matches?1:Math.max(0,Math.min(1,(departure.started-prior.started)/480));
          const from=prior.from??prior.destination.level;
          departure.from=from+(prior.destination.level-from)*t*t*(3-2*t);
        }
        if(destination.seedPocket)
          departure.order=(progress.departure.pollen??[]).map(visit=>visit.slot);
        if(destination.underleaf){
          departure.order=progress.departure.order;
          departure.count=destination.underleaf==="open"?3:0;
          departure.error=null;
        }
        if(destination.bellows){
          // A rapid second stroke starts where the first needle is, even mid-swing.
          const prior=progress?.departure;
          const previous=prior?.destination;
          departure.pressure=previous?.bellows && destination.bellows!=="idle" ?
            inspectionArena.scene.bellowsPressure({stage:previous.bellows,level:previous.level,
              from:prior.pressure,still:motionPreference.matches,elapsed:departure.started-prior.started}) : 0;
        }
        visitTourStop(destination,{origin:progress?.origin??tourOrigin(),storyStep:choice.step,
          log:nextLog(progress,choice,destination),onTrail:sequence===trail,atHall:sequence===hall,resumeZoom,departure});
        setMagnification(destination.overview ? false : closeUp);
        focusInspectionAfterTravel();
      }
      if(world==="rain-gardens")current.openBed=()=>followStory(trail,{step:10});
      if(trail)threadVisit.onclick=()=>followStory(trail,storyOptions(trail,null)[0]);
      if(hall)hallVisit.onclick=()=>followStory(hall,storyOptions(hall,null)[0]);
      if(story)storyButtons.forEach((button,index)=>{
        button.onclick=()=>{
          const progress=current.frontline;
          const sequence=currentStory(progress);
          followStory(sequence,storyOptions(sequence,progress)[index]);
        };
      });
      frontlineVisit.hidden=false;
      frontlineVisit.onclick=()=>{
        journal.escape();
        const progress=current.frontline;
        if(progress && (progress.storyStep!=null || progress.index===stops.length-1)){
          const {origin}=progress;
          clearExploreInput();
          current.exhibitSwitch?.reset();
          current.camera=origin.camera;
          current.atScenicView=origin.atScenicView;
          current.scenicDeparture=origin.scenicDeparture;
          scenicReturn.hidden=!origin.scenicDeparture;
          setTour(null);
          setMagnification(origin.magnified);
          arrivalText.textContent=origin.clue;
          arrival.hidden=!origin.clue;
        }else{
          const origin=progress?.origin??tourOrigin();
          const index=progress ? progress.index+1 : 0;
          visitTourStop(stops[index],{origin,index});
        }
        focusInspectionAfterTravel();
      };
    }
    for(const [button, stop] of [[visitPlace,place],[sideVisit,offeredSide]]){
      if(!stop)continue;
      button.textContent="Visit "+stop.name;
      button.onclick=()=>{
        clearScenicReturn();
        walkGuide.leavePath();
        moveCamera(stop);
        if(stop.arrivalClue){
          arrivalText.textContent=stop.arrivalClue;
          arrival.hidden=false;
        }
        focusInspectionAfterTravel();
      };
      button.hidden=false;
    }
    current.name=layout.name??current.name;
    updateInspectionLabels();
    let previous=performance.now();
    // Claim the visible angle before the camera integrates a turn and a step
    // together. A straight step still follows the original route bearing.
    current.beginTurn=()=>{
      const departure=current.frontline?.departure, detail=departure?.destination;
      if(detail?.detailYaw==null || departure.freeLook)return;
      if(inspectionArena.exploreMagnified)current.camera.yaw=detail.detailYaw;
      departure.freeLook=true;
    };
    function updateView(pose,walked,now){
      const departure=current.frontline?.departure;
      if(departure?.destination?.detailYaw!=null && (walked || pose.y!==0 || pose.crouching))departure.freeLook=true;
      if(scenicView){
        const distance=Math.hypot(pose.x-scenicView.x,pose.z-scenicView.z);
        const facing=Math.cos(pose.yaw-scenicView.yaw);
        const level=Math.abs(pose.y-scenicFloor);
        if(current.atScenicView){
          if(distance>1.25 || facing<Math.cos(Math.PI/6) || level>.45){
            current.atScenicView=false;
            clearArrivalClue();
          }
        }else if((walked || (renderedPose && pose.yaw!==renderedPose.yaw)) &&
            distance<=.9 && facing>=Math.cos(Math.PI/9) && level<=.45){
          current.atScenicView=true;
          showScenicClue();
        }
      }
      if(walked)journal.moved(pose);
      walkGuide.update(pose,walked);
      renderPose(pose,now);
    }
    current.faceNorth=()=>{
      const departure=current.frontline?.departure;
      if(departure?.destination?.detailYaw!=null)departure.freeLook=true;
      current.camera.yaw=0;
      updateView(current.camera.step(0,exploreTouch),false,renderedAt);
    };
    function draw(now){
      const {x,z}=current.camera;
      if(current.frontline?.departure?.destination?.detailYaw!=null &&
         exploreTouch.has("ArrowLeft")!==exploreTouch.has("ArrowRight"))current.beginTurn();
      const pose=current.camera.step((now-previous)/1000,exploreTouch);
      previous=now;
      updateView(pose,pose.x!==x || pose.z!==z,now);
      current.frame=requestAnimationFrame(draw);
    }
    const firstFrame=await new Promise(resolve=>requestAnimationFrame(resolve));
    if(request!==inspectionRequest)return;
    if(destination==="walk" && !walkGuide.startFromJournal()){
      element("journal-status").textContent="This edition of "+current.name+" has no guided walk.";
    }
    if(returning)previousCityButton.hidden=true;
    if(atlasReturn){
      if(atlasReturn.lifted)current.exhibitSwitch?.restoreAlternate();
      // A landing in draw() may advance the story and replace this clue.
      arrivalText.textContent=atlasReturn.clue;
      arrival.hidden=!atlasReturn.clue;
    }
    draw(firstFrame);
    current.ready=true;
    expandViewButton.hidden=false;
    magnifyButton.disabled=false;
    current.magnify=on=>{
      if(inspectionArena.exploreMagnified===on)return;
      if(current.frontline?.resumeZoom!=null)current.frontline.resumeZoom=on;
      setMagnification(on);
      // Keep the camera and animation instant from the displayed frame, including for immediate postcards.
      renderPose(renderedPose,renderedAt);
    };
    magnifyButton.onclick=()=>{
      current.magnify(!inspectionArena.exploreMagnified);
      inspectionView.focus({preventScroll:true});
    };
    current.revision=layout.mapRevision;
    if(returning){
      current.previousVisit=null;
      if(previousVisit.camera && !sameRevision)
        element("journal-status").textContent="The city was updated. You are back at the entrance.";
    }
    if(destinationWorld && !returning && destination==="entrance" && clue && current.camera===entranceCamera){
      arrival.hidden=false;
      arrivalText.textContent=clue;
    }
    function rememberSpot(){
      current.scenicDeparture ??= {
        camera:current.camera, magnified:inspectionArena.exploreMagnified,
        atScenicView:current.atScenicView, frontline:current.frontline, clue:arrival.hidden ? "" : arrivalText.textContent,
        resumeWalk:walkGuide.pauseForScenicView()
      };
      scenicReturn.hidden=false;
    }
    if(scenicView){
      if(current.atScenicView && !atlasReturn)showScenicClue();
      scenicButton.title=scenicView.name;
      scenicButton.onclick=()=>{
        journal.escape();
        rememberSpot();
        moveCamera(scenicView);
        current.atScenicView=true;
        showScenicClue();
        focusInspectionAfterTravel();
      };
      scenicButton.hidden=false;
    }
    scenicReturn.onclick=()=>{
      const departure=current.scenicDeparture;
      if (!departure) return;
      journal.escape();
      clearExploreInput();
      clearArrivalClue();
      current.exhibitSwitch?.reset();
      current.camera=departure.camera;
      setTour(departure.frontline);
      current.atScenicView=departure.atScenicView;
      setMagnification(departure.magnified);
      if (departure.clue) {
        arrivalText.textContent=departure.clue;
        arrival.hidden=false;
      }
      departure.resumeWalk?.(current.camera);
      clearScenicReturn();
      focusInspectionAfterTravel();
    };
    current.visitAtlas=(key,remember=true)=>{
      const target={"atlas-front":stops[0],"atlas-crew":crew,"atlas-machine":machine}[key];
      if(!target)return;
      journal.escape();
      if(remember)rememberSpot();
      moveCamera(target);
      inspectionPanel.toggleAttribute("data-atlas-arrival",!remember);
      arrivalText.textContent=target.arrivalClue;
      arrival.hidden=false;
      focusInspectionAfterTravel();
    };
    if(destination.startsWith("atlas-"))current.visitAtlas(destination,false);
    postcard.ready(world,()=>current.frontline ? sectors[world].name : current.name,()=>{
      if(current.atScenicView)return scenicView.name;
      const stop=current.frontline?.departure?.destination ?? (current.frontline?.reverse ? reverseStop :
        current.frontline && stops[current.frontline.index]);
      if(stop && Math.hypot(renderedPose.x-stop.x,renderedPose.z-stop.z)<1.5)return stop.name;
      return postcardPlace(renderedPose);
    });
    element("inspect-hint").textContent=matchMedia("(pointer: coarse)").matches
      ? "Hold ↑↓. Drag to turn. Pinch to zoom."
      : inspectionHelp+(layout.walkSurfaces?.length ? " · J to jump" : "");
  }catch{
    if(inspection===current){
      current.failed=true;
      setExpandedView(false);
      expandViewButton.hidden=true;
      clearVisitPlaces();
      current.restoreStoryScene?.();
      inspectionArena?.releaseTray();
      current.exhibitSwitch?.close();
      clearMagnifier();
      cancelAnimationFrame(current.frame);
      updateInspectionHeading();
      journal.failed();
      previousCityButton.disabled=false;
      element("inspect-hint").textContent=previousVisit
        ? "Could not load this area. Return to "+inspectionWorldName(previousVisit.world)+" or choose a city in the journal."
        : "Could not load this area. Exit exploration and try again.";
    }
  }
}
for(const id of ["inspect-lobby","inspect-waiting"]){
  element(id).addEventListener("click",event=>openInspection(event.currentTarget));
}
element("inspect-close").addEventListener("click",()=>closeInspection());
function dismissInspectionLayer() {
  if(!inspectionPanel.classList.contains("expanded-view"))return journal.escape()||walkGuide.escape();
  expandViewButton.click();
  return true;
}
inspectionPanel.addEventListener("cancel",event=>{
  event.preventDefault();
  if(!dismissInspectionLayer())closeInspection();
});
inspectionPanel.addEventListener("close",()=>{if(!inspectionPanel.open&&inspection)closeInspection()});
inspectionPanel.addEventListener("keydown",event=>{
  // Repeated native dialog cancellations can become non-cancelable.
  // Leave nested dialogs, search fields and selects to their own Escape handling.
  if(event.key==="Escape" && !event.defaultPrevented && !event.isComposing &&
     event.target.closest("dialog")===inspectionPanel && !event.target.matches("input, select, textarea")){
    if(event.repeat || dismissInspectionLayer())event.preventDefault();
    return;
  }
  if(event.code!=="KeyF" || event.altKey || event.metaKey || event.ctrlKey || event.shiftKey ||
     !inspection?.ready || !event.target.matches("button, canvas"))return;
  event.preventDefault();
  if(!event.repeat)expandViewButton.click();
});

inspectionView.addEventListener("keydown",event=>{
  if(event.altKey||event.metaKey)return;
  if(!event.ctrlKey && !event.repeat && /^(Digit|Numpad)[1-5]$/.test(event.code) &&
     inspection?.pickDetail?.(Number(event.code.at(-1))-1)){
    event.preventDefault();
    return;
  }
  if(event.code==="KeyN" && !event.ctrlKey && inspection?.ready){
    event.preventDefault();
    if(!event.repeat)inspection.faceNorth();
    return;
  }
  if(event.code==="KeyZ" && !event.ctrlKey && inspection?.ready){
    event.preventDefault();
    if(!event.repeat)inspection.magnify(!inspectionArena.exploreMagnified);
    return;
  }
  if(event.code==="KeyJ"&&!event.repeat&&inspection?.camera?.setKey(event.code,true)){
    event.preventDefault();
    return;
  }
  if(controls.has(event.code)){
    event.preventDefault();
    if(!event.repeat && (event.code==="ArrowLeft" || event.code==="ArrowRight"))inspection?.beginTurn?.();
    if(!event.repeat)inspection?.camera?.setKey(event.code,true);
  }
});
window.addEventListener("keyup",event=>inspection?.camera?.setKey(event.code,false));
inspectionView.addEventListener("blur",()=>{
  inspection?.camera?.clear();
  releaseExploreDrag();
});
function clearExploreInput() {
  inspection?.camera?.clear();
  exploreTouch.clear();
  releaseExploreDrag();
}
window.addEventListener("blur",clearExploreInput);
document.addEventListener("visibilitychange",()=>{if(document.hidden)clearExploreInput()});
let socket=null, identity=null, snapshot=null, connecting=false;
let joinVersion=0, joinSelection=null;
const returnButton=element("reconnect-game");
const reconnect=initGameReconnect({button:returnButton,status:element("reconnect-status"),join:openRoom});
const cancelReturn=document.createElement("button");
cancelReturn.id="cancel-return";
cancelReturn.type="button";
cancelReturn.className="dark-button";
cancelReturn.textContent="Cancel return";
cancelReturn.hidden=true;
returnButton.after(cancelReturn);
cancelReturn.addEventListener("click",()=>{
  // Only the preflight can be cancelled locally. Leave room owns an established socket.
  if(!socket && joinSelection?.resumeProof && reconnect.cancelPending())leaveRoom("",returnButton);
});
arena.heldDevice.prepareEntry(reconnect.handHint);
let yaw=0,lastFrame=0,lastInput="",lastSent=0,lastPulse=-Infinity,frameId=0;
const refreshMovementMs=160, pauseInputMs=500;
let lastStateAt=0, awaitingState=false, quietBefore=-Infinity;
let connectionTimer,feedbackTimer,roundStartTimer;
let roomLayoutRequest;
let socialReturnChannel;
let adminAccessVersion=0, canOpenAdmin=false, lastRoomService="";
let knownProfileId=null, banJoinCheck=null;
let roomAccountId=null;
let restoreAdminFocus=false;
let commandSequence=0;
let commandNumbers=new WeakMap();
let healthRetry,healthVersion=0;
let hadMouseLock=false,mouseUnavailable=false;
const defaultHint=element("control-hint").textContent;
const teamName=team=>team==="cyan"?"Cyan":"Amber";

function showError(message,roomError=null) {
  fullRoomError=roomError;
  element("play-account").hidden=true;
  element("join-error").textContent=message;
  element("join-error").hidden=!message;
}
function setBusy(value) {
  connecting=value;
  if(!returnButton.hidden)returnButton.disabled=value;
  element("inspect-lobby").disabled=value||!worldField.value;
  const join=element("join");
  if(!value){
    element("leave-loading").hidden=true;
    cancelReturn.hidden=true;
  }
  nameField.readOnly=roomField.readOnly=value;
  for(const control of [worldField,sizeField,outfits,previewPicker,element("new-code")])control.disabled=value;
  worldField.disabled=value||!worldField.value;
  modeField.disabled=value||modeField.hidden||!modeChoices.length;
  sizeField.disabled=value||inheritedAccess||creationMode==="ranked";
  accessField.disabled=value||inheritedAccess;
  updateJoinAction();
  if(value)joinLabel.textContent=roomField.value?"Joining "+roomField.value+"…":"Finding a match…";
  if(value)join.focus({preventScroll:true});
}
function setNetwork(online) {
  healthVersion++;
  clearTimeout(healthRetry);
  const network=element("health");
  network.dataset.state=online?"up":"down";
  network.textContent=online?"Server online":"Server offline";
  if(!online)healthRetry=setTimeout(checkHealth,2500);
}
async function readJson(path,signal=AbortSignal.timeout(8000)) {
  const response=await fetch(path,{cache:"no-store",signal});
  if(!response.ok)throw Object.assign(new Error("Request failed"),{status:response.status});
  return response.json();
}
async function checkHealth() {
  const requestVersion=++healthVersion;
  let online=false;
  try{online=(await readJson("/health")).status==="ok"}catch{}
  // A newer probe or an established game connection supersedes an older response.
  if(requestVersion===healthVersion)setNetwork(online);
}
window.addEventListener("online",checkHealth);
checkHealth();

element("new-code").addEventListener("click",()=>{
  const bytes=crypto.getRandomValues(new Uint8Array(4));
  roomField.value="PY-"+Array.from(bytes,n=>n.toString(16).padStart(2,"0")).join("").toUpperCase();
  roomField.setCustomValidity("");
  roomField.focus();
  roomField.select();
  scheduleAccessLookup();
});

function occupiedSeats(info) {
  const active=info?.activeCount, held=info?.heldCount;
  return Number.isSafeInteger(active)&&active>=0&&Number.isSafeInteger(held)&&held>=0 ? active+held : null;
}
function setRosterCount(id,value) {
  const node=element(id);
  const text=String(value);
  if(node.textContent!==text)node.textContent=text;
}
function showSeatCounts(node,info) {
  const active=info?.activeCount, held=info?.heldCount;
  const valid=occupiedSeats(info)!==null;
  const label=valid?"Active "+active+" · Reserved "+held:"";
  if(node.textContent!==label){
    node.replaceChildren();
    if(valid){
      const activePair=document.createElement("span"),reservedPair=document.createElement("span");
      activePair.textContent="Active "+active;
      reservedPair.textContent="Reserved "+held;
      node.append(activePair," · ",reservedPair);
    }
  }
  const hidden=!valid;
  if(node.hidden!==hidden)node.hidden=hidden;
}
function updateModeChoices(){
  const invited=inviteRoom!==null && roomField.value.trim().toUpperCase()===inviteRoom;
  const checkingInvite=invited && !inheritedAccess && !(admissionRequest?.room===inviteRoom && typeof admissionRequest.exists==="boolean");
  const hostSettings=inheritedAccess||checkingInvite;
  const effectiveMode=hostConfig?.mode??creationMode;
  const hostSize=hostConfig?.teamSize;
  const validHostSize=[1,2,3,5,8].includes(hostSize);
  const fareMode=hostSettings?hostConfig?.mode:effectiveMode;
  const fareSize=hostSettings?(validHostSize?hostSize:null):effectiveMode==="ranked"?5:Number(preferredTeamSize);
  const fareName=fareMode?modeName(fareMode):"Host’s mode";
  const fareSeats=fareSize?fareSize+"v"+fareSize+" · "+(fareSize*2)+" players":"Team size set by host";
  if(element("fare-mode").textContent!==fareName)element("fare-mode").textContent=fareName;
  if(element("fare-size").textContent!==fareSeats)element("fare-size").textContent=fareSeats;
  for(const radio of modeField.querySelectorAll('input[name="gameMode"]')){
    radio.checked=(!hostSettings||Boolean(hostConfig?.mode)) && radio.value===effectiveMode;
  }
  modeField.hidden=hostSettings;
  element("panorama-mode-menu").hidden=hostSettings;
  modeField.disabled=connecting||hostSettings||!modeChoices.length;
  sizeField.value=validHostSize?String(hostSize):effectiveMode==="ranked"?"5":preferredTeamSize;
  sizeField.disabled=connecting||hostSettings||effectiveMode==="ranked";
  for(const label of modeField.querySelectorAll("[data-mode-size]")){
    const size=label.closest("label").querySelector("input").value==="ranked"?5:Number(preferredTeamSize);
    label.textContent=size+"v"+size+" · "+size*2+" players";
  }
  element("creation-settings").hidden=inheritedAccess;
  element("arda-room-settings").hidden=hostSettings;
  element("entry-title").textContent=hostSettings?"Room invitation":"Match setup";
  const hostInfo=[hostConfig?.mode && modeName(hostConfig.mode),
    validHostSize?hostSize+"v"+hostSize+" · "+hostSize*2+" players":null].filter(Boolean);
  modeHint.textContent=checkingInvite?"Room mode and team size are set by the host.":inheritedAccess?(hostInfo.length?hostInfo.join(" · "):"Room mode and team size are set by the host."):
    !modeChoices.length?"Loading game modes…":"";
  const rankedHost=element("ranked-lobby");
  if(!socket){
    if(rankedHost && creationMode==="ranked" && !hostSettings)rankedRating.show(rankedHost);
    else rankedRating.hide();
  }
  if(!worldChoices.length){updateInspectionLabels();return;}
  const choices=worldChoices.filter(world=>{
    if(effectiveMode==="relay-run")return Boolean(world.relay);
    if(effectiveMode==="zone-control")return Object.hasOwn(world,"zone")?Boolean(world.zone):zoneWorlds.has(world.key);
    return true;
  });
  const cities=choices.filter(world=>cityCountries.has(world.key));
  const archived=choices.filter(world=>!cityCountries.has(world.key));
  const desired=hostConfig?.world??creationWorld;
  const selected=choices.find(world=>world.key===desired)??cities[0]??archived[0];
  const showArchive=archiveOpen||!cities.length||Boolean(selected&&!cityCountries.has(selected.key));
  archiveButton.hidden=hostSettings||!archived.length||!cities.length;
  archiveButton.disabled=connecting;
  archiveButton.setAttribute("aria-expanded",String(showArchive));
  archiveButton.textContent=showArchive?"Hide archive":"Show archive";
  const shown=showArchive?[...cities,...archived]:cities;
  if(shown.length!==worldField.options.length||shown.some((world,i)=>world.key!==worldField.options[i].value)){
    const groups=[];
    for(const [label,worlds] of [["Cities",cities],["Archive",showArchive?archived:[]]]){
      if(!worlds.length)continue;
      const group=document.createElement("optgroup");
      group.label=label;
      for(const world of worlds){
        group.append(new Option(sectors[world.key]?.name??world.name,world.key));
      }
      groups.push(group);
    }
    worldField.replaceChildren(...groups);
  }
  worldField.value=selected?.key??"";
  updateInspectionLabels();
  // A preview opened while access was pending must now load the confirmed room world.
  if(inspection?.opener===lobbyInspect && !inspection.fromJournal && selected?.key===hostConfig?.world && inspection.world!==selected?.key){
    closeInspection(false);
    void openInspection(lobbyInspect);
  }
}
modeField.addEventListener("change",event=>{
  if(event.target.name!=="gameMode" || !event.target.checked)return;
  creationMode=event.target.value;
  updateModeChoices();
});
sizeField.addEventListener("change",()=>{preferredTeamSize=sizeField.value;updateModeChoices();});
worldField.addEventListener("change",()=>{creationWorld=worldField.value;updateInspectionLabels();});
archiveButton.addEventListener("click",()=>{
  archiveOpen=archiveButton.getAttribute("aria-expanded")!=="true";
  if(!archiveOpen&&!cityCountries.has(creationWorld))creationWorld="yerevan";
  updateModeChoices();
  worldField.focus();
});
function refreshAccessLater(room,expectedRequest) {
  clearTimeout(admissionTimer);
  admissionTimer=setTimeout(()=>{
    if(document.hidden || joinSelection || admissionRequest!==expectedRequest || roomField.value.trim().toUpperCase()!==room)return;
    admissionRequest=null;
    lookupAccess();
  },5000);
}
function renderRoomAccessStatus(){
  let message;
  if(roomLookupStatus==="checking")message="Checking room access…";
  else if(roomLookupStatus==="unavailable")message="Room access is unavailable. The server will check when you join.";
  else {
    const existing=roomLookupStatus==="existing" || roomLookupStatus==="full";
    const prefix=roomLookupStatus==="full"?"Room full · ":existing?"Existing room · ":"";
    if(lobbyProfileId===undefined)message=prefix+"Play will check your account.";
    else if(!lobbyProfileId)message=prefix+"Verified account required to play.";
    else if(banJoinCheck)message=prefix+"Check your account access before joining.";
    else if(roomLookupStatus==="full")message="Room full. All seats are active or reserved.";
    else if(existing)message="Existing room · Ready to join.";
    else if(roomLookupStatus==="new")message="Ready to create a room with this code.";
    else message="Ready to play.";
  }
  if(accessStatus.textContent!==message)accessStatus.textContent=message;
}
function lookupAccess() {
  const room=roomField.value.trim().toUpperCase();
  if(!validRoomCode(room))return Promise.resolve(null);
  if(admissionRequest?.room===room)return admissionRequest.pending;
  const request={room};
  admissionRequest=request;
  const isCurrent=()=>admissionRequest===request && roomField.value.trim().toUpperCase()===room;
  if(room===inviteRoom){
    if(roomLookupStatus!=="existing" && roomLookupStatus!=="full" && roomLookupStatus!=="new"){
      roomLookupStatus="checking";
      renderRoomAccessStatus();
    }
    updateJoinAction();
  }
  request.pending=(async()=>{
    try{
      const info=await readJson("/api/rooms/"+encodeURIComponent(room)+"/access");
      if(!isCurrent())return null;
      if(info.exists!==false&&!(info.exists===true&&["open","verified"].includes(info.accessMode)))throw Error();
      if(room===inviteRoom && info.exists===false && info.accessMode!==null)throw Error();
      request.exists=info.exists;
      panorama.setRoom(room,info);
      hostConfig=info.exists?info.roomConfig:null;
      request.occupied=info.exists?occupiedSeats(info):null;
      if(fullRoomError?.room===room && !fullRoomError.updated && request.occupied!=null){
        const previous=fullRoomError.occupied;
        fullRoomError.occupied=request.occupied;
        if(previous!=null && request.occupied<previous)
          showError("Room occupancy changed. Try joining again.",{...fullRoomError,updated:true});
      }
      inheritedAccess=info.exists;
      updateModeChoices();
      accessField.value=info.exists?info.accessMode:creationAccess;
      accessField.disabled=connecting||inheritedAccess;
      const teamSize=hostConfig?.teamSize;
      const full=Number.isInteger(teamSize) && teamSize>0 && request.occupied!==null && request.occupied>=teamSize*2;
      roomLookupStatus=info.exists?(full?"full":"existing"):"new";
      renderRoomAccessStatus();
      showSeatCounts(element("prejoin-seat-counts"),info.exists?info:null);
      updateJoinAction();
      if(room===inviteRoom||!element("prejoin-seat-counts").hidden)refreshAccessLater(room,request);
      return info;
    }catch{
      if(isCurrent()){
        panorama.setRoom(room,null);
        admissionRequest=null;
        inheritedAccess=false;
        hostConfig=null;
        updateModeChoices();
        accessField.disabled=connecting;
        roomLookupStatus="unavailable";
        renderRoomAccessStatus();
        if(room===inviteRoom)modeHint.textContent="Room settings are unavailable. The server will confirm them when you play.";
        showSeatCounts(element("prejoin-seat-counts"),null);
        updateJoinAction();
        if(room===inviteRoom)refreshAccessLater(room,null);
      }
      return null;
    }
  })();
  return request.pending;
}
function scheduleAccessLookup(){
  const code=roomField.value.trim().toUpperCase();
  panorama.setRoom(validRoomCode(code)?code:"",null,true);
  if(fullRoomError && fullRoomError.room!==roomField.value.trim().toUpperCase())showError("");
  clearTimeout(admissionTimer);
  admissionRequest=null;
  inheritedAccess=false;
  hostConfig=null;
  updateJoinAction();
  updateModeChoices();
  accessField.value=creationAccess;
  accessField.disabled=connecting;
  const valid=validRoomCode(roomField.value.trim());
  roomLookupStatus=valid?"checking":"idle";
  renderRoomAccessStatus();
  showSeatCounts(element("prejoin-seat-counts"),null);
  if(valid)admissionTimer=setTimeout(lookupAccess,160);
}
accessField.addEventListener("change",()=>{if(!inheritedAccess)creationAccess=accessField.value;});
const previewPicker=element("preview-device");
const previewDevices=playableTiles;
previewPicker.replaceChildren(...previewDevices.map(device=>new Option(device.label,device.key)));
previewPicker.value="m4a4";
const lobbyAccount=element("lobby-account");
function saveAccountDraft(fromPlay){
  // Ranked, objective modes and existing rooms can override the controls.
  // Restore the player's own choices and reapply those limits on return.
  const draft={fromPlay,name:nameField.value,room:roomField.value,mode:creationMode,
    world:creationWorld,teamSize:preferredTeamSize,access:creationAccess,archiveOpen,
    modelId:selectedModel(),previewDevice:previewPicker.value};
  if(inviteRoom && draft.room.toUpperCase()===inviteRoom){
    draft.invite=inviteWorlds.length===1?{world:inviteWorlds[0]}:{};
  }
  try{
    sessionStorage.setItem(accountDraftKey,JSON.stringify(draft));
    history.replaceState({...history.state,lobbyAccountOpener:true},"");
  }catch{}
}
for(const link of [lobbyAccount,element("play-account"),element("lobby-register"),element("lobby-signin")]){
  link.addEventListener("click",event=>{
    if(event.defaultPrevented || event.button!==0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey)return;
    saveAccountDraft(link!==lobbyAccount);
  });
}
function restoreAccountDraft(draft){
  if(!draft)return false;
  nameField.value=draft.name.slice(0,nameField.maxLength);
  roomField.value=draft.room.slice(0,roomField.maxLength);
  const savedMode=draft.mode==="classic"?"casual":draft.mode;
  if(typeof savedMode==="string" && (!modeChoices.length||modeChoices.some(mode=>mode.key===savedMode)))creationMode=savedMode;
  creationWorld=typeof draft.world==="string"?draft.world:"";
  archiveOpen=draft.archiveOpen===true;
  creationAccess=draft.access==="verified"?"verified":"open";
  if(Array.from(sizeField.options).some(option=>option.value===draft.teamSize))preferredTeamSize=sizeField.value=draft.teamSize;
  if(outfitLabels.has(draft.modelId))form.elements.namedItem("modelId").value=draft.modelId;
  if(previewDevices.some(device=>device.key===draft.previewDevice))previewPicker.value=draft.previewDevice;
  return true;
}
let accountReturnFocus=restoreAccountDraft(accountReturn)?(accountReturn.fromPlay?element("join"):lobbyAccount):null;
window.addEventListener("pageshow",event=>{
  const cachedDraft=event.persisted?takeAccountReturn(true):null;
  if(restoreAccountDraft(cachedDraft)){
    scheduleAccessLookup();
    outfits.dispatchEvent(new Event("change",{bubbles:true}));
    accountReturnFocus=cachedDraft.fromPlay?element("join"):lobbyAccount;
  }
  if(accountReturnFocus){accountReturnFocus.focus();accountReturnFocus=null;}
});
roomField.addEventListener("input",scheduleAccessLookup);
document.addEventListener("visibilitychange",()=>{
  if(!document.hidden&&!joinSelection)scheduleAccessLookup();
});
scheduleAccessLookup();

let previewFinishes={}, previewInventoryVersion=0, previewInventoryReady=null;
renderLobbyWeaponIcons(element("preview-weapon-icons"),previewFinishes);

async function loadPreviewFinishes() {
  const version=++previewInventoryVersion;
  const finishes={};
  let ready=false;
  try {
    const wallet=readJson("/api/economy/state").catch(error=>{
      if(error.status===401)return null;
      throw error;
    });
    const [state,session]=await Promise.all([wallet,readJson("/api/identity/me")]);
    const account=state?.accounts[0];
    // A first-time guest has no wallet and sees the default model.
    if(!state && !session.authenticated && session.status==="guest")ready=true;
    if(account && account.id===state.profileId && (!session.authenticated || session.profileId===state.profileId)){
      ready=true;
      const equipped=account.equippedItemIdsBySlot??{1:account.equippedItemId};
      for(const [slot,itemId] of Object.entries(equipped)){
        const item=state.items.find(item=>item.id===itemId&&item.owner===account.id);
        finishes[slot]=deviceSkin(Number(slot),item?.skinId);
      }
    }
  } catch {
    // The base meshes are available before a player has a wallet.
  }
  if(version!==previewInventoryVersion)return;
  previewInventoryReady=ready;
  if (!socket && !reconnect.handHint && (finishes[defaultWeaponSlot]??null)!==(previewFinishes[defaultWeaponSlot]??null)) {
    arena.heldDevice.prepareEntry(null,finishes[defaultWeaponSlot]);
  }
  previewFinishes=finishes;
  renderLobbyWeaponIcons(element("preview-weapon-icons"),previewFinishes);
  refreshPreview();
}

async function showModelPreview() {
  const {drawAvatarPreview}=await import("./avatar-preview.js");
  const preview=element("model-preview");
  const modelId=selectedModel(), name=outfitLabels.get(modelId);
  const device=previewDevices.find(device=>device.key===previewPicker.value);
  const finish=previewFinishes[device.slot];
  const equipment=device.label+" · "+(finish?finish[0].toUpperCase()+finish.slice(1):"Base finish");
  const outfitDescription=outfits.querySelector('input:checked')?.dataset.description;
  element("outfit-description").textContent=[name,outfitDescription,equipment,device.effect].filter(Boolean).join(" · ");
  preview.setAttribute("aria-label",name+" holding "+equipment);
  preview.hidden=false;
  drawAvatarPreview(preview,modelId,null,undefined,device.slot,finish);
  // The lobby portrait shows the starting weapon.
  const held=previewDevices.find(item=>item.slot===defaultWeaponSlot);
  const heldFinish=previewFinishes[defaultWeaponSlot];
  const portrait=element("panorama-avatar");
  drawAvatarPreview(portrait,modelId,null,-0.34,held.slot,heldFinish);
  const finishLabel=previewInventoryReady===null?"Loading finish":previewInventoryReady?(heldFinish??"Base finish"):"Finish unavailable";
  const heldName=held.label+" · "+finishLabel;
  element("panorama-gear").textContent=name+" · "+heldName;
  portrait.setAttribute("aria-label",name+" holding "+heldName);
  const retry=element("retry-preview");
  if(document.activeElement===retry)outfits.querySelector('input[name="modelId"]:checked')?.focus();
  retry.hidden=true;
}
function refreshPreview() {
  showModelPreview().catch(()=>{
    element("model-preview").hidden=true;
    element("retry-preview").hidden=false;
  });
}
function rejectOutfit() {
  const available=Array.from(outfits.querySelectorAll("input")).find(radio=>outfitLabels.has(radio.value));
  leaveRoom("Choose an available outfit and try again.",available??element("join"));
  outfits.setAttribute("aria-describedby","outfit-description join-error");
}
outfits.addEventListener("change",()=>{
  outfits.setAttribute("aria-describedby","outfit-description");
  showError("");refreshPreview();
});
element("retry-preview").addEventListener("click",refreshPreview);
previewPicker.addEventListener("change",refreshPreview);
let previousPickerWheel=-Infinity;
previewPicker.addEventListener("wheel",event=>{
  if(document.activeElement!==previewPicker||previewPicker.disabled||event.ctrlKey||event.metaKey||!event.deltaY)return;
  event.preventDefault();
  const now=performance.now();
  if(now-previousPickerWheel<180)return;
  previousPickerWheel=now;
  const count=previewPicker.options.length;
  if(count){
    previewPicker.selectedIndex=(previewPicker.selectedIndex+Math.sign(event.deltaY)+count)%count;
    refreshPreview();
  }
},{passive:false});
window.addEventListener("focus",()=>{if(!socket&&!connecting)loadPreviewFinishes();});
window.addEventListener("pageshow",loadPreviewFinishes);
refreshPreview();

async function loadWorldChoices() {
  const retry=element("retry-worlds");
  retry.setAttribute("aria-disabled","true");
  if(!joinSelection)setBusy(false);
  try{
    const [catalog,modes]=await Promise.all([readJson("/api/worlds"),readJson("/api/modes")]);
    if(modes.platform!=="web"||!Array.isArray(modes.modes))throw new Error("Invalid web mode catalog");
    const choices=modes.modes.filter(mode=>typeof mode?.key==="string"&&mode.key&&typeof mode.name==="string"&&mode.name);
    if(!choices.length)throw new Error("No web modes available");
    const worlds=Array.isArray(catalog)?catalog:catalog.worlds;
    worldChoices=worlds.filter(world=>typeof world.key==="string"&&world.key&&typeof world.name==="string"&&world.name);
    if(!worldChoices.length)throw new Error("No worlds available");
    if(!worldChoices.some(world=>world.key===creationWorld))creationWorld="yerevan";
    modeChoices=choices;
    if(!modeChoices.some(mode=>mode.key===creationMode))creationMode=modeChoices[0].key;
    renderModes(element("arda-mode-options"),modeChoices);
    updateModeChoices();
    if(!joinSelection)setBusy(false);
    showError("");
    if(document.activeElement===retry)worldField.focus();
    retry.hidden=true;
  }catch{
    modeChoices=[];worldChoices=[];
    element("arda-mode-options").replaceChildren();
    modeHint.textContent="Modes unavailable.";
    modeField.disabled=true;
    worldField.replaceChildren(new Option("Worlds unavailable",""));
    updateInspectionLabels();
    showError("Could not load game modes and worlds. Select Retry game options to try again.");
    retry.hidden=false;
  }finally{
    retry.removeAttribute("aria-disabled");
  }
}
function requestWorldChoices(){
  if(worldListRequest)return;
  worldListRequest=loadWorldChoices().finally(()=>{
    worldListRequest=null;
    updateJoinAction();
  });
  updateJoinAction();
}
element("retry-worlds").addEventListener("click",requestWorldChoices);
requestWorldChoices();

function send(packet) {
  // The rack, wheel and team beacon bypass the canvas key handler. Apply
  // the same freshness check here, while still allowing the stop input.
  if((packet.type==="equip" || packet.type==="ping") && pauseStaleInput(performance.now()))return false;
  if(packet.type==="equip" && packet.slot!==snapshot?.players.find(p=>p.id===identity?.id)?.activeSlot){
    // A real switch cancels held fire and pending taps before the reply.
    // Re-selecting the current weapon leaves those inputs intact.
    forgetOpeningShot();
    trigger.release();
    weaponActions.cancelTouches();
  }
  if(socket?.readyState!==WebSocket.OPEN)return false;
  let sequence=commandNumbers.get(packet);
  if(sequence===undefined){
    sequence=++commandSequence;
    commandNumbers.set(packet,sequence);
  }
  const seenTimeMs=packet.type==="input"||packet.type==="jump"||packet.type==="pulse"
    ? snapshot?.inputTimeMs : undefined;
  const weaponAction=packet.type==="pulse" || packet.type==="reload";
  const observed=seenTimeMs!==undefined || weaponAction || packet.type==="equip" || packet.type==="ping"
    ? snapshot?.players.find(p=>p.id===identity?.id) : undefined;
  const seenSlot=weaponAction ? observed?.activeSlot : undefined;
  const seenEquip=weaponAction ? observed?.equipSequence : undefined;
  socket.send(JSON.stringify({...packet,sequence,seenTimeMs,seenSpawn:observed?.spawnSequence,seenSlot,seenEquip}));
  // A ready shot can reach the server before its receipt reaches this screen.
  // Offer one explicit reload in socket order. Never predict the ammo count.
  if(packet.type==="pulse" && observed?.weaponReady && observed.longAmmo?.reserve>0 &&
     observed.longAmmo.loaded===observed.longAmmo.capacity && !reloadButton.hidden && !reloadPendingUntil){
    openingShotUntil=performance.now()+pauseInputMs;
    reloadButton.setAttribute("aria-disabled","false");
  }
  // Prepare the requested art while the server decides which slot to equip.
  if(packet.type==="equip")arena.heldDevice.prioritizeEquip(packet.slot);
  return true;
}
function clearTouch() {
  cancelTouches();
  weaponActions.cancelTouches();
  touchLook=null;
  touchFire=null;
  trigger.release("touch");
  pad?.clear();
}
function clearControls() {
  forgetOpeningShot();
  clearTouch();
  trigger.release();
  keys.clear();
  if(identity&&snapshot?.phase==="playing")sendInput(true);
}
// Drop held actions across a long gap, even if animation frames stopped too.
function pauseStaleInput(now) {
  if(snapshot?.phase!=="playing" || now-lastStateAt<pauseInputMs)return false;
  if(!awaitingState){
    awaitingState=true;
    reloadButton.setAttribute("aria-disabled","true");
    clearControls();
    setScope(false);
    // The frame skips weapon status while snapshots are stale.
    element("pulse-status").textContent="Connection delayed";
    updateControlHint();
  }
  return true;
}
function canStartPractice(state) {
  return state?.phase==="waiting" && state.roomConfig?.mode==="zone-control" &&
    zoneWorlds.has(state.roomConfig.world) && state.roomConfig.teamSize===1 &&
    state.activeCount===1 && state.heldCount===0 && state.hostId===identity?.id &&
    state.players.length===1 && state.players[0].id===state.hostId && state.players[0].isBot===false;
}
function updatePracticeEntry(state) {
  const available=canStartPractice(state);
  if(!available && !practiceButton.hidden){
    if(state?.phase==="waiting" && document.activeElement===practiceButton)
      element("phase-title").focus({preventScroll:true});
    practiceButton.removeAttribute("aria-disabled");
    practiceStatus.textContent="";
  }else if(available && practiceButton.hidden && botCommandSource){
    practiceButton.setAttribute("aria-disabled","true");
    practiceStatus.textContent="Adding a practice bot…";
  }
  practiceButton.hidden=!available;
}
function canOpenFriendSeat(state) {
  return (state?.phase==="playing" || state?.phase==="finished") &&
    state.roomConfig?.mode==="zone-control" && state.roomConfig.teamSize===1 &&
    state.hostId===identity?.id && state.activeCount===2 && state.heldCount===0 && state.players.length===2 &&
    state.players.some(p=>p.id===identity.id && p.isBot===false) &&
    state.players.some(p=>p.team!==identity.team && p.isBot===true);
}
function updateFriendSeat(state) {
  const available=canOpenFriendSeat(state);
  if(seatRemoval?.accepted && !available)seatRemoval=null;
  if(available && seatRemoval)friendSeatButton.setAttribute("aria-disabled","true");
  else friendSeatButton.removeAttribute("aria-disabled");
  friendSeatButton.hidden=!available;
}
function clearPracticeNotice() {
  if(practiceNoticeTimer===null)return;
  clearTimeout(practiceNoticeTimer);
  practiceNoticeTimer=null;
  roomNotice.hidden=true;
  roomNotice.textContent="";
}
function confirmPracticeStart(state) {
  if(!pendingPractice)return;
  if(canStartPractice(state) && !pendingPractice.roundId && state.roundId===pendingPractice.waitingRoundId)return;
  const bot=state.players.find(member=>member.isBot && member.team!==identity.team);
  const firstRound=state.phase==="playing" && state.series?.round===1 && state.roundId &&
    state.roomConfig?.mode==="zone-control" && state.roomConfig.teamSize===1 && state.hostId===identity.id &&
    state.activeCount===2 && state.heldCount===0 && state.players.length===2 && bot;
  if(!firstRound || (pendingPractice.roundId && pendingPractice.roundId!==state.roundId)){
    pendingPractice=null;
    return;
  }
  pendingPractice.roundId=state.roundId;
  if(!pendingPractice.accepted)return;
  pendingPractice=null;
  showRoundStart(false);
  roomNotice.hidden=false;
  roomNotice.textContent="Practice started with "+(bot.name || "a bot")+".";
  practiceNoticeTimer=setTimeout(clearPracticeNotice,3000);
}
function sendRoomCommand(command,source="console") {
  if(!command || !identity || socket?.readyState!==WebSocket.OPEN)return false;
  if(command===removeBotCommand){
    if(seatRemoval)return false;
    seatRemoval={fromButton:source==="button",accepted:false};
    updateFriendSeat(snapshot);
  }
  if(command===practiceCommand){
    if(botCommandSource || pendingPractice || practiceButton.getAttribute("aria-disabled")==="true")return false;
    botCommandSource=source;
    if(source==="button")pendingPractice={waitingRoundId:snapshot.roundId,roundId:null,accepted:false};
    if(canStartPractice(snapshot)){
      practiceButton.setAttribute("aria-disabled","true");
      practiceStatus.textContent="Adding a practice bot…";
    }
  }
  send({type:"console",command});
  return true;
}
practiceButton.addEventListener("click",()=>{
  if(canStartPractice(snapshot))sendRoomCommand(practiceCommand,"button");
});
friendSeatButton.addEventListener("click",()=>{
  if(canOpenFriendSeat(snapshot) && sendRoomCommand(removeBotCommand,"button")){
    element("released").hidden=true;
  }
});
function releaseMouse() {
  if(document.pointerLockElement===canvas){
    hadMouseLock=false;
    document.exitPointerLock();
  }
}
function updateReleasedHint(target) {
  let hint="Select Resume controls for keyboard play, or click the arena for mouse look.";
  if(target===element("leave"))hint="Enter leaves the room. Tab to Resume controls to keep playing, or click the arena for mouse look.";
  if(target===element("resume"))hint="Press Enter to resume with the keyboard, or click the arena for mouse look.";
  element("released-hint").textContent="Round continues. "+hint;
}
function setScope(active) {
  arena.scoped=active;
  touchScope.setAttribute("aria-pressed",String(active));
  element("stage").toggleAttribute("data-scoped",active);
}
function releaseControls(moveFocus=true) {
  setScope(false);
  if(snapshot?.phase!=="playing"||postRoundShop.open)return;
  clearControls();
  releaseMouse();
  element("released").hidden=false;
  if(moveFocus&&!manual.open)element("resume").focus({preventScroll:true});
  updateReleasedHint(document.activeElement);
}
function resumeControls() {
  if(snapshot?.phase!=="playing")return;
  element("released").hidden=true;
  canvas.focus({preventScroll:true});
}
function updateControlHint() {
  const label=element("control-hint");
  if(awaitingState){
    if(label.firstElementChild?.hasAttribute("data-delayed"))return;
    label.dataset.controls??=label.textContent;
    const warning=document.createElement("span");
    warning.dataset.delayed="";
    warning.textContent="Connection delayed. Press controls again when updates resume.";
    label.replaceChildren(warning);
    return;
  }
  label.removeAttribute("data-controls");
  if(snapshot?.phase==="finished"){
    element("control-hint").textContent=restartAction(snapshot).hint;
    return;
  }
  const player=snapshot?.players.find(p=>p.id===identity?.id);
  const automatic=player?.longAmmo?.automatic===true;
  let hint=roomConfig.mode==="gun-game"
    ? defaultHint.replace("1–9 weapons · K knife","Score to advance")
    : defaultHint;
  if(document.pointerLockElement===canvas){
    hint=hint.replace("← → turn","Mouse to turn").replace("Click for mouse look · ","")
      .replace("Space to use",automatic?"Hold left mouse or Space to fire":"Click or Space to use");
  }else{
    if(automatic)hint=hint.replace("Space to use","Hold Space to fire");
    if(mouseUnavailable)hint=hint.replace("Click for mouse look · ","");
  }
  if(pad && document.pointerLockElement!==canvas){
    hint="Drag the pad to move · Push to the rim to sprint · Swipe the view to turn · Hold Fire for Auto · Tap Crouch again to stand. "+hint;
  }
  if(snapshot?.phase!=="playing"){
    label.textContent=hint;
    return;
  }
  // Reserve the longer automatic-fire hint for every weapon, including
  // while the connection warning temporarily replaces the visible text.
  label.dataset.controls=automatic?hint:hint.replace("Click or Space to use","Hold left mouse or Space to fire")
    .replace("Space to use","Hold Space to fire");
  const controls=document.createElement("span");
  controls.textContent=hint;
  label.replaceChildren(controls);
}
function hideFeedback() {
  clearTimeout(feedbackTimer);
  element("score-feedback").hidden=true;
}
function showRoundStart(playing) {
  clearTimeout(roundStartTimer);
  const notice=element("round-start");
  notice.hidden=!playing;
  if(playing)roundStartTimer=setTimeout(()=>{notice.hidden=true},3000);
}
function setRoomShare(room) {
  roomShare.hidden=!validRoomCode(room);
  const mode=roomConfig.accessMode;
  const label=element("room-share-access");
  label.hidden=roomShare.hidden||(mode!=="open"&&mode!=="verified");
  label.textContent=label.hidden?"":modeName(roomConfig.mode)+" · Verified players only";
  roomLink.value="";
  element("manual-room-link").hidden=true;
  copyStatus.textContent="";
  if(roomShare.hidden)return;
  const url=new URL(location.origin);
  url.pathname=location.pathname;
  url.searchParams.set("room",room);
  const world=identity?.roomConfig?.world;
  if(worldChoices.some(choice=>choice.key===world))url.searchParams.set("world",world);
  roomLink.value=url.href;
}
element("copy-room-link").addEventListener("click",async event=>{
  const button=event.currentTarget, session=identity, link=roomLink.value;
  if(!link||snapshot?.phase!=="waiting")return;
  let copied=false;
  try{
    if(navigator.clipboard?.writeText){
      await navigator.clipboard.writeText(link);
      copied=true;
    }
  }catch{
    // Clipboard permissions vary by browser. The same link can be copied from the field.
  }
  if(identity!==session||roomShare.hidden||roomLink.value!==link)return;
  element("manual-room-link").hidden=copied;
  copyStatus.textContent=copied?"Room link copied.":"Copy the link from the Room link field.";
  if(!copied&&document.activeElement===button){
    roomLink.focus();
    roomLink.select();
  }
});

function roomServiceUrl(path,player){
  const url=new URL(path,location.origin);
  url.searchParams.set("room",player.room);
  url.searchParams.set("playerId",player.id);
  return url.href;
}
function updateAdminLinks(){
  for(const id of ["lobby-admin","match-admin"]){
    const link=element(id);
    const available=canOpenAdmin&&(id==="lobby-admin"||identity!==null);
    if(available)link.href=id==="lobby-admin"?"/admin/":roomServiceUrl("/admin/",identity);
    else {
      if(document.activeElement===link){
        if(id==="lobby-admin")element("player-name").focus();
        else if(snapshot?.phase==="playing")releaseControls();
        else element("match-social").focus();
      }
      link.removeAttribute("href");
    }
    link.hidden=!available;
  }
}
function updateJoinAction(){
  const create=!connecting && !banJoinCheck && inviteRoom!==null && admissionRequest?.room===inviteRoom &&
    roomField.value.trim().toUpperCase()===inviteRoom && admissionRequest.exists===false;
  const hint=element("invite-create-hint"), join=element("join");
  join.setAttribute("aria-disabled",String(connecting || (!worldField.value && !worldListRequest)));
  hint.hidden=!create;
  if(create)join.setAttribute("aria-describedby",hint.id);
  else join.removeAttribute("aria-describedby");
  if(connecting)return;
  const label=banJoinCheck?"Check access and join":create?"Create room":"Play";
  if(joinLabel.textContent!==label)joinLabel.textContent=label;
}
function setBanCaseVisible(banned,profileId=knownProfileId){
  const link=element("ban-case");
  if(banned){
    banJoinCheck={profileId};
    link.href="/admin/#own-cases";
  }
  else link.removeAttribute("href");
  link.hidden=!banned;
  renderRoomAccessStatus();
  updateJoinAction();
}
async function readOwnAccess(){
  const access=await readJson("/api/admin/me");
  if(typeof access?.profileId!=="string" || !access.profileId.trim() || typeof access.banned!=="boolean")
    throw new Error("Incomplete account access response.");
  return access;
}
async function checkAdminAccess(){
  const version=++adminAccessVersion;
  let allowed=false, banned=null, profileId=null;
  try{
    const access=await readOwnAccess();
    profileId=access.profileId;
    banned=access.banned;
    allowed=!banned&&(access.role==="owner"||access.role==="admin");
  }catch(error){
    if(error.status===401 && !banJoinCheck)banned=false;
  }
  if(version!==adminAccessVersion)return;
  if(profileId || banned===false)element("lobby-signin-options").hidden=Boolean(profileId);
  if(banned!==null && banJoinCheck?.profileId && profileId!==banJoinCheck.profileId)return;
  canOpenAdmin=allowed;
  if(banned!==null){
    knownProfileId=profileId;
    const focusCase=banned&&document.activeElement===returnButton;
    setBanCaseVisible(banned,profileId);
    if(banned)reconnect.confirmBan();
    else reconnect.clearBan();
    if(banned&&joinSelection?.resumeProof&&!identity)leaveRoom("",element("ban-case"));
    else if(focusCase)element("ban-case").focus();
  }
  updateAdminLinks();
  if(restoreAdminFocus){
    restoreAdminFocus=false;
    if(allowed&&!element("lobby").hidden)element("lobby-admin").focus({preventScroll:true});
  }
}
element("lobby-admin").addEventListener("click",event=>{
  if(event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;
  try{sessionStorage.setItem("prism-yard.admin-opener","lobby");}catch{}
});
window.addEventListener("pageshow",()=>{
  try{
    restoreAdminFocus=sessionStorage.getItem("prism-yard.admin-opener")==="lobby";
    sessionStorage.removeItem("prism-yard.admin-opener");
  }catch{}
  checkAdminAccess();
});
window.addEventListener("focus",checkAdminAccess);
for(const id of ["match-social","match-admin"]){
  element(id).addEventListener("click",()=>{lastRoomService=id;});
}
function connectSocialReturn(player) {
  element("match-social").href=roomServiceUrl("/social/",player);
  updateAdminLinks();
  checkAdminAccess();
  socialReturnChannel?.close();
  if(!window.BroadcastChannel)return;
  const channel=new BroadcastChannel("prism-yard:return:"+player.room+":"+player.id);
  socialReturnChannel=channel;
  channel.addEventListener("message",event=>{
    if(event.data?.type!=="return-to-game"||identity!==player||!snapshot)return;
    window.focus();
    const fromAdmin=event.data.source==="admin"||(!event.data.source&&lastRoomService==="match-admin");
    if(fromAdmin&&canOpenAdmin){
      if(snapshot.phase==="playing")releaseControls(false);
      element("match-admin").focus({preventScroll:true});
    }
    else if(snapshot.phase==="playing")releaseControls();
    else if(snapshot.phase==="finished")element("restart").focus({preventScroll:true});
    else element("match-social").focus({preventScroll:true});
    channel.postMessage({type:"game-ready"});
  });
}

function leaveRoom(reason="",focusTarget=element("join")) {
  replayKeysDown.clear();
  ++joinVersion;
  joinSelection=null;
  const previousPlayer=snapshot?.players.find(player=>player.id===identity?.id);
  if(previousPlayer)reconnect.rememberHand(arena.heldDevice.handHint(previousPlayer,canvas));
  const equippedPreview=previewDevices.find(device=>device.slot===previousPlayer?.activeSlot);
  if(equippedPreview)previewPicker.value=equippedPreview.key;
  audio.environment.stop();
  audio.reset();
  arena.longEmitterFeedback.reset();
  socialReturnChannel?.close();
  socialReturnChannel=null;
  element("match-social").removeAttribute("href");
  closePostRoundShop(false);
  closeInspection(false);
  manualOpener=null;
  manualReturn.hidden=true;
  if(manual.open)manual.close();
  element("room-console").hidden=true;
  updateRosterReport(element("roster-report"),null,null);
  element("room-command-form").reset();
  element("command-result").textContent="";
  updatePracticeEntry(null);
  seatRemoval=null;
  updateFriendSeat(null);
  pendingPractice=null;
  botCommandSource=null;
  clearPracticeNotice();
  roomNotice.textContent="";
  roomNotice.hidden=true;
  clearTimeout(connectionTimer);
  roomLayoutRequest?.abort();
  roomLayoutRequest=null;
  element("restart").removeAttribute("aria-disabled");
  setScope(false); clearControls(); releaseMouse();
  const previous=socket;
  socket=null;
  roomAccountId=null;
  if(previous&&previous.readyState<WebSocket.CLOSING)previous.close();
  cancelAnimationFrame(frameId);frameId=0;
  arena.heldDevice.prepareLoadout(null);
  identity=null;snapshot=null;lastFrame=0;lastInput="";lastPulse=-Infinity;
  lastStateAt=0;awaitingState=false;quietBefore=-Infinity;
  element("control-hint").removeAttribute("data-controls");
  lastRoomService="";
  updateAdminLinks();
  remotePlayers.clear();
  deviceImpacts.reset();
  setRoomShare(null);
  updateLoadout(null);
  updateZoneHud(null);
  roomConfig=defaultConfig;layoutReady=false;pendingState=null;
  element("released").hidden=true;hideFeedback();showRoundStart(false);
  mouseUnavailable=false;updateControlHint();
  element("match").hidden=true;element("lobby").hidden=false;
  element("announcer").textContent="";
  setBusy(false);showError(reason);
  if(previousPlayer){loadPreviewFinishes();scheduleAccessLookup();}
  // Return is available from every lobby panel. Reveal the next action
  // before focusing it, even if the player opened Settings while waiting.
  const panel=focusTarget.closest("[data-panel]");
  if(panel?.hidden)panorama.select(panel.dataset.panel);
  focusTarget.focus();
}

function hasSeries(state) {
  const mode=state.roomConfig?.mode;
  return Boolean(state.series) && mode!=="casual" && mode!=="gun-game";
}

function restartAction(state) {
  if(hasSeries(state) && !state.matchCompleted && !state.series.winner){
    if(state.heldCount>0){
      return {label:"Waiting for return",blocked:true,
        hint:"A player disconnected. The series can continue when all players return."};
    }
    if(state.activeCount===state.roomConfig.teamSize*2){
      return {label:"Next round",hint:"Select Next round to continue the series."};
    }
  }
  return {label:"Play again",hint:"Select Play again to start a new match."};
}

function updateRestartAction(state) {
  const {label,blocked,hint}=restartAction(state);
  const button=element("restart");
  replayKeysDown.clear();
  element("restart-label").textContent=label;
  if(blocked)button.setAttribute("aria-disabled","true");
  else button.removeAttribute("aria-disabled");
  element("control-hint").textContent=hint;
  return hint;
}

function updateMatchClock(state,player) {
  const slots=state.gunGame?.slots;
  const stage=element("gun-stage"), clock=element("clock");
  const inLadder=Boolean(slots?.length);
  if(clock.hidden!==inLadder){
    clock.hidden=inLadder;
    stage.hidden=!inLadder;
    element("clock-label").textContent=inLadder?"Your stage":"Time left";
    clock.closest(".scoreboard").setAttribute("aria-label",inLadder?"Score and weapon stage":"Round score and time");
  }
  if(inLadder){
    const index=slots.indexOf(player.activeSlot);
    const progress=index<0?"—":(index+1)+"/"+slots.length;
    if(stage.textContent!==progress)stage.textContent=progress;
  }else{
    const seconds=Math.max(0,Math.ceil(state.remaining));
    const remaining=Math.floor(seconds/60)+":"+String(seconds%60).padStart(2,"0");
    if(clock.textContent!==remaining)clock.textContent=remaining;
  }
}

// The lobby and the match have different header heights after a phone
// rotates. Keep the action bar in reach without taking over a scrolled page.
const compactMatch = matchMedia("(max-width: 899px), (max-height: 600px)");
function alignCompactMatch() {
  if (!compactMatch.matches || manual.open || postRoundShop.open ||
      element("round-history")?.contains(document.activeElement)) return;
  element("match").scrollIntoView({block:"start",behavior:"instant"});
}
matchMedia("(orientation: landscape)").addEventListener("change",()=>{
  if (snapshot?.phase!=="playing")return;
  if(pad){
    clearTouch();
    sendInput();
  }
  if(canvas.getBoundingClientRect().bottom<=0)return;
  requestAnimationFrame(()=>{
    if (snapshot?.phase==="playing") alignCompactMatch();
  });
});

function updatePhase(state,previousPhase) {
  replayKeysDown.clear();
  const card=element("phase-card"),restart=element("restart");
  clearPracticeNotice();
  manualReturn.hidden=state.phase!=="playing";
  element("open-post-round-shop").hidden=state.phase!=="finished";
  if(postRoundShop.open){
    element("shop-round-status").textContent=state.phase==="playing"?"A new round is in progress.":
      state.phase==="waiting"?"Your room is waiting for players.":"The round has finished.";
  }
  const sharing=roomShare.contains(document.activeElement);
  setRoomShare(state.phase==="waiting"?identity.room:null);
  const readingHistory = element("round-history")?.contains(document.activeElement);
  const resuming=!previousPhase && identity?.returned===true;
  showRoundStart(state.phase==="playing" && !resuming);
  restart.removeAttribute("aria-disabled");
  element("aim").hidden=state.phase!=="playing";
  element("pulse-status").hidden=state.phase!=="playing";
  element("released").hidden=true;hideFeedback();
  element("waiting-teams").hidden=state.phase!=="waiting";
  if(state.phase==="playing"){
    element("announcer").textContent=(resuming?"Reconnected. ":"Round started. ")+modeName(roomConfig.mode)+".";
    if(!postRoundShop.open && !manual.open && !readingHistory && (sharing||previousPhase==="finished"||card.contains(document.activeElement)||document.activeElement===document.body))canvas.focus({preventScroll:true});
    card.hidden=true;
    restart.hidden=true;
    alignCompactMatch();
    return;
  }
  card.hidden=false;
  clearControls();releaseMouse();
  if(state.phase==="waiting"){
    element("phase-label").textContent="Room open";
    element("phase-title").textContent=roomConfig.teamSize===1?"Waiting for a rival":"Waiting for players";
    element("phase-detail").textContent="Share room code "+identity.room+" to fill both teams.";
    if((previousPhase==="finished" || document.activeElement===friendSeatButton || (!previousPhase && canStartPractice(state))) && !manual.open && !postRoundShop.open)
      element("phase-title").focus({preventScroll:true,focusVisible:true});
    restart.hidden=true;
  }else{
    element("phase-label").textContent=hasSeries(state)?"Round "+state.series.round+" finished":"Match finished";
    element("phase-title").textContent=state.winner?teamName(state.winner)+" wins!":"Round drawn";
    element("phase-detail").textContent=zoneResultReason(state)??("Final score · Cyan "+state.scores.cyan+" — "+state.scores.amber+" Amber");
    updateRestartAction(state);
    restart.hidden=false;
    if(!postRoundShop.open && !manual.open && !readingHistory)restart.focus({preventScroll:true});
  }
  const seriesResult=element("series-result");
  const title=element("phase-title").textContent;
  let announcement=title+(/[.!?]$/.test(title)?" ":". ")+element("phase-detail").textContent;
  if(state.phase==="finished"&&hasSeries(state)){
    const wins=state.series.wins;
    const outcome=state.winner?teamName(state.winner)+" wins the round.":"Round drawn.";
    announcement="Round "+state.series.round+" finished. "+outcome+
      " Round points. Cyan "+state.scores.cyan+", Amber "+state.scores.amber+
      ". Series wins. Cyan "+wins.cyan+", Amber "+wins.amber+".";
    if(roomConfig.mode==="zone-control")announcement+=" "+element("phase-detail").textContent;
    if(!seriesResult.hidden)announcement+=" "+seriesResult.textContent;
    const action=restartAction(state);
    if(action.blocked)announcement+=" "+action.hint;
  }
  element("announcer").textContent=announcement;
}
function applyState(state) {
  const player=state.players.find(p=>p.id===identity?.id);
  if(!player){trigger.release();return}
  if(state.roomConfig?.mode==="ranked" && state.phase==="waiting")rankedRating.show(element("ranked-match"));
  else if(state.ranked?.status==="finished" && state.ranked.matchId)rankedRating.show(element("ranked-match"),state.ranked.matchId);
  else rankedRating.hide();
  const now=performance.now();
  const acceptedDeviceImpacts=deviceImpacts.update(state,player.id);
  remotePlayers.observe(state.players,player.id,now,acceptedDeviceImpacts,state.roundId);
  const soloWaiting=state.phase==="waiting"&&state.players.length===1;
  element("inspect-waiting").hidden=!soloWaiting;
  if(inspection&&!soloWaiting){
    closeInspection(false);
    keys.clear();
    if(!manual.open)(state.phase==="waiting"?element("phase-title"):canvas).focus({preventScroll:true});
  }
  const old=snapshot, changed=old?.phase!==state.phase||old?.roundId!==state.roundId;
  roomConfig=state.roomConfig??roomConfig;
  const modeLabel=modeName(roomConfig.mode);
  if(element("match-game-mode").textContent!==modeLabel)element("match-game-mode").textContent=modeLabel;
  const rivalTeam=identity.team==="cyan"?"amber":"cyan";
  // A hit returns both the position and heading of the tagged player to spawn.
  const previousPlayer=old?.players.find(peer=>peer.id===player.id);
  if(old?.roundId!==state.roundId || !Number.isFinite(state.inputTimeMs) || state.inputTimeMs>=quietBefore)quietBefore=-Infinity;
  const expired=state.inputTimeMs<quietBefore;
  const skipShot=expired || document.hidden;
  const respawned=player.spawnSequence!=null?player.spawnSequence!==previousPlayer?.spawnSequence:
    state.scores[rivalTeam]>(old?.scores[rivalTeam]??0);
  if(changed || respawned || previousPlayer?.activeSlot!==player.activeSlot ||
     previousPlayer?.equipSequence!==player.equipSequence){
    // Also catch authoritative weapon changes such as Gun Game progression.
    reloadPendingUntil=0;
    forgetOpeningShot();
    weaponActions.cancelTouches();
    trigger.release();
    setScope(false);
    lastPulse=-Infinity;
  }else if(!skipShot && state.phase==="playing" && player.pulseSequence>previousPlayer.pulseSequence &&
    (!isFirearm(player.activeSlot) || !("lastLongUse" in player) ||
      (player.lastLongUse?.sourceId===player.id && player.lastLongUse.pulseSequence===player.pulseSequence))){
    lastPulse=performance.now();

  }
  if(changed || respawned){
    clearTouch();
    yaw=player.yaw;keys.clear();lastInput="";
  }
  const resumed=awaitingState || (!changed && pauseStaleInput(now));
  // A finger can go down while updates are paused and lift after recovery.
  if(resumed)clearTouch();
  awaitingState=false;
  lastStateAt=now;
  snapshot=state;
  if(player.longAmmo?.reloading || !player.longAmmo?.loaded)trigger.release();
  if(resumed || changed || player.longAmmo?.automatic!==previousPlayer?.longAmmo?.automatic)updateControlHint();
  audio.update(state,player.id,acceptedDeviceImpacts,expired);
  arena.longEmitterFeedback.update(state,player.id,audio,now,skipShot);
  // A hidden tab may not draw a frame between the old and the fresh shot.
  // Advance the hand's baseline now so only the fresh shot kicks on return.
  // An empty trigger changes only the magazine counter. A late click
  // must not tilt the weapon while the player is looking at it again.
  if(skipShot && isFirearm(player.activeSlot) &&
    (player.pulseSequence!==previousPlayer?.pulseSequence ||
      player.longAmmo?.emptySequence!==previousPlayer?.longAmmo?.emptySequence))
    arena.heldDevice.observe(player,now,true);
  updateLoadout(player,state.phase,state.players,Boolean(state.gunGame));
  updateReloadControl(player,state.phase);
  updateZoneHud(state,player);
  element("round-actions").hidden=state.phase!=="playing";
  element("series-score").hidden=!hasSeries(state);
  updateSeries(document,state);
  const badge=element("score-feedback"),zoneRound=roomConfig.mode==="zone-control";
  const owner=state.zone?.status==="controlled"?state.zone.owner:null;
  if(zoneRound&&!badge.hidden&&badge.dataset.team!==owner)hideFeedback();
  if(changed){
    updatePhase(state,old?.phase);
    const prepare=state.phase==="waiting" || state.phase==="playing";
    arena.heldDevice.prepareLoadout(prepare ? player : null,canvas,state.phase==="playing",state.gunGame?.slots);
  }
  else if(state.phase==="finished" && (old.heldCount!==state.heldCount || old.activeCount!==state.activeCount)){
    element("announcer").textContent=updateRestartAction(state);
  }
  else if(old.scores.cyan!==state.scores.cyan||old.scores.amber!==state.scores.amber){
    const team=state.scores.cyan>old.scores.cyan?"cyan":"amber";
    if(!zoneRound||owner===team){
      const cause=zoneRound?"Zone held":roomConfig.mode==="relay-run"?"Beacon delivered":"Hit confirmed";
      badge.dataset.team=team;
      badge.textContent=cause+" · "+teamName(team)+" +"+(state.scores[team]-old.scores[team]);
      badge.hidden=false;
      clearTimeout(feedbackTimer);feedbackTimer=setTimeout(hideFeedback,1400);
    }
    element("announcer").textContent=teamName(team)+" scores. Cyan "+state.scores.cyan+", Amber "+state.scores.amber+".";
  }
  updatePracticeEntry(state);
  updateFriendSeat(state);
  confirmPracticeStart(state);
  element("cyan-score").textContent=state.scores.cyan;
  element("amber-score").textContent=state.scores.amber;
  updateMatchClock(state,player);
  const capacity=roomConfig.teamSize*2;
  const occupancy=state.players.length+"/"+capacity+" players";
  const bots=state.players.filter(member=>member.isBot).length;
  setRosterCount("active-count",state.players.length+"/"+capacity);
  setRosterCount("human-count",state.players.length-bots);
  setRosterCount("bot-count",bots);
  setRosterCount("reserved-count",state.heldCount??"—");
  const rosterChanged=changed||old.hostId!==state.hostId||old.players.length!==state.players.length||
    state.players.some((member,index)=>member.id!==old.players[index]?.id);
  if(rosterChanged||old.roundId!==state.roundId||old.series?.round!==state.series?.round){
    updateRosterReport(element("roster-report"),state,identity);
  }
  if(rosterChanged){
    for(const team of ["cyan","amber"]){
      const members=state.players.filter(member=>member.team===team).map(member=>
        member.name+(member.id===identity.id?" (You)":"")+(member.isBot?" (Bot)":""));
      const roster=members.length+"/"+roomConfig.teamSize+" · "+(members.join(", ")||"Open");
      element("waiting-"+team).textContent=roster;
      element("console-"+team).textContent=teamName(team)+" "+roster;
    }
    const host=state.players.find(member=>member.id===state.hostId);
    element("console-role").textContent=host?.id===identity.id?"You are the room host.":
      host?"Room host · "+host.name+". You are a guest.":"Room host unavailable.";
    element("room-console").hidden=false;
  }
  if(state.phase==="waiting"&&rosterChanged){
    element("phase-detail").textContent=occupancy+". Share room code "+identity.room+" to fill both teams.";
    element("announcer").textContent=element("phase-title").textContent+". "+occupancy+". "+
      element("console-cyan").textContent+". "+element("console-amber").textContent;
  }
  if(rosterChanged||old.series?.round!==state.series?.round||old.scores.cyan!==state.scores.cyan||old.scores.amber!==state.scores.amber){
    element("console-state").textContent=identity.room+" · Round "+(state.series?.round??1)+" · "+state.phase+
      " · Cyan "+state.scores.cyan+" – "+state.scores.amber+" Amber · "+occupancy+" ("+bots+" bots)";
  }
  element("name-display").textContent=player.name;
  const modelName=outfitLabels.get(player.modelId)??"";
  if(element("model-display").textContent!==modelName)element("model-display").textContent=modelName;
}
function displayState(packet) {
  if(snapshot){applyState(packet);return}
  if(!packet.players.some(player=>player.id===identity.id))return;
  clearTimeout(connectionTimer);setBusy(false);
  element("lobby").hidden=true;element("match").hidden=false;
  canvas.focus({preventScroll:true});
  applyState(packet);
  // Size and draw the ready arena in the same task that reveals it.
  frame(performance.now());
}
async function loadRoomArena(connection,welcome) {
  const world=roomConfig.world;
  const worldName=Array.from(worldField.options).find(option=>option.value===world)?.text??world;
  const connected="Connected to "+welcome.room+" · ";
  joinLabel.textContent=connected+"Loading "+worldName+"…";
  element("leave-loading").hidden=false;
  setNetwork(true);
  clearTimeout(connectionTimer);
  // Welcome established the session. A slow map changes the status while the socket keeps receiving state.
  connectionTimer=setTimeout(()=>{
    if(socket===connection&&!snapshot)joinLabel.textContent=connected+
      (layoutReady?"Waiting for player state…":"Still loading "+worldName+"…");
  },10000);
  const request=new AbortController();
  roomLayoutRequest=request;
  try{
    const layout=await readJson("/api/arena?world="+encodeURIComponent(world),request.signal);
    if(socket!==connection)return;
    if((welcome.mapId&&layout.mapId!==welcome.mapId)||
       (welcome.mapRevision&&layout.mapRevision!==welcome.mapRevision))throw new Error("Map changed");
    await arena.setArena(layout);
    if(socket!==connection)return;
    element("room-settings-display").textContent=(sectors[world]?.name??layout.name??worldName)+" · "+roomConfig.teamSize+"v"+roomConfig.teamSize;
    layoutReady=true;
    joinLabel.textContent=connected+"Waiting for player state…";
    if(pendingState){const first=pendingState;pendingState=null;displayState(first)}
  }catch{
    if(socket===connection){
      // Welcome already reserved this seat. Enter must retry with its return proof.
      const canReturn=reconnect.disconnected()&&!returnButton.hidden;
      const hint=canReturn?"Select Return to game to try again.":"Reload the page to try again.";
      leaveRoom("Could not load "+worldName+". "+hint,canReturn?returnButton:element("join"));
    }
  }finally{
    if(roomLayoutRequest===request)roomLayoutRequest=null;
  }
}
function receive(event) {
  if(event.currentTarget!==socket)return;
  const packet=JSON.parse(event.data);
  if(packet.type==="consoleResult"&&identity){
    if(packet.actorId===identity.id && packet.command===removeBotCommand && seatRemoval){
      const fromButton=seatRemoval.fromButton;
      if(packet.ok)seatRemoval.accepted=true;
      else seatRemoval=null;
      updateFriendSeat(snapshot);
      if(fromButton && packet.ok)return;
    }
    if(packet.actorId===identity.id && packet.command===practiceCommand){
      if(!botCommandSource)return;
      const fromButton=botCommandSource==="button";
      botCommandSource=null;
      if(!packet.ok && !practiceButton.hidden){
        practiceButton.removeAttribute("aria-disabled");
        practiceStatus.textContent=packet.message;
      }
      if(fromButton){
        if(packet.ok && pendingPractice){
          pendingPractice.accepted=true;
          confirmPracticeStart(snapshot);
        }else{
          pendingPractice=null;
        }
        return;
      }
    }
    const actor=snapshot?.players.find(member=>member.id===packet.actorId)?.name??"Player";
    const message=actor+" · "+packet.command+" · "+(packet.ok?"OK":"Declined")+" · "+packet.message;
    element("command-result").textContent=message;
    clearPracticeNotice();
    roomNotice.textContent=message;
    roomNotice.hidden=false;
    return;
  }
  if(packet.type==="welcome"){
    identity=packet;
    reconnect.joined(packet,joinSelection);
    connectSocialReturn(packet);
    roomConfig=packet.roomConfig??defaultConfig;
    loadRoomArena(socket,packet);
    element("room-display").textContent=packet.room;
    roomField.value=packet.room;
    element("team-display").textContent=teamName(packet.team)+" team";
    element("team-mark").style.background="var(--"+packet.team+")";
    element("team-mark").classList.toggle("amber-mark",packet.team==="amber");
    element("cyan-you").hidden=packet.team!=="cyan";
    element("amber-you").hidden=packet.team!=="amber";
    return;
  }
  if(packet.type==="state"&&identity){
    if(layoutReady)displayState(packet);
    else pendingState=packet;
  }
}
// Account entry is available even before a visitor chooses their callsign.
form.noValidate=true;
form.addEventListener("submit",event=>{
  event.preventDefault();
  if(joinSelection||connecting||socket)return;
  const name=nameField.value.trim(),room=roomField.value.trim();
  roomField.value=room.toUpperCase();
  void openRoom({name,room:roomField.value,world:worldField.value,mode:hostConfig?.mode??creationMode,teamSize:Number(sizeField.value),modelId:selectedModel()});
});
async function readPlayProfile(signal){
  let session;
  const deadline=AbortSignal.timeout(8000);
  const request=signal && AbortSignal.any ? AbortSignal.any([signal,deadline]) : deadline;
  try{session=await readJson("/api/identity/me",request);}
  catch(error){if(error.status===401)return null;throw error;}
  if(session?.authenticated===true && session.verified===true && session.status==="verified" &&
    typeof session.profileId==="string" && session.profileId.length)return session.profileId;
  if(session?.authenticated===false && ["guest","registered-unverified"].includes(session.status))return null;
  throw new Error("Could not confirm the signed-in account.");
}
function showPlaySignIn(message){
  reconnect.leave();
  leaveRoom(message);
  element("lobby-signin-options").hidden=false;
  const link=element("play-account");
  link.hidden=false;
  link.focus();
}
async function checkRoomSession(connection,profileId){
  if(!connection || socket!==connection)return false;
  try{
    if(await readPlayProfile()!==profileId && socket===connection){
      showPlaySignIn("Your sign-in changed. Sign in and select Play to join again.");
      return true;
    }
  }catch{ /* A failed identity request leaves connection recovery available. */ }
  return false;
}
window.addEventListener("focus",()=>{void checkRoomSession(socket,roomAccountId);});
document.addEventListener("visibilitychange",()=>{
  if(!document.hidden)void checkRoomSession(socket,roomAccountId);
});
function openPlayAccount(){
  // A returning player already has an account. The sign-in link also
  // restores the lobby draft after authentication.
  const destination=joinSelection?.resumeProof ? element("play-account") : lobbyAccount;
  saveAccountDraft(true);
  reconnect.leave();
  leaveRoom();
  location.assign(destination.href);
}
async function openRoom(selection,signal){
  if(joinSelection||connecting||socket)throw new Error("A room connection is already active.");
  const attempt=++joinVersion;
  const awaitingInvite=!selection.resumeProof && !selection.world && selection.room===inviteRoom && admissionRequest?.exists!==false;
  joinSelection=selection;
  nameField.value=selection.name;
  roomField.value=selection.room;
  setBusy(true);showError("");
  if(selection.resumeProof){
    joinLabel.textContent="Returning to "+selection.room+"…";
    cancelReturn.hidden=false;
  }
  if(banJoinCheck && !selection.resumeProof){
    clearTimeout(admissionTimer);
    joinLabel.textContent="Checking your room access…";
    const expectedProfile=banJoinCheck.profileId;
    const version=++adminAccessVersion;
    let access;
    try{
      access=await readOwnAccess();
    }catch(error){
      if(attempt!==joinVersion)return;
      if(error.status===401)openPlayAccount();
      else leaveRoom("Could not check your room access. Select Check access and join to retry.");
      return;
    }
    if(attempt!==joinVersion)return;
    if(version!==adminAccessVersion){
      leaveRoom("Your access check was superseded. Select Check access and join to retry.");
      return;
    }
    if(expectedProfile && access.profileId!==expectedProfile){
      leaveRoom("Could not confirm access for this account. Select Check access and join to retry. If you changed accounts, reload this page.");
      return;
    }
    knownProfileId=access.profileId;
    if(!access.banned)banJoinCheck=null;
    setBanCaseVisible(access.banned,access.profileId);
    if(access.banned){
      reconnect.confirmBan();
      leaveRoom("",element("ban-case"));
      return;
    }
    reconnect.clearBan();
    joinLabel.textContent="Joining "+selection.room+"…";
  }
  joinLabel.textContent="Checking your account…";
  let playProfileId;
  try{playProfileId=await readPlayProfile(signal);}
  catch{
    if(attempt!==joinVersion||signal?.aborted)return;
    // Returning can fail before a socket exists. Release the pending
    // attempt while keeping the seat proof available for another click.
    failConnection(null,"Could not check your account. Select Play to try again.");
    return;
  }
  if(attempt!==joinVersion||signal?.aborted)return;
  if(!playProfileId){openPlayAccount();return;}
  if(!selection.name || (selection.room && !validRoomCode(selection.room))){
    const field=selection.name?roomField:nameField;
    leaveRoom("",field);
    if(!selection.name)nameField.setCustomValidity("Enter your player name.");
    field.reportValidity();
    return;
  }
  if(!outfitLabels.has(selection.modelId)){leaveRoom();rejectOutfit();return;}
  if(!selection.resumeProof && !worldField.value && !worldListRequest){
    leaveRoom("Could not load game options. Select Retry game options to continue.",element("retry-worlds"));
    return;
  }
  joinLabel.textContent=selection.resumeProof?"Returning to "+selection.room+"…":selection.room?"Joining "+selection.room+"…":"Finding a match…";
  if(!selection.resumeProof && !selection.world){
    joinLabel.textContent="Loading worlds for "+selection.room+"…";
    element("leave-loading").hidden=false;
    await worldListRequest;
    if(attempt!==joinVersion||signal?.aborted)return;
    if(!worldField.value){
      leaveRoom("Could not load game options. Select Retry game options, then play again.",element("retry-worlds"));
      return;
    }
    selection.world=worldField.value;
    selection.mode=creationMode;
    selection.teamSize=Number(sizeField.value);
    joinLabel.textContent=selection.room?"Joining "+selection.room+"…":"Finding a match…";
  }
  try{
    const {ensurePlayerProfile}=await import("./player-profile.js");
    const [profile,access]=await Promise.all([ensurePlayerProfile(),lookupAccess()]);
    if(attempt!==joinVersion||signal?.aborted)return;
    if(awaitingInvite && access?.exists!==true){
      leaveRoom(access?.exists===false?"This invite has no active room. Select Create room to start one.":"Room access could not be confirmed. Select Play to try again.");
      return;
    }
    if(!selection.resumeProof && access?.exists && access.roomConfig){
      selection.mode=access.roomConfig.mode??selection.mode;
      selection.teamSize=access.roomConfig.teamSize??selection.teamSize;
      if(worldChoices.some(world=>world.key===access.roomConfig.world))selection.world=access.roomConfig.world;
    }
    knownProfileId??=profile.profileId;
  }catch{
    if(attempt!==joinVersion||signal?.aborted)return;
    failConnection(null,"Could not open your player profile. Check the connection and try again.");
    return;
  }
  if(banJoinCheck){
    leaveRoom("Your room access changed. Select Check access and join to check again.",element("join"));
    return;
  }
  try{
    cancelReturn.hidden=true;
    const url=new URL(selection.room?"/ws/"+encodeURIComponent(selection.room):"/ws/queue/join",location.href);
    url.protocol=location.protocol==="https:"?"wss:":"ws:";
    url.searchParams.set("name",selection.name);
    url.searchParams.set("world",selection.world);
    url.searchParams.set("gameMode",selection.mode??"classic");
    url.searchParams.set("size",String(selection.teamSize));
    url.searchParams.set("modelId",selection.modelId);
    url.searchParams.set("accessMode",accessField.value);
    if(selection.resumeProof)url.searchParams.set("preferredTeam",selection.team);
    const connection=selection.resumeProof?new WebSocket(url,"py-return.v1."+selection.resumeProof):new WebSocket(url);
    socket=connection;
    roomAccountId=playProfileId;
    commandSequence=0;
    commandNumbers=new WeakMap();
    connection.addEventListener("open",()=>{
      // The server may have seated us before the welcome reaches this tab.
      if(socket===connection)element("leave-loading").hidden=false;
    });
    connection.addEventListener("message",receive);
    connection.addEventListener("close",async event=>{
      if(socket!==connection)return;
      if(event.code===1008 && /verified|sign[ -]?in|signed out|session (?:ended|expired|invalid|revoked)/i.test(event.reason)){
        showPlaySignIn("Your game session requires a verified account. Sign in and select Play to join again.");
        return;
      }
      if(event.code===1006 || (identity && event.code!==1008)){
        clearTimeout(connectionTimer);
        if(await checkRoomSession(connection,playProfileId) || socket!==connection)return;
      }
      if(!snapshot&&!selection.resumeProof&&/outfit|model/i.test(event.reason)){rejectOutfit();return}
      const full=!snapshot&&event.code===1008&&/room is full/i.test(event.reason);
      const rejectedOccupancy=full && admissionRequest?.room===selection.room ? admissionRequest.occupied : null;
      const code=identity?.room??roomField.value;
      let reason=code?"Could not join "+code+". Check the connection and try again.":"Could not find a match. Check the connection and try again.";
      if(snapshot)reason="Connection lost. When the server is available, select Play to request a seat in "+code+".";
      else if(full)reason="Room "+code+" is full. Enter another room code or try again when a player leaves.";
      else if(event.code===1008&&/verified/i.test(event.reason))reason="This room requires a verified account. Sign in through Account and try again.";
      failConnection(event,reason,full?roomField:element("join"));
      if(full && !selection.resumeProof && element("join-error").textContent===reason){
        fullRoomError={room:selection.room,occupied:rejectedOccupancy};
        scheduleAccessLookup();
      }
    });
    connectionTimer=setTimeout(()=>{
      if(socket!==connection || identity)return;
      // Before the upgrade, an earlier reservation can still be reclaimed.
      // After it, an empty close could reserve a seat whose new proof never arrived.
      if(connection.readyState===WebSocket.OPEN)releaseRoom();
      failConnection(null,"The server took too long to open the room. Try joining again.");
    },10000);
  }catch{failConnection(null,"Could not open the room connection. Check the server connection and try again.");}
}
function failConnection(failure,message,focus=element("join")){
  const banClose=isConfirmedBanClose(failure);
  const offered=(banClose||Boolean(identity||joinSelection?.resumeProof))&&reconnect.disconnected(failure);
  if(banClose){
    ++adminAccessVersion;
    canOpenAdmin=false;
    setBanCaseVisible(true);
    focus=element("ban-case");
  }else if(offered){
    if(!returnButton.hidden)focus=returnButton;
    else if(!element("ban-case").hidden)focus=element("ban-case");
  }
  leaveRoom(offered?"":message,focus);
  checkHealth();
  if(!banClose)checkAdminAccess();
}
function releaseRoom(){
  // A different room may still be saved while a new Join awaits its first welcome.
  if(identity || joinSelection?.resumeProof)reconnect.leave();
  if(socket?.readyState===WebSocket.OPEN)socket.close(1000,"Left room.");
}
function exitRoom(){
  releaseRoom();
  leaveRoom();
}
nameField.addEventListener("input",()=>nameField.setCustomValidity(""));
roomField.addEventListener("input",()=>roomField.setCustomValidity(""));
nameField.addEventListener("invalid",()=>nameField.setCustomValidity("Enter your player name."));
roomField.addEventListener("invalid",()=>roomField.setCustomValidity("Use 1–16 letters (A–Z), numbers or hyphens."));
element("leave").addEventListener("click",exitRoom);
element("leave-loading").addEventListener("click",exitRoom);
element("open-post-round-shop").addEventListener("click",()=>{
  if(snapshot?.phase!=="finished"||postRoundShop.open)return;
  element("shop-round-status").textContent="";
  shopFrame.src="/economy/";
  postRoundShop.showModal();
  element("continue-free").focus({preventScroll:true});
});
function closePostRoundShop(restoreFocus=true) {
  if(!postRoundShop.open)return;
  postRoundShop.close();
  shopFrame.removeAttribute("src");
  if(!restoreFocus||!snapshot)return;
  if(snapshot.phase==="playing")resumeControls();
  else if(snapshot.phase==="finished")element("restart").focus({preventScroll:true});
  else element("phase-title").focus({preventScroll:true,focusVisible:true});
}
for(const id of ["cancel-post-round-shop","continue-free"]){
  element(id).addEventListener("click",()=>closePostRoundShop());
}
postRoundShop.addEventListener("cancel",event=>{event.preventDefault();closePostRoundShop()});
window.addEventListener("message",event=>{
  if(event.origin===location.origin&&event.source===shopFrame.contentWindow&&event.data?.type==="economy:continue-free")closePostRoundShop();
});
const restartButton=element("restart");
// Enter activates on keydown and Space on keyup. A replay press must start on this button.
restartButton.addEventListener("keydown",event=>{
  if(!replayActivationKeys.has(event.code))return;
  if(!event.repeat)replayKeysDown.add(event.code);
  else if(event.code!=="Space" || !replayKeysDown.has(event.code))event.preventDefault();
});
restartButton.addEventListener("keyup",event=>{
  if(replayActivationKeys.has(event.code) && !replayKeysDown.delete(event.code))event.preventDefault();
});
restartButton.addEventListener("blur",()=>replayKeysDown.clear());
restartButton.addEventListener("click",event=>{
  const restart=event.currentTarget;
  if(snapshot?.phase!=="finished"||socket?.readyState!==WebSocket.OPEN||restart.getAttribute("aria-disabled")==="true")return;
  // Keep the focused control in the tab order until the server advances this finished round.
  restart.setAttribute("aria-disabled","true");
  send({type:"restart"});
});
function openHelp(event){
  manualOpener=event.currentTarget;
  manual.returnValue="";
  releaseControls(false);
  manual.showModal();
  if(snapshot?.phase==="playing")manualReturn.focus();
  else if(snapshot)element("room-command").focus();
}
element("match-help").addEventListener("click",openHelp);
element("manual-open").addEventListener("click",openHelp);
element("room-command-form").addEventListener("submit",event=>{
  event.preventDefault();
  const field=element("room-command");
  const command=field.value.trim().replace(/\s+/g," ").toLowerCase();
  if(!sendRoomCommand(command))return;
  field.value="";
  field.focus();
});
manualReturn.addEventListener("click",()=>{
  if(!manual.open || snapshot?.phase!=="playing")return;
  manual.close("play");
  resumeControls();
});
manual.addEventListener("close",()=>{
  if(manual.open || !manualOpener)return;
  if(snapshot?.phase==="playing"){
    if(manual.returnValue!=="play")releaseControls();
  }else{
    manualOpener.focus({preventScroll:true});
  }
  manualOpener=null;
});
// Tab switches and connection changes move focus while Fire can still be held.
// Require a new press to resume, join, return or cancel a return.
function ignoreHeldActivation(event) {
  if(event.repeat && (event.key===" " || event.key==="Enter"))event.preventDefault();
}
for(const button of [element("resume"),element("join"),returnButton,cancelReturn]){
  button.addEventListener("keydown",ignoreHeldActivation);
}
element("resume").addEventListener("click",resumeControls);
window.addEventListener("blur",()=>{
  replayKeysDown.clear();
  releaseControls();
});
document.addEventListener("visibilitychange",()=>{
  if(document.hidden){
    releaseControls();
    return;
  }
  // A stalled socket may deliver the hidden tab's backlog after sound is back.
  // Estimate the cutoff in room time, leaving the normal input window audible.
  if(snapshot?.phase==="playing" && Number.isFinite(snapshot.inputTimeMs)){
    const elapsed=performance.now()-lastStateAt;
    if(elapsed>pauseInputMs)quietBefore=snapshot.inputTimeMs+elapsed-pauseInputMs;
  }
});
canvas.addEventListener("blur",()=>releaseControls(false));
element("match").addEventListener("focusin",event=>{
  if(snapshot?.phase==="playing"&&element("loadout").contains(event.target)){
    element("released").hidden=true;
    return;
  }
  if(event.target!==canvas&&element("loadout").contains(event.relatedTarget))releaseControls(false);
  if(!element("released").hidden)updateReleasedHint(event.target);
});
element("match").addEventListener("keydown",event=>{
  if(!event.defaultPrevented&&event.code==="Escape"&&snapshot?.phase==="playing"){
    event.preventDefault();releaseControls();
  }
});
window.addEventListener("pagehide",()=>{
  if(connecting||socket){
    reconnect.disconnected();
    leaveRoom();
  }
});

function sendInput(force=false) {
  const walking=Number(keys.has("KeyW")||keys.has("ArrowUp"))-Number(keys.has("KeyS")||keys.has("ArrowDown"));
  const sidestep=Number(keys.has("KeyD"))-Number(keys.has("KeyA"));
  const forward=walking || pad?.forward || 0;
  const strafe=sidestep || pad?.strafe || 0;
  const heading=Math.round(yaw*10000)/10000;
  const crouch=crouchHeld(keys)||Boolean(pad?.crouch);
  const sprint=sprintHeld(keys)||Boolean(pad?.sprint && !crouch);
  const signature=[forward,strafe,heading,crouch,sprint].join("/");
  const refresh=(forward||strafe||crouch) && performance.now()-lastSent>=refreshMovementMs;
  if(force||refresh||signature!==lastInput){
    send({type:"input",forward,strafe,yaw:heading,crouch,sprint});lastInput=signature;lastSent=performance.now();
  }
}
function useDevice(source) {
  if(snapshot?.phase!=="playing"||manual.open||postRoundShop.open||pauseStaleInput(performance.now()))return;
  const player=snapshot.players.find(p=>p.id===identity.id);
  // Empty taps still request a reload or play the server's dry-fire cue.
  if(isFirearm(player?.activeSlot) && player.longAmmo?.reloading)return;
  if(source&&!trigger.press(source,player,performance.now()))return;
  sendInput();
  send({type:"pulse"});
}
function placeTeamBeacon(){
  if(snapshot?.phase==="playing"&&!manual.open)send({type:"ping"});
}
const reloadButton=document.createElement("button");
reloadButton.type="button";
reloadButton.id="reload-device";
reloadButton.className=element("use-device").className;
reloadButton.setAttribute("aria-keyshortcuts","R");
reloadButton.hidden=true;
touchScope.after(reloadButton);
let openingShotUntil=0, reloadPendingUntil=0;
function forgetOpeningShot(){
  if(!openingShotUntil)return;
  openingShotUntil=0;
  reloadButton.setAttribute("aria-disabled","true");
  weaponActions.cancelButton(reloadButton);
}
function updateReloadControl(player,phase){
  const ammo=player.longAmmo;
  touchScope.hidden=!hasTouch || phase!=="playing" || player.activeSlot!==scopeSlot;
  reloadButton.hidden=phase!=="playing"||!isFirearm(player.activeSlot)||!ammo;
  const fire=element("use-device");
  const action=isFirearm(player.activeSlot)?"Fire":"Strike";
  if(fire.textContent!==action)fire.textContent=action;
  const loading=!reloadButton.hidden && ammo.reloading && ammo.reloadDurationMs>0;
  reloadButton.toggleAttribute("data-empty",!reloadButton.hidden && !ammo.reloading && ammo.loaded===0);
  if(loading){
    const progress=Math.max(0,Math.min(1,1-ammo.reloadRemainingMs/ammo.reloadDurationMs));
    reloadButton.style.setProperty("--reload-progress",progress*100+"%");
  }else reloadButton.style.removeProperty("--reload-progress");
  if(reloadButton.hidden)return;
  const actionLabel=ammo.reloading?"Reloading":"Reload";
  const mode=ammo.automatic===true?"Auto":"Single";
  const accuracy=ammo.accuracy?" · "+ammo.accuracy:"";
  const label=actionLabel+" · "+ammo.loaded+"/"+ammo.capacity+" +"+ammo.reserve+" · "+mode+accuracy;
  if(reloadButton.textContent!==label){
    reloadButton.textContent=label;
    reloadButton.setAttribute("aria-label",actionLabel+" · "+ammo.loaded+"/"+ammo.capacity+" loaded · "+ammo.reserve+" reserve · "+mode+accuracy);
  }
  const full=ammo.loaded>=ammo.capacity;
  const now=performance.now();
  if(!full || ammo.reloading || now>=openingShotUntil)openingShotUntil=0;
  // The shot-only snapshot can arrive between a reload request and its
  // receipt. Wait for confirmation, but permit a retry on fresh state if
  // the room never accepted the command.
  if(ammo.reloading || now>=reloadPendingUntil)reloadPendingUntil=0;
  const disabled=ammo.reloading || reloadPendingUntil>0 || (full && !openingShotUntil) || ammo.reserve<=0;
  if(disabled && reloadButton.getAttribute("aria-disabled")!=="true")weaponActions.cancelButton(reloadButton);
  reloadButton.setAttribute("aria-disabled",String(disabled));
}
function reloadLongCell(){
  const now=performance.now();
  if(pauseStaleInput(now) || reloadButton.hidden)return;
  trigger.release();
  if(now>=openingShotUntil)forgetOpeningShot();
  if(reloadButton.getAttribute("aria-disabled")!=="false")return;
  // A different finger or R may have used this reload first. Do not
  // let a pending release survive a complete magazine change.
  weaponActions.cancelButton(reloadButton);
  if(send({type:"reload"})){
    openingShotUntil=0;
    reloadPendingUntil=now+pauseInputMs;
    reloadButton.setAttribute("aria-disabled","true");
  }
}
function activateHudAction(action) {
  if(snapshot?.phase!=="playing" || manual.open || postRoundShop.open)return;
  action();
  resumeControls();
}
// Preserve the scope and pending shot until the action receives its click.
// Keyboard focus still releases controls.
element("round-actions").addEventListener("mousedown",event=>{
  if(event.button===0 && document.activeElement===canvas && (hasTouch || event.target===reloadButton))event.preventDefault();
});
// The compact rack sits beside the lens. Finish the click before its
// focus change restores the regular layout, otherwise the button moves.
element("loadout-toggle").addEventListener("mousedown",event=>{
  if(event.button===0 && (arena.scoped || (hasTouch && document.activeElement===canvas)))event.preventDefault();
});
weaponActions.bindTouchAction(touchScope,()=>{
  if(touchScope.hidden || pauseStaleInput(performance.now()))return;
  activateHudAction(()=>setScope(!arena.scoped));
}, {tapFallback:true});
const touchTrigger=element("use-device");
touchTrigger.addEventListener("contextmenu",event=>{
  if(touchFire!==null)event.preventDefault();
});
touchTrigger.addEventListener("pointerdown",event=>{
  if(event.pointerType!=="touch" || touchFire!==null)return;
  activateHudAction(()=>{
    touchFire=event.pointerId;
    touchTrigger.setPointerCapture(touchFire);
    useDevice("touch");
  });
});
for(const type of ["pointerup","pointercancel","lostpointercapture"]){
  touchTrigger.addEventListener(type,event=>{
    if(event.pointerId!==touchFire)return;
    touchFire=null;
    trigger.release("touch");
  });
}
touchTrigger.addEventListener("click",event=>{
  if(event.pointerType!=="touch" && !event.sourceCapabilities?.firesTouchEvents)activateHudAction(useDevice);
});
weaponActions.bindTouchAction(reloadButton,()=>activateHudAction(reloadLongCell),{tapFallback:true,guardPress:true});
bindTouchAction(element("team-beacon"),()=>activateHudAction(placeTeamBeacon));
function jumpIfGrounded(){
  if(snapshot.players.find(player=>player.id===identity.id)?.grounded)send({type:"jump"});
}
canvas.addEventListener("keydown",event=>{
  if(document.activeElement!==canvas || snapshot?.phase!=="playing" || !element("released").hidden ||
    event.isComposing || event.altKey || event.metaKey)return;
  if(pauseStaleInput(performance.now()))return;
  // Accept stance combinations only when this canvas received the Control keydown.
  const heldControl=keys.has("ControlLeft") || keys.has("ControlRight");
  if(event.ctrlKey && !heldControl && !stanceKeys.includes(event.code))return;
  const slot=equipmentShortcuts.get(event.code);
  if(event.code==="KeyP"||event.code==="KeyR"||slot!==undefined){
    event.preventDefault();
    if(event.repeat)return;
    if(event.code==="KeyP")placeTeamBeacon();
    else if(event.code==="KeyR")reloadLongCell();
    else if(!snapshot.gunGame)send({type:"equip",slot});
    return;
  }
  if(event.code==="KeyJ"){
    event.preventDefault();
    if(!event.repeat)jumpIfGrounded();
    return;
  }
  if(!controls.has(event.code))return;
  event.preventDefault();
  if(event.repeat)return;
  if(event.code==="Space"){useDevice("space");return}
  keys.add(event.code);sendInput();
});
window.addEventListener("keyup",event=>{
  if(event.code==="Space")trigger.release("space");
  if(keys.delete(event.code)&&snapshot?.phase==="playing")sendInput();
});
function mouseRejected() {
  if(snapshot?.phase!=="playing")return;
  mouseUnavailable=true;updateControlHint();
}
function turnView(radians) {
  // Match the narrower projection so small adjustments travel the same
  // distance across the reticle with a mouse, arrow keys or a drag.
  const magnification=arena.scoped?3:1;
  yaw=wrapYaw(yaw+radians/magnification);
}
function beginScope(event) {
  if(event.button!==2 || snapshot?.phase!=="playing" || manual.open || !element("released").hidden || pauseStaleInput(performance.now()))return;
  if(snapshot.players.find(player=>player.id===identity?.id)?.activeSlot!==scopeSlot)return;
  event.preventDefault();
  canvas.focus({preventScroll:true});
  setScope(true);
}
// Pointer down/up only bracket the first and last buttons. Mouse events
// report each transition, so aiming and firing can end in either order.
canvas.addEventListener("pointerdown",event=>{
  if(event.pointerType!=="touch"){
    if(event.pointerType!=="mouse")beginScope(event);
    return;
  }
  if(touchLook || snapshot?.phase!=="playing" || manual.open || postRoundShop.open ||
     pauseStaleInput(performance.now()))return;
  resumeControls();
  canvas.setPointerCapture(event.pointerId);
  touchLook={id:event.pointerId,x:event.clientX};
});
canvas.addEventListener("pointermove",event=>{
  if(event.pointerId!==touchLook?.id || snapshot?.phase!=="playing" || pauseStaleInput(performance.now()))return;
  const dx=event.clientX-touchLook.x;
  touchLook.x=event.clientX;
  const focal=Math.min(canvas.clientWidth*.77,canvas.clientHeight*1.25);
  if(focal>0)turnView(dx/focal);
});
canvas.addEventListener("lostpointercapture",event=>{
  if(event.pointerId===touchLook?.id)touchLook=null;
});
window.addEventListener("pointerup",event=>{
  if(event.pointerType!=="mouse"&&event.button===2)setScope(false);
});
window.addEventListener("pointercancel",event=>{
  // A canceled pad or look gesture is independent of the latched zoom.
  if(event.pointerType==="touch")return;
  trigger.release("mouse");
  setScope(false);
});
canvas.addEventListener("mousedown",event=>{
  if(event.button===2)beginScope(event);
  if(event.button===0&&document.pointerLockElement===canvas&&document.activeElement===canvas&&
    element("released").hidden)useDevice("mouse");
});
window.addEventListener("mouseup",event=>{
  if(event.button===0)trigger.release("mouse");
  if(event.button===2)setScope(false);
});
canvas.addEventListener("contextmenu",event=>{
  if(snapshot?.phase==="playing" && snapshot.players.find(player=>player.id===identity?.id)?.activeSlot===scopeSlot)event.preventDefault();
});
canvas.addEventListener("click",async event=>{
  if(event.button!==0 || event.pointerType==="touch" || event.sourceCapabilities?.firesTouchEvents)return;
  if(snapshot?.phase!=="playing")return;
  if(document.pointerLockElement===canvas)return;
  resumeControls();
  if(!canvas.requestPointerLock){mouseRejected();return}
  try{await canvas.requestPointerLock()}catch{mouseRejected()}
});
document.addEventListener("pointerlockerror",mouseRejected);
document.addEventListener("pointerlockchange",()=>{
  const captured=document.pointerLockElement===canvas;
  if(!captured)trigger.release();
  if(captured&&(document.activeElement!==canvas||snapshot?.phase!=="playing")){
    releaseMouse();return;
  }
  if(captured)mouseUnavailable=false;
  if(hadMouseLock&&!captured&&element("released").hidden)releaseControls();
  hadMouseLock=captured;updateControlHint();
});
document.addEventListener("mousemove",event=>{
  if(document.pointerLockElement===canvas&&document.activeElement===canvas&&element("released").hidden&&snapshot?.phase==="playing"){
    turnView(event.movementX*.0024);
  }
});
function wrapYaw(angle){return Math.atan2(Math.sin(angle),Math.cos(angle))}
function deviceStatus(player, justUsed) {
  if (isFirearm(player.activeSlot)) {
    const ammo=player.longAmmo;
    if (ammo?.reloading) return "Reloading";
    if (justUsed) return player.lastLongUse?.outcome==="hit" ? "Hit" : "Fired";
    if (ammo?.loaded===0) return ammo.reserve ? (hasTouch?"Tap reload":"Empty · R to reload") : "Empty";
    if (player.activeSlot!==scopeSlot) return "Ready";
    if (arena.scoped) return hasTouch?"3× · Drag":"AWP · 3×";
    return hasTouch?"Tap 3×":"AWP · Hold right mouse to scope";
  }
  return justUsed ? "Strike" : "Knife ready";
}
function frame(frameTime) {
  frameId=0;
  if(!snapshot)return;
  // A room update can arrive after the browser timestamps the frame but
  // before this callback. Sample poses and shot effects on the same clock,
  // never earlier than their snapshot or the frame already on screen.
  const now=Math.max(frameTime,lastStateAt,lastFrame);
  const player=snapshot.players.find(p=>p.id===identity.id);
  if(!player)return;
  const active=snapshot.phase==="playing";
  if(active && !pauseStaleInput(performance.now())){
    const elapsed=lastFrame?Math.min((now-lastFrame)/1000,.08):0;
    const turn=Number(keys.has("ArrowRight"))-Number(keys.has("ArrowLeft"));
    if(turn)turnView(turn*elapsed*2.3);
    if(now-lastSent>=40)sendInput();
    if(document.activeElement!==canvas||manual.open||postRoundShop.open||document.hidden||!element("released").hidden)trigger.release();
    else if(trigger.repeat(player,performance.now(),document.pointerLockElement===canvas))useDevice();
    const label=deviceStatus(player,now-lastPulse<180);
    if(element("pulse-status").textContent!==label)element("pulse-status").textContent=label;
  }
  if(!active && !inspection && arena.environmentAudio)audio.environment.stop();
  arena.environmentAudio=active && !inspection ? audio.environment : null;
  applyEdgeSetting(arena);
  arena.render(player,remotePlayers.sample(snapshot.players,now),yaw,now,active,snapshot.echoMarks,snapshot.deviceEffects,snapshot.teamPings,snapshot.zone);
  if(active || snapshot.phase==="waiting")arena.heldDevice.resizeLoadout(player,canvas,snapshot.gunGame?.slots);
  if(active && arena.scoped && player.activeSlot===scopeSlot)drawScopeGlass(arena.ctx);
  lastFrame=now;
  frameId=requestAnimationFrame(frame);
}

function updateSeries(document, state) {
  function setText(field, value) {
    const text = String(value);
    if (field.textContent !== text) field.textContent = text;
  }

  const series = state.series;
  setText(document.getElementById("series-round"), series?.round ?? 1);
  setText(document.getElementById("series-cyan"), series?.wins.cyan ?? 0);
  setText(document.getElementById("series-amber"), series?.wins.amber ?? 0);

  const final = state.phase === "finished" && hasSeries(state);
  const winner = final && (state.matchWinner ?? series.winner);
  const result = document.getElementById("series-result");
  const label = winner ? teamName(winner) + " wins the series!" :
    final && state.matchCompleted ? "Series drawn" : "";
  setText(result, label);
  result.hidden = !label;
  updateRoundHistory(document, state);
}

function updateRoundHistory(document, state) {
  const panel = document.getElementById("round-history");
  if (!panel) return;

  const history = state.series?.history;
  const hasHistory = Array.isArray(history);
  panel.toggleAttribute("hidden", !hasHistory);
  // Snapshots arrive oldest first. The disclosure shows the latest result at the top.
  const rounds = hasHistory ? history.slice(-5).reverse() : [];
  const emptyMessage = document.getElementById("history-empty");
  emptyMessage.toggleAttribute("hidden", rounds.length > 0);

  const list = document.getElementById("history-list");
  const roundNumbers = new Set(rounds.map(entry => String(entry.round)));
  for (const row of Array.from(list.children)) {
    if (!roundNumbers.has(row.dataset.round)) row.remove();
  }
  for (const [index, entry] of rounds.entries()) {
    const roundNumber = String(entry.round);
    let row = list.children[index];
    if (row?.dataset.round !== roundNumber) {
      row = document.createElement("li");
      row.dataset.round = roundNumber;
      list.insertBefore(row, list.children[index] ?? null);
    }
    const outcome = entry.winner ? "Winner: " + teamName(entry.winner) : "Round drawn";
    const text = `Round ${roundNumber} · Cyan ${entry.scores.cyan} – Amber ${entry.scores.amber} · ${outcome}`;
    if (row.textContent !== text) row.textContent = text;
  }
}
