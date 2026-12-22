// Both Explore and match controls accept either side of the keyboard.
export const stanceKeys = ["KeyC", "ControlLeft", "ControlRight", "ShiftLeft", "ShiftRight"];
export const crouchDrop = .38;
export const crouchHeld = keys => keys.has("KeyC") || keys.has("ControlLeft") || keys.has("ControlRight");
export const sprintHeld = keys => keys.has("ShiftLeft") || keys.has("ShiftRight");
export const eyeHeight = player => (player.y ?? 0) + 1.33 - crouchDrop * (player.crouchFraction ?? Number(Boolean(player.crouching)));

// The pad is a second input source. Keep keyboard state independent so
// releasing one hand never drops a key still held with the other.
export function connectMatchTouch(stage, {ready, resume, changed, jump, bindTouchAction}) {
  const panel=document.createElement("div");
  panel.id="touch-drive";
  panel.setAttribute("role","group");
  panel.setAttribute("aria-label","Touch movement");
  panel.innerHTML=`<div id="touch-stick" role="img" aria-label="Drag to walk, drag to the rim to sprint">
    <span>Move</span></div>
    <button id="touch-jump" type="button" class="dark-button" aria-keyshortcuts="J">Jump</button>
    <button id="touch-crouch" type="button" class="dark-button" aria-pressed="false" aria-keyshortcuts="C">Crouch</button>`;
  stage.append(panel);
  const stick=panel.querySelector("#touch-stick");
  const crouch=panel.querySelector("#touch-crouch");
  const state={forward:0,strafe:0,sprint:false,crouch:false,clear};
  let pad=null;
  function render(x=pad?.dx??0,y=pad?.dy??0) {
    stick.style.setProperty("--dx",x+"px");
    stick.style.setProperty("--dy",y+"px");
    stick.toggleAttribute("data-moving",!!(state.forward||state.strafe));
    stick.toggleAttribute("data-running",state.sprint && !state.crouch);
    stick.firstElementChild.textContent=state.crouch?"Low":state.sprint?"Run":pad?"Walk":"Move";
  }
  function neutral() {
    pad=null;
    state.forward=state.strafe=0;
    state.sprint=false;
    render();
  }
  function clear() {
    state.crouch=false;
    crouch.setAttribute("aria-pressed","false");
    neutral();
  }
  function move(event) {
    if(pad?.id!==event.pointerId)return;
    const x=event.clientX-pad.x,y=event.clientY-pad.y;
    const distance=Math.hypot(x,y);
    const amount=distance/pad.radius;
    // A dead zone avoids drift. Hysteresis keeps a sprint steady near the rim.
    const direction=amount<.16 ? 0 : 1/distance;
    state.forward=Math.round(-y*direction*100)/100;
    state.strafe=Math.round(x*direction*100)/100;
    state.sprint=amount>=(state.sprint ? .7 : .82);
    const travel=Math.min(distance,pad.radius)*.58*direction;
    pad.dx=x*travel;
    pad.dy=y*travel;
    render();
  }
  stick.addEventListener("pointerdown",event=>{
    if(pad || event.button!==0 || !ready())return;
    event.preventDefault();
    resume();
    stick.setPointerCapture(event.pointerId);
    const box=stick.getBoundingClientRect();
    pad={id:event.pointerId,x:box.left+box.width/2,y:box.top+box.height/2,radius:box.width/2};
    move(event);
    changed();
  });
  // Motion is sampled by the existing 40 ms send loop. Always send a stop
  // immediately, even if a browser cancels the gesture between frames.
  stick.addEventListener("pointermove",move);
  for(const type of ["pointerup","lostpointercapture","pointercancel"]){
    stick.addEventListener(type,event=>{
      if(pad?.id!==event.pointerId)return;
      neutral();
      changed();
    });
  }
  panel.addEventListener("mousedown",event=>event.preventDefault());
  panel.addEventListener("contextmenu",event=>event.preventDefault());
  bindTouchAction(panel.querySelector("#touch-jump"),()=>{
    if(!ready())return;
    resume();
    jump();
  });
  bindTouchAction(crouch,()=>{
    if(!ready())return;
    resume();
    state.crouch=!state.crouch;
    crouch.setAttribute("aria-pressed",String(state.crouch));
    render();
    changed();
  });
  return state;
}

// A tap can finish after a round change, respawn or rotation. Discard both
// secondary releases and primary compatibility clicks from the previous state.
export function createTouchActions() {
  const presses=new Map();
  function cancelButton(button) {
    for(const [id,press] of presses)if(press.button===button)presses.delete(id);
  }
  function bindTouchAction(button, action, {tapFallback=false,guardPress=false}={}) {
    let primary=null;
    button.addEventListener("pointerdown",event=>{
      // Reload can become available while this pointer is still down.
      // Only a new press may use it. Leave keyboard activation independent.
      if(guardPress){
        presses.delete(event.pointerId);
        if(button.getAttribute("aria-disabled")==="true"){
          cancelButton(button);
          return;
        }
        if(event.pointerType!=="touch"){
          if(event.button===0)presses.set(event.pointerId,{button});
          return;
        }
      }
      if(event.pointerType!=="touch")return;
      if(event.isPrimary){
        // A long press can end without a click.
        if(presses.get(primary)?.button===button)presses.delete(primary);
        primary=event.pointerId;
      }else{
        // A multi-touch gesture deliberately suppresses the primary click.
        // When the second finger selects an action, never replay the first.
        for(const held of presses.values())held.multiple=true;
      }
      presses.set(event.pointerId,{button,x:event.clientX,y:event.clientY,at:event.timeStamp});
    });
    if(tapFallback)button.addEventListener("pointermove",event=>{
      if(event.pointerType!=="touch")return;
      const press=presses.get(event.pointerId);
      if(press?.button===button && Math.hypot(event.clientX-press.x,event.clientY-press.y)>10)press.drag=true;
    });
    button.addEventListener("pointercancel",event=>presses.delete(event.pointerId));
    button.addEventListener("pointerup",event=>{
      const press=presses.get(event.pointerId);
      if(event.pointerType!=="touch" || press?.button!==button)return;
      // Touch capture can leave the finger over the same tile even after
      // a scroll gesture. Reject drags for either finger before activating.
      const dragged=tapFallback && (press.drag || Math.hypot(event.clientX-press.x,event.clientY-press.y)>10);
      if(dragged || !button.contains(document.elementFromPoint(event.clientX,event.clientY))){
        presses.delete(event.pointerId);
      }else if(!event.isPrimary){
        // A second finger does not generate a compatibility click in mobile Chrome.
        presses.delete(event.pointerId);
        action(event);
      }else if(tapFallback && event.timeStamp-press.at<500){
        // After an aim swipe Chrome can deliver down and up without a click.
        // Give the native click priority. A cancel, reset or another press
        // invalidates this exact gesture, including reused pointer IDs.
        // A fallback must not reclaim focus after the player moves to a
        // different control, even when focus returns before the timer runs.
        const focused=document.activeElement;
        const moved=()=>{if(document.activeElement!==focused)press.focusMoved=true};
        document.addEventListener("focusin",moved,true);
        setTimeout(()=>{
          document.removeEventListener("focusin",moved,true);
          if(presses.get(event.pointerId)!==press)return;
          presses.delete(event.pointerId);
          if(press.multiple || press.focusMoved || document.hidden || document.activeElement!==focused)return;
          if(button.contains(document.elementFromPoint(event.clientX,event.clientY)))action(event);
        },80);
      }
    });
    button.addEventListener("click",event=>{
      if(event.pointerType==="touch" || event.sourceCapabilities?.firesTouchEvents){
        if(presses.get(primary)?.button!==button || (event.pointerId>0 && event.pointerId!==primary))return;
        presses.delete(primary);
      }else if(guardPress && event.pointerType && event.pointerId>0){
        if(presses.get(event.pointerId)?.button!==button)return;
        presses.delete(event.pointerId);
      }
      action(event);
    });
  }
  return {bindTouchAction,cancelButton,cancelTouches:()=>presses.clear()};
}
