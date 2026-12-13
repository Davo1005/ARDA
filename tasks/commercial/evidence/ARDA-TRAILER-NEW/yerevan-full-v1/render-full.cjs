// Run with Node, Playwright/Chrome, and FFMPEG_PATH pointing at FFmpeg.
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { execFileSync } = require('node:child_process');
const { chromium } = require(require.resolve('playwright', {paths: [__dirname, path.resolve(process.execPath, '../..')]}));

const cut = __dirname;
const previous = path.join(cut, '../yerevan-platform-01');
const output = process.argv[2] || path.join(cut, 'arda-yerevan-opening-v1.mp4');
const scratch = fs.mkdtempSync(path.join(os.tmpdir(), 'arda-yerevan-'));
const ffmpeg = process.env.FFMPEG_PATH || 'ffmpeg';
const fps = 24;
const frames = 960;
const ivf = path.join(scratch, 'continuation.ivf');
const origin = 'http://localhost:48293';

async function renderContinuation(){
  const head = Buffer.alloc(32);
  head.write('DKIF'); head.writeUInt16LE(32, 6); head.write('VP80', 8);
  head.writeUInt16LE(1280, 12); head.writeUInt16LE(720, 14);
  head.writeUInt32LE(fps, 16); head.writeUInt32LE(1, 20); head.writeUInt32LE(frames, 24);
  fs.writeFileSync(ivf, head);
  const browser = await chromium.launch({channel:'chrome', headless:true});
  try {
    const page = await browser.newPage({viewport:{width:1280,height:720}});
    await page.route(origin+'/**', route=>{
      const name = new URL(route.request().url()).pathname;
      if(name==='/full/') return route.fulfill({body:'<meta charset="utf-8">', contentType:'text/html'});
      if(name==='/yerevan-platform-01/station-plate.png') return route.fulfill({path:path.join(previous,'station-plate.png'), contentType:'image/png'});
      if(!/^\/full\/[a-z-]+\.(mjs|png)$/.test(name)) return route.abort();
      return route.fulfill({path:path.join(cut,path.posix.basename(name)), contentType:name.endsWith('.png')?'image/png':'text/javascript'});
    });
    let count=0;
    await page.exposeFunction('saveFrames', items=>{
      const packets=[];
      for(const [index,base64] of items){
        if(index!==count++) throw Error('Out-of-order picture at '+index);
        const data=Buffer.from(base64,'base64'), header=Buffer.alloc(12);
        header.writeUInt32LE(data.length); header.writeBigUInt64LE(BigInt(index),4);
        packets.push(header,data);
      }
      fs.appendFileSync(ivf,Buffer.concat(packets));
      if(count%120===0) console.log('Rendered '+count+' / '+frames);
    });
    await page.goto(origin+'/full/');
    await page.evaluate(async ({fps,frames})=>{
      const shot=await import('./window-sequence.mjs');
      if(shot.frameCount!==frames) throw Error('Unexpected continuation length');
      const pending=[]; let failure;
      const encoder=new VideoEncoder({output:chunk=>{
        const data=new Uint8Array(chunk.byteLength);chunk.copyTo(data);
        const parts=[];
        for(let at=0;at<data.length;at+=8192) parts.push(String.fromCharCode(...data.subarray(at,at+8192)));
        pending.push([Math.round(chunk.timestamp*fps/1e6),btoa(parts.join(''))]);
      },error:e=>{failure=e}});
      encoder.configure({codec:'vp8',width:1280,height:720,framerate:fps,bitrate:12500000,latencyMode:'realtime'});
      for(let i=0;i<frames;i++){
        const picture=new VideoFrame(shot.draw(i),{timestamp:Math.round(i*1e6/fps),duration:Math.round(1e6/fps)});
        encoder.encode(picture,{keyFrame:i%48===0});picture.close();
        if(i%12===11){
          await encoder.flush();
          if(failure) throw failure;
          await window.saveFrames(pending.splice(0));
        }
      }
      encoder.close();
    },{fps,frames});
    if(count!==frames) throw Error('Incomplete continuation: '+count);
  } finally {await browser.close()}
}

function encode(args){execFileSync(ffmpeg,['-nostdin','-hide_banner','-loglevel','error',...args],{cwd:scratch,stdio:'inherit',windowsHide:true})}
async function main(){
  if(fs.existsSync(output)) throw Error('Output already exists. Supply a fresh destination.');
  await renderContinuation();
  encode(['-i',ivf,'-an','-c:v','libx264','-threads','3','-preset','fast','-crf','18','-pix_fmt','yuv420p','-video_track_timescale','12288','body.mp4']);
  encode(['-i',path.join(previous,'yerevan-station-opening-01.mp4'),'-map','0:v:0','-c','copy','opening.mp4']);
  fs.writeFileSync(path.join(scratch,'sequence.txt'),"ffconcat version 1.0\nfile 'opening.mp4'\nduration 10.0\nfile 'body.mp4'\n");
  encode(['-f','concat','-safe','0','-i','sequence.txt','-i',path.join(cut,'full-sound.wav'),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart','assembled.mp4']);
  fs.copyFileSync(path.join(scratch,'assembled.mp4'),output,fs.constants.COPYFILE_EXCL);
  console.log('Saved',output);
}
main().catch(e=>{console.error(e);process.exitCode=1});
