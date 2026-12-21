/** Shift the same queue across the seven starts without changing the game clock. */
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

const { RemotePlayers } = await import(pathToFileURL(resolve(process.argv[2],'wwwroot/rival-motion.js')));
const { tables, delays, starts } = JSON.parse(readFileSync(0,'utf8'));
const out = [];
for (let shift=0; shift<delays.length; shift++) {
  for (const [room,index,slot] of starts) {
    const frames=tables[room].frames;
    const times=[];
    for(const [i,f] of frames.entries())
      times.push(Math.max(i?times[i-1]+2:0,f.ms+delays[(i+shift)%delays.length]));
    const track=new RemotePlayers();
    let i=0,players;
    const samples=[];
    for(let dt=0;dt<=200;dt++) {
      const now=times[index]+dt;
      while(i<frames.length && times[i]<=now){
        players=frames[i].samples.map(s=>s.peer);
        track.observe(players,'c1',4500+times[i],[],'round');
        i++;
      }
      const {x,z,yaw,walkAmount,walkPhase}=track.sample(players,4500+now)[slot];
      samples.push([x,z,yaw,walkAmount,walkPhase,players[slot].yaw]);
    }
    out.push({shift,room,index,slot,samples});
  }
}
process.stdout.write(JSON.stringify(out));
