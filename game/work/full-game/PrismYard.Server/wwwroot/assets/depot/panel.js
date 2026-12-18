import {face} from "./geometry.js";

// Project panel coordinates into mesh space. Facing selects the outward Z direction.
export function panel(m,project,facing){
  function reverseWinding([a,b],[c,d],[e,f]){
    return ((c-a)*(f-b)-(d-b)*(e-a))*facing<0;
  }
  function patch(mat,pts){
    const vs=pts.map(project);
    if(reverseWinding(vs[0],vs[1],vs[2]))vs.reverse();
    face(m,mat,vs);
  }
  function rect(mat,x,y,z,w,h){
    const l=x-w/2,r=x+w/2,b=y-h/2,t=y+h/2;
    patch(mat,[[l,b,z],[r,b,z],[r,t,z],[l,t,z]]);
  }
  function brace(mat,x,y,u,v,w,z){
    const h=.5*w/Math.hypot(u-x,v-y),a=(v-y)*h,b=(x-u)*h;
    patch(mat,[[x+a,y+b,z],[u+a,v+b,z],[u-a,v-b,z],[x-a,y-b,z]]);
  }
  function disk(mat,x,y,z,r,n=10){
    patch(mat,Array.from({length:n},(_,i)=>{
      const a=i*2*Math.PI/n;
      return [x+r*Math.cos(a),y+r*Math.sin(a),z];
    }));
  }
  function band(mat,x,y,r,s,back,front,n){
    const at=(i,d,z)=>[x+d*Math.cos(i*2*Math.PI/n),y+d*Math.sin(i*2*Math.PI/n),z];
    // Consecutive rim panels share a pair of vertices along each radial edge.
    const start=m.vertices.length;
    for(let i=0;i<=n;i++)m.vertices.push(project(at(i,r,back)),project(at(i,s,front)));
    for(let i=0;i<n;i++){
      const a=start+2*i,indices=[a,a+1,a+3,a+2];
      if(reverseWinding(m.vertices[a],m.vertices[a+1],m.vertices[a+3]))indices.reverse();
      m.faces.push({material:mat,indices});
    }
  }
  return {patch,rect,brace,disk,band};
}
