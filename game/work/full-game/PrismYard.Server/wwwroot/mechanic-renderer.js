import {crewModels, sampleCrewPose} from "./assets/mechanics/crew.js";

// Column-major rigid transforms, shared by the WebGL and Canvas character paths.
function jointTransform([x, y, z], [rx, ry, rz]) {
  const sx=Math.sin(rx), cx=Math.cos(rx), sy=Math.sin(ry), cy=Math.cos(ry);
  const sz=Math.sin(rz), cz=Math.cos(rz);
  return new Float32Array([
    cy*cz, cx*sz+sx*sy*cz, sx*sz-cx*sy*cz, 0,
    -cy*sz, cx*cz-sx*sy*sz, sx*cz+cx*sy*sz, 0,
    sy, -sx*cy, cx*cy, 0,
    x, y, z, 1
  ]);
}

function compose(parent, local) {
  const result=new Float32Array(16);
  for(let col=0;col<4;col++) {
    for(let row=0;row<4;row++) {
      const i=col*4;
      result[i+row]=parent[row]*local[i]+parent[4+row]*local[i+1]
        +parent[8+row]*local[i+2]+parent[12+row]*local[i+3];
    }
  }
  return result;
}

function transformPoint(matrix,[x,y,z]) {
  return [
    matrix[0]*x+matrix[4]*y+matrix[8]*z+matrix[12],
    matrix[1]*x+matrix[5]*y+matrix[9]*z+matrix[13],
    matrix[2]*x+matrix[6]*y+matrix[10]*z+matrix[14]
  ];
}

function faceNormal(a,b,c) {
  const ux=b[0]-a[0], uy=b[1]-a[1], uz=b[2]-a[2];
  const vx=c[0]-a[0], vy=c[1]-a[1], vz=c[2]-a[2];
  const x=uy*vz-uz*vy, y=uz*vx-ux*vz, z=ux*vy-uy*vx;
  const length=Math.hypot(x,y,z)||1;
  return [x/length,y/length,z/length];
}

function compileRig(model) {
  const data=[];
  const parents=new Map();
  const joints=model.parts.map((part,i)=>{
    const first=data.length/9;
    const vertices=part.mesh.vertices;
    const faces=part.mesh.faces.map(({indices,material})=>{
      const [a,b,c]=indices;
      const normal=faceNormal(vertices[a],vertices[b],vertices[c]);
      const rgb=parseInt(model.materials[material].color.slice(1),16);
      const color=[rgb>>16,(rgb>>8)&255,rgb&255];
      for(let k=1;k<indices.length-1;k++){
        for(const index of [a,indices[k],indices[k+1]]){
          data.push(...vertices[index],color[0]/255,color[1]/255,color[2]/255,...normal);
        }
      }
      return {indices,normal,color};
    });
    const parent=parents.get(part.parent);
    parents.set(part.id,i);
    return {id:part.id,pivot:part.pivot,parent,vertices,faces,first,count:data.length/9-first};
  });
  return {joints,data:new Float32Array(data)};
}

const rigs=Object.fromEntries(Object.entries(crewModels).map(([team,model])=>[team,compileRig(model)]));

function poseMatrices(rival,now,root) {
  const pose=sampleCrewPose(rival.team,now/1000,rival.walkPhase??0,rival.walkAmount??0);
  const matrices=[];
  for(const joint of rigs[rival.team].joints){
    const local=jointTransform(joint.pivot,pose[joint.id]);
    matrices.push(compose(matrices[joint.parent]??root,local));
  }
  return matrices;
}

export class MechanicRenderer {
  constructor(gl,program) {
    this.gl=gl;
    this.position=gl.getAttribLocation(program,"position");
    this.color=gl.getAttribLocation(program,"color");
    this.normal=gl.getAttribLocation(program,"normal");
    this.uv=gl.getAttribLocation(program,"uv");
    this.transform=gl.getUniformLocation(program,"jointWorld");
    this.enabled=gl.getUniformLocation(program,"isMechanic");
    this.buffers={};
    for(const [team,rig] of Object.entries(rigs)){
      const buffer=gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER,buffer);
      gl.bufferData(gl.ARRAY_BUFFER,rig.data,gl.STATIC_DRAW);
      this.buffers[team]=buffer;
    }
  }

  draw(player,players,now) {
    const gl=this.gl;
    gl.uniform1i(this.enabled,1);
    gl.disableVertexAttribArray(this.uv);
    gl.vertexAttrib2f(this.uv,0,0);
    gl.enableVertexAttribArray(this.normal);
    for(const rival of players){
      if(rival.id===player.id)continue;
      const root=jointTransform([rival.x,0,rival.z],[0,rival.yaw,0]);
      const matrices=poseMatrices(rival,now,root);
      gl.bindBuffer(gl.ARRAY_BUFFER,this.buffers[rival.team]);
      gl.vertexAttribPointer(this.position,3,gl.FLOAT,false,36,0);
      gl.vertexAttribPointer(this.color,3,gl.FLOAT,false,36,12);
      gl.vertexAttribPointer(this.normal,3,gl.FLOAT,false,36,24);
      for(const [i,joint] of rigs[rival.team].joints.entries()){
        if(!joint.count)continue;
        gl.uniformMatrix4fv(this.transform,false,matrices[i]);
        gl.drawArrays(gl.TRIANGLES,joint.first,joint.count);
      }
    }
    gl.disableVertexAttribArray(this.normal);
    gl.enableVertexAttribArray(this.uv);
    gl.uniform1i(this.enabled,0);
  }
}

export function paintCanvasMechanic(surface,rival,observer,now) {
  const viewYaw=Math.atan2(rival.x-observer.x,rival.z-observer.z);
  const root=jointTransform([0,0,0],[0,rival.yaw-viewYaw,0]);
  const matrices=poseMatrices(rival,now,root);
  const polygons=[];
  let left=Infinity,right=-Infinity,top=-Infinity,bottom=Infinity;
  for(const [i,joint] of rigs[rival.team].joints.entries()){
    const matrix=matrices[i];
    const points=joint.vertices.map(vertex=>transformPoint(matrix,vertex));
    for(const [x,y] of points){
      left=Math.min(left,x);right=Math.max(right,x);bottom=Math.min(bottom,y);top=Math.max(top,y);
    }
    for(const {indices,normal,color} of joint.faces){
      const [nx,ny,nz]=normal;
      const x=matrix[0]*nx+matrix[4]*ny+matrix[8]*nz;
      const y=matrix[1]*nx+matrix[5]*ny+matrix[9]*nz;
      const z=matrix[2]*nx+matrix[6]*ny+matrix[10]*nz;
      const shade=.76+.31*Math.max(0,-.51*x+.78*y-.36*z);
      const corners=indices.map(index=>points[index]);
      const depth=corners.reduce((sum,point)=>sum+point[2],0)/corners.length;
      polygons.push({corners,depth,fill:"rgb("+color.map(value=>Math.round(value*shade)).join(",")+")"});
    }
  }
  const scale=144, padding=1/scale;
  left-=padding;top+=padding;
  const width=Math.ceil((right+padding-left)*scale),height=Math.ceil((top-bottom+padding)*scale);
  if(surface.width!==width)surface.width=width;
  if(surface.height!==height)surface.height=height;
  const ctx=surface.getContext("2d");
  ctx.clearRect(0,0,width,height);
  polygons.sort((a,b)=>b.depth-a.depth);
  for(const {corners,fill} of polygons){
    ctx.beginPath();
    for(const [index,[x,y]] of corners.entries()){
      if(index===0)ctx.moveTo((x-left)*scale,(top-y)*scale);
      else ctx.lineTo((x-left)*scale,(top-y)*scale);
    }
    ctx.closePath();ctx.fillStyle=fill;ctx.fill();
  }
  return {sprite:surface,left,top,width:width/scale,height:height/scale};
}
