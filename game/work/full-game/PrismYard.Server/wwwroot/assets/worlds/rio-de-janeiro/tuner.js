import {mesh} from "../../depot/geometry.js";
import {panel} from "../../depot/panel.js";

const rim="tapeReel", join="tapeJoin", oxide="tapeTrack", jaws="tapeClamp", wire="tapeWire";
export const tapeColors={
  tapeReel:"#ffd477",tapeJoin:"#ff4f28",tapeTrack:"#813821",tapeClamp:"#acd5cf",tapeWire:"#39ebd4"
};

// The splice in the hand-threaded tape also passes through the machine's jaws.
function splice(p,x,y,z){
  p.brace(join,x-.071,y-.013,x+.071,y+.013,.056,z);
  for(const d of [-1,1]){
    const u=x+d*.05;
    p.brace("beatIvory",u-.005,y+.025+d*.009,u+.005,y-.025+d*.009,.012,z+.001);
  }
}

export function fitTapeDeck(m){
  for(const s of [-1,1]){
    const p=panel(m,([x,y,z])=>[x/3,y/2.05,s*z/1.4],s);
    const x=-.862;
    p.rect("flRubber",x,.74,.635,.94,.476);
    p.rect("beatBrass",x,.74,.638,.913,.446);
    p.rect("beatOcean",x,.74,.641,.89,.418);
    for(const d of [-1,1]){
      const u=x+d*.215,g=x+d*.364;
      p.disk(oxide,u,.78,.644,.155,14);
      p.disk(rim,u,.78,.653,.129,14);
      for(let i=0;i<3;i++){
        const a=i*2*Math.PI/3+d*.64;
        p.disk("flRubber",u+.071*Math.cos(a),.78+.071*Math.sin(a),.656,.039,7);
      }
      p.disk("flSteel",u,.78,.66,.022,6);
      p.brace(oxide,u+d*.15,.805,g,.606,.025,.648);
      p.brace(oxide,g,.606,x,.6,.027,.648);
      p.disk("beatBrass",g,.606,.659,.042,8);
      p.disk("beatIvory",g,.606,.662,.019,6);
    }
    splice(p,x,.6,.666);
  }
}

// Use the unused depth between the speaker grille and the edge of screen 4.
// Only the central cone receives a drive, leaving the four count lights clear.
export function tapeReader(){
  const m=mesh("tape-reader");
  for(const s of [-1,1]){
    const p=panel(m,([x,y,z])=>[-.125+x,y,21+s*z],s);
    p.disk("flRubber",0,.755,.363,.232,12);
    p.disk(rim,0,.755,.364,.202,12);
    p.disk("beatOcean",0,.755,.365,.175,12);
    for(const d of [-1,1]){
      p.brace(wire,d*.238,1.068,d*.238,.985,.022,.366);
      p.brace(wire,d*.238,.985,d*.138,.885,.022,.366);
      p.brace(jaws,d*.263,.755,d*.148,.755,.084,.367);
      for(const h of [-1,1]){
        p.brace(jaws,d*.166,.755,d*.105,.755+h*.078,.044,.368);
        p.rect(jaws,d*.092,.755+h*.078,.369,.071,.045);
      }
      p.disk(wire,d*.22,.755,.37,.022,6);
    }
    p.rect(oxide,0,.755,.37,.27,.036);
    splice(p,0,.755,.372);
  }
  return m;
}
