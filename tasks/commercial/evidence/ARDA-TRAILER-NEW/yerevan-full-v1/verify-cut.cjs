const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const {execFileSync}=require('node:child_process');
const modules=[__dirname,path.resolve(process.execPath,'../..')];
const {chromium}=require(require.resolve('playwright',{paths:modules}));
const sharp=require(require.resolve('sharp',{paths:modules}));
const dir=__dirname;
const previous=path.join(dir,'../yerevan-platform-01');
const movie='arda-yerevan-opening-v1.mp4';
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
const ffmpeg=process.env.FFMPEG_PATH||'ffmpeg';
function ff(args){return execFileSync(ffmpeg,['-nostdin','-v','error',...args],{windowsHide:true,maxBuffer:32*1024*1024})}
function hashOpening(file){
  return ff(['-threads','2','-i',file,'-map','0:v:0','-frames:v','240','-pix_fmt','yuv420p','-threads','1','-f','hash','-hash','sha256','-']).toString().trim().split('=')[1];
}
function samples(file){
  const b=ff(['-i',file,'-vn','-ar','48000','-ac','1','-f','s16le','-']);
  return new Int16Array(b.buffer,b.byteOffset,b.length/2);
}
function correlation(track,reference,start){
  let xx=0,yy=0,xy=0;
  const at=Math.round(start*48000);
  for(let i=0;i<reference.length;i++){
    const a=track[at+i],b=reference[i];xx+=a*a;yy+=b*b;xy+=a*b;
  }
  return Math.round(xy/Math.sqrt(xx*yy)*100000)/100000;
}
function knockGroups(track){
  const groups=[];
  for(let at=16.70;at<17.77;at+=.005){
    const start=Math.round(at*48000); let power=0;
    for(let i=0;i<240;i++)power+=Math.pow(track[start+i]/32768,2);
    const rms=Math.sqrt(power/240);
    if(rms<.025)continue;
    const last=groups.at(-1);
    if(!last||at-last.lastTime>.13) groups.push({onset:+at.toFixed(3),lastTime:at,peakRms:rms});
    else{last.lastTime=at;last.peakRms=Math.max(rms,last.peakRms)}
  }
  return groups.map(g=>({onset:g.onset,peakRms:+g.peakRms.toFixed(3)}));
}

const timings=[
  [.45,'Dark'],[2.62,'Ticket'],[4.38,'Gust'],[9.15,'YEREVAN'],
  [12.25,'Announcement'],[17.12,'Knocks at the glass'],[20.95,'Wiping the glass'],[24.0,'Passengers'],
  [27.60,'Tokyo'],[32.55,'Player reply'],[36.54,'Silent question'],[40.79,'Rio / window'],
  [48.5,'ARDA']
];
async function run(){
  const local=path.join(dir,movie), content=fs.readFileSync(local);
  const first=path.join(previous,'yerevan-station-opening-01.mp4');
  const report={ticket:'ARDA-TRAILER-NEW',owner:'Studio',file:movie,bytes:content.length,sha256:digest(content),
    approvedScript:digest(fs.readFileSync(path.join(dir,'../../../arda-opening-v1-en.md'))),
    firstCutSha256:digest(fs.readFileSync(first))};
  report.first240DecodedFrames={standalone:hashOpening(first),inFullMovie:hashOpening(local)};
  if(report.first240DecodedFrames.standalone!==report.first240DecodedFrames.inFullMovie)throw Error('First 240 frames differ');
  const mixFile=path.join(dir,'full-sound.wav');
  const soundtrack=samples(local), mix=samples(mixFile);
  // AAC is perceptually encoded. Compare the compressed payload with a fresh
  // encode of the saved stereo master; mono waveform correlation is diagnostic.
  const filmAac=ff(['-i',local,'-map','0:a:0','-c:a','copy','-f','adts','-']);
  const referenceAac=ff(['-i',mixFile,'-map','0:a:0','-c:a','aac','-b:a','160k','-f','adts','-']);
  const tokyoFile=path.join(dir,'tokyo-radio-performance.wav'), tokyo=samples(tokyoFile);
  report.audio={sampleRate:48000,decodedSampleCount:soundtrack.length,
    aacFromMovieSha256:digest(filmAac),aacFromMasterSha256:digest(referenceAac),
    fullMixCorrelation:correlation(soundtrack,mix,0),tokyo:{start:26.20,duration:tokyo.length/48000,
    sha256:digest(fs.readFileSync(tokyoFile)),correlation:correlation(soundtrack,tokyo,26.20)},knocks:knockGroups(soundtrack)};
  if(!filmAac.equals(referenceAac)||report.audio.tokyo.correlation<.96)throw Error('Audio verification failed: '+JSON.stringify(report.audio));
  if(report.audio.knocks.length!==3)throw Error('Unexpected knock count: '+JSON.stringify(report.audio.knocks));
  const browser=await chromium.launch({channel:'chrome',headless:true,args:['--autoplay-policy=no-user-gesture-required']});
  try{
    const page=await browser.newPage();
    report.chrome=browser.version();
    report.media=await page.evaluate(async encoded=>{
      const bytes=Uint8Array.from(atob(encoded),ch=>ch.charCodeAt(0));
      const v=document.createElement('video');window.movie=v;document.body.appendChild(v);
      await new Promise((ok,fail)=>{v.onloadeddata=ok;v.onerror=()=>fail(Error(v.error.message));v.src=URL.createObjectURL(new Blob([bytes],{type:'video/mp4'}))});
      return {duration:v.duration,width:v.videoWidth,height:v.videoHeight};
    },content.toString('base64'));
    if(report.media.duration!==50||report.media.width!==1280||report.media.height!==720)throw Error('Unexpected metadata '+JSON.stringify(report.media));
    async function frameAt(time){
      const encoded=await page.evaluate(async t=>{
        const v=window.movie;
        await new Promise((ok,fail)=>{v.addEventListener('seeked',ok,{once:true});v.onerror=()=>fail(Error(v.error.message));v.currentTime=t});
        const c=document.createElement('canvas');c.width=v.videoWidth;c.height=v.videoHeight;
        c.getContext('2d').drawImage(v,0,0);return c.toDataURL('image/png').split(',')[1];
      },time);
      return Buffer.from(encoded,'base64');
    }
    const tiles=[];
    report.frames=[];
    for(let i=0;i<timings.length;i++){
      const [time,label]=timings[i],png=await frameAt(time);
      report.frames.push({time,label,decodedPngSha256:digest(png)});
      const image=await sharp(png).resize(320,180).png().toBuffer();
      const left=i%3*320,top=Math.floor(i/3)*204;
      tiles.push({input:image,left,top});
      const caption=Buffer.from('<svg width="320" height="24"><text x="8" y="17" fill="#efe6d2" font-family="Arial" font-size="14">'+time.toFixed(2)+' s  ·  '+label+'</text></svg>');
      tiles.push({input:caption,left,top:top+180});
    }
    // Identical framing at both syllable samples. Inspect the native-resolution lip contours.
    const lipFrames=[];
    for(const t of [34.63,34.79,34.99,35.17,36.55]){
      const png=await frameAt(t);
      const cropped=await sharp(png).extract({left:455,top:349,width:215,height:145}).png().toBuffer();
      lipFrames.push({input:cropped,left:(lipFrames.length)*215,top:0});
    }
    const strip=await sharp({create:{width:1075,height:145,channels:3,background:'#141819'}}).composite(lipFrames).png().toBuffer();
    fs.writeFileSync(path.join(dir,'silent-question-frames.png'),strip);
    report.silentLipFrames={times:[34.63,34.79,34.99,35.17,36.55],sha256:digest(strip)};
    const sheet=await sharp({create:{width:960,height:1020,channels:3,background:'#141819'}}).composite(tiles).jpeg({quality:90}).toBuffer();
    fs.writeFileSync(path.join(dir,'decoded-sequence.jpg'),sheet);
    report.contactSheetSha256=digest(sheet);
    report.playback=await page.evaluate(async()=>{
      const v=window.movie,context=new AudioContext(),source=context.createMediaElementSource(v),meter=context.createAnalyser(),sink=context.createGain();
      sink.gain.value=0;source.connect(meter);meter.connect(sink);sink.connect(context.destination);
      await context.resume();v.currentTime=0;
      const levels=Array(50).fill(0),buf=new Float32Array(meter.fftSize);
      const timer=setInterval(()=>{meter.getFloatTimeDomainData(buf);let energy=0;for(const a of buf)energy+=a*a;const sec=Math.min(49,Math.floor(v.currentTime));levels[sec]=Math.max(levels[sec],Math.sqrt(energy/buf.length))},80);
      try{
        await Promise.race([new Promise((ok,fail)=>{v.onended=ok;v.onerror=()=>fail(Error(v.error.message));v.play().catch(fail)}),new Promise((_,fail)=>setTimeout(()=>fail(Error('Chrome playback timed out')),110000))]);
        const quality=v.getVideoPlaybackQuality();
        return {ended:v.ended,endTime:v.currentTime,decodedAndPresentedOrDropped:quality.totalVideoFrames,dropped:quality.droppedVideoFrames,peakRmsBySecond:levels.map(x=>+x.toFixed(5))};
      }finally{clearInterval(timer);await context.close()}
    });
    if(!report.playback.ended||report.playback.endTime!==50)throw Error('Film did not reach natural end');
    report.checkedUtc=new Date().toISOString();
    fs.writeFileSync(path.join(dir,'studio-playback.json'),JSON.stringify(report,null,2)+'\n');
    console.log(JSON.stringify({file:movie,...report.media,bytes:report.bytes,sha256:report.sha256,audio:report.audio,playbackEnded:report.playback.ended}));
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
