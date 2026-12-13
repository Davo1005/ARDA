// ARDA Relay Run · UX/UI 02. Opal's patinated lantern cheeks and pearl lens,
// reduced to one wayfinding mark. The server supplies the active world position.
const bronze=[91,70,48], lip=[224,190,130], recess=[34,50,54], patina=[74,128,124];
const pearl=[[238,233,201],[185,219,209],[145,192,196],[251,241,210]];

export function relayMarkFaces(kind,point,heightAt=0) {
  if((kind!=="beacon" && kind!=="destination") || !Number.isFinite(point?.x) || !Number.isFinite(point?.z))return [];
  const floor=typeof heightAt==="function"?heightAt(point.x,point.z):heightAt;
  if(!Number.isFinite(floor))return [];
  const socket=kind==="destination", scale=socket?1.23:1;
  const faces=[];
  const vertex=([x,y,z])=>[point.x+x*scale,floor+.035+y*scale,point.z+z*scale];
  const add=(color,points)=>faces.push({color,opacity:1,points:points.map(vertex)});

  // A pair of curved enamel cheeks reads from either axial entrance. Each
  // section has a back, an inner edge and a raised bronze lip on both sides.
  const profile=[[.18,0,.14],[.41,.13,.15],[.57,.38,.14],[.62,.72,.12],[.55,1.02,.11],[.42,1.22,.095]];
  for(const side of [-1,1]){
    const section=([x,y,w])=>[[side*(x-w),y,-.11],[side*(x+w),y,-.11],
      [side*(x+w),y,.11],[side*(x-w),y,.11]];
    for(let i=1;i<profile.length;i++){
      const a=section(profile[i-1]),b=section(profile[i]);
      for(let j=0;j<4;j++){
        const k=(j+1)%4;
        add([patina,bronze,patina,recess][j],[a[j],a[k],b[k],b[j]]);
      }
      for(const front of [-1,1]){
        const trim=([x,y,w],f)=>[side*(x+w*f),y,front*.119];
        add(lip,[trim(profile[i-1],.43),trim(profile[i-1],.78),trim(profile[i],.78),trim(profile[i],.43)]);
      }
    }
    add(lip,section(profile.at(-1)));
  }

  if(socket){
    // The open mouth and the recessed landing groove remain visible through the
    // doorway at low angles. The narrow transverse sill leaves the path legible.
    add(recess,[[-.64,0,-.31],[-.64,0,.31],[.64,0,.31],[.64,0,-.31]]);
    for(const z of [-.25,.25])add(lip,[[-.48,.006,z-.018],[-.48,.006,z+.018],[.48,.006,z+.018],[.48,.006,z-.018]]);
  }else{
    // An opaque, faceted pearl occupies the gap only while it can be collected.
    const rings=[[.53,.12],[.64,.255],[.83,.34],[1.015,.28],[1.145,.14]];
    const corner=([y,r],i)=>[r*Math.cos(i*Math.PI/4),y,r*Math.sin(i*Math.PI/4)];
    for(let band=1;band<rings.length;band++)for(let i=0;i<8;i++){
      add(pearl[(i+band)%4],[corner(rings[band-1],i),corner(rings[band],i),
        corner(rings[band],i+1),corner(rings[band-1],i+1)]);
    }
    add(pearl[0],Array.from({length:8},(_,i)=>corner(rings.at(-1),7-i)));
    add(pearl[2],Array.from({length:8},(_,i)=>corner(rings[0],i)));
  }
  return faces;
}
