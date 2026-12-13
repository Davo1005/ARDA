import { cut, line, oval } from "../five-seven/paper.js";

export { cut, line, oval };
export function star(ink,x,y,rx,ry,tips=5,notch=0.42) {
  return cut(ink,Array.from({length:tips*2},(_,i)=>{
    const a=Math.PI/2+i*Math.PI/tips, r=i%2?notch:1;
    return [x+rx*r*Math.cos(a),y+ry*r*Math.sin(a)];
  }));
}
