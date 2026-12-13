const fs=require('node:fs'),path=require('node:path');
const rate=48000,duration=66,frames=rate*duration,tau=2*Math.PI;
const stereo=[new Float32Array(frames),new Float32Array(frames)];
const takes=JSON.parse(fs.readFileSync(path.join(__dirname,'takes.json'))).lines;
const cues=[];
const timing=[
  ['opening-1',.38],['opening-2',3.83],['opening-3',7.04],['opening-4',10.14],['opening-5',14.91],
  ['soldier-calling',28.32],['radio-1',31.12],['radio-2',32.50],['radio-3',34.57],['radio-4',37.17],
  ['soldier-heard',40.75],['last-hope',54.91]
];
const firstKnocks=[25.73,26.17,26.72],replyKnocks=[43.36,43.94,44.58];
const clamp=x=>Math.max(0,Math.min(1,x));
let seed=0x3656aa23;
const noise=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2147483648-1};
function lay(at,clip,left,right){
  const offset=Math.round(at*rate);
  for(let i=0;i<clip.length&&offset+i<frames;i++){
    stereo[0][offset+i]+=left*clip[i];stereo[1][offset+i]+=right*clip[i];
  }
}
function read(line){
  const b=fs.readFileSync(path.join(__dirname,'takes',line.id+'.wav'));
  const start=b.indexOf('data')+8,f=b.indexOf('fmt '),sr=b.readUInt32LE(f+12);
  const count=(b.length-start)/2;
  return Float32Array.from({length:Math.floor(count*rate/sr)},(_,i)=>{
    const pos=i*sr/rate,k=Math.floor(pos),frac=pos-k;
    return ((1-frac)*b.readInt16LE(start+2*k)+frac*b.readInt16LE(start+2*Math.min(count-1,k+1)))/32768;
  });
}
function filterVoice(raw,radio){
  let low=0,floor=0,maximum=.001;
  const lower=radio?.037:.009,upper=radio?.37:.65;
  const clip=raw.map(v=>{floor+=lower*(v-floor);low+=upper*(v-floor-low);
    const value=Math.tanh(low*(radio?1.85:1.38));maximum=Math.max(maximum,Math.abs(value));return value});
  return clip.map(v=>v/maximum);
}
for(const [id,start] of timing){
  const line=takes.find(t=>t.id===id);
  const radio=id.startsWith('radio-')||id.startsWith('soldier-');
  const take=filterVoice(read(line),radio);
  const level=id.startsWith('opening')?.47:radio?.54:.54;
  lay(start,take,level,radio?level*.93:level);
  if(radio)lay(start+.048,take,.018,.031);
  cues.push({id,start,end:+(start+take.length/rate).toFixed(4),text:line.text,voice:line.voice});
}
function air(at,len,gain,pan,frequency){
  let slow=0,fast=0;
  const hand=Float32Array.from({length:Math.round(len*rate)},(_,i)=>{
    const u=i/(len*rate),n=noise();slow+=frequency*(n-slow);fast+=.25*(n-fast);
    return (fast-slow)*Math.sin(Math.PI*u)**1.8*gain;
  });
  lay(at,hand,Math.sqrt(1-pan),Math.sqrt(pan));
}
// A close inhalation before Yerevan, paper in the wind, and radio carrier tails.
air(14.29,.50,.12,.49,.012);
air(18.02,2.38,.21,.64,.025);air(20.53,.25,.15,.42,.009);
for(const start of [28.1,30.75,39.7,40.49,42.32])air(start,.10,.18,.60,.036);
for(let c=0;c<2;c++){
  let far=0,near=0;
  for(let i=0;i<frames;i++){
    const t=i/rate,n=noise();
    far+=.003*(n-far);near+=.024*(n-near);
    const bed=.12+.15*clamp((t-16.6)/1.8)*(1-clamp((t-24.5)/2.2));
    const fade=clamp(t/.35)*(1-clamp((t-59)/4.8));
    stereo[c][i]+=fade*bed*(far*2.1+near*.17)*(.76+.21*Math.sin(t*.75+c*.41));
  }
}
function knock(at,strength,pan,remote,variant){
  const clip=new Float32Array(Math.floor(rate*.83));
  let softened=0;
  for(let i=0;i<clip.length;i++){
    const t=i/rate;
    softened+=.14*(noise()-softened);
    const modes=(remote?[116,239,483,754]:[94,208,419,817]).map(f=>f*(1+variant*.025));
    const body=modes.reduce((sum,f,j)=>sum+[.66,.33,.19,.07][j]*Math.sin(tau*f*t)*Math.exp(-t/[.076,.136,.095,.031][j]),0);
    clip[i]=strength*(1-Math.exp(-t/.0015))*(body+.7*softened*Math.exp(-t/.017));
  }
  lay(at,clip,Math.sqrt(1-pan),Math.sqrt(pan));
  lay(at+.062,clip,.11,.20);lay(at+.127,clip,.11,.061);lay(at+.248,clip,.029,.048);
}
firstKnocks.forEach((at,i)=>knock(at,.24+i*.014,.25,true,i));
replyKnocks.forEach((at,i)=>knock(at,[.58,.65,.56][i],.57,false,i));
const crowd=[47.87,48.04,48.32,48.47,48.56,48.71,48.88,49.00,49.15,49.24,49.38,49.52,49.72,49.91,50.18,50.51];
crowd.forEach((at,i)=>knock(at,.09+.16*(.5+.5*Math.sin(i*2.7)),.14+.72*(i%7)/6,true,(i%6)-2));
// Music enters after the woman's reaction. The downbeat is synchronous with the title.
for(let i=Math.floor(53.1*rate);i<frames;i++){
  const t=i/rate,u=t-53.1;
  const swell=clamp(u/2.8)**1.5*(1-clamp((t-63.25)/2.7));
  const gain=t<57.2?.038:.071;
  for(let c=0;c<2;c++){
    const chord=[130.813,195.998,246.942,293.665].reduce((v,f,j)=>v+Math.sin(tau*f*(1+(c-.5)*.0009)*u+.16*Math.sin(u*(j+1)))/Math.pow(j+1,.85),0);
    stereo[c][i]+=chord*swell*gain;
    if(t>=60.25){const b=t-60.25;stereo[c][i]+=.17*(1-Math.exp(-b/.012))*Math.exp(-b/.92)*(Math.sin(tau*65.406*b)+.35*Math.sin(tau*130.813*b))}
  }
}
air(58.41,.065,.27,.55,.034);
function save(file,count,offset=0){
  const b=Buffer.alloc(44+count*4);b.write('RIFF');b.writeUInt32LE(b.length-8,4);b.write('WAVEfmt ',8);
  b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(2,22);b.writeUInt32LE(rate,24);b.writeUInt32LE(rate*4,28);b.writeUInt16LE(4,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(count*4,40);
  for(let i=0;i<count;i++)for(let c=0;c<2;c++)b.writeInt16LE(Math.round(32767*Math.max(-.94,Math.min(.94,stereo[c][offset+i]))),44+i*4+c*2);
  fs.writeFileSync(path.join(__dirname,file),b);
}
save('last-hope-mix.wav',frames);
fs.writeFileSync(path.join(__dirname,'audio-cues.json'),JSON.stringify({duration,rate,dialogue:cues,breathBeforeYerevan:14.29,firstKnocks,replyKnocks,platformAnswer:crowd,musicIn:53.1,lamp:58.42,titleDownbeat:60.25},null,2)+'\n');
