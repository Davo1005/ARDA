const fs = require('node:fs');
const path = require('node:path');
const {execFileSync} = require('node:child_process');
const {createHash} = require('node:crypto');
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const engine = process.env.PIPER_ROOT || path.join(process.env.TEMP, 'arda-studio-cut-01/voice-engine');
const dir = path.join(__dirname, 'takes');
fs.mkdirSync(dir, {recursive:true});
const source = fs.readFileSync(path.join(__dirname, '../../../arda-last-hope-review-en.md'));
const quotes = Array.from(source.toString('utf8').matchAll(/“([^”]+)”/g), match=>match[1]);
if(quotes.length!==5 || hash(source)!=='93d1efadc59ccf819a83b42e873fdfc97f9b5c82d76c446708e725b313a107e1') throw Error('Review the revised screenplay before recording');
const sentences = line => line.match(/[^.!?]+[.!?]/g).map(part=>part.trim());
const lines=[
  ...sentences(quotes[0]).map((text,i)=>({id:'opening-'+(i+1),voice:'kristin',text})),
  {id:'soldier-calling',voice:'john',text:quotes[1]},
  ...sentences(quotes[2]).map((text,i)=>({id:'radio-'+(i+1),voice:'kristin',text})),
  {id:'soldier-heard',voice:'john',text:quotes[3]},
  {id:'last-hope',voice:'kristin',text:quotes[4]}
];
for(const voice of ['kristin','john']){
  const selections=lines.filter(line=>line.voice===voice);
  const jobs=selections.map(({id,text})=>JSON.stringify({text,output_file:path.join(dir,id+'.wav')}));
  execFileSync(path.join(engine,'piper/piper.exe'),['--model',path.join(engine,'en_US-'+voice+'-medium.onnx'),'--length_scale',voice==='kristin'?'1.04':'1.02','--noise_scale','.48','--noise_w','.64','--sentence_silence','.15','--json-input','--quiet'],{
    cwd:path.join(engine,'piper'),input:jobs.join('\n')+'\n',stdio:['pipe','ignore','pipe'],windowsHide:true});
}
for(const row of lines){
  const bytes=fs.readFileSync(path.join(dir,row.id+'.wav'));
  const data=bytes.indexOf('data'),format=bytes.indexOf('fmt ');
  row.seconds=bytes.readUInt32LE(data+4)/bytes.readUInt32LE(format+16);
  row.sha256=hash(bytes);
}
fs.writeFileSync(path.join(__dirname,'takes.json'),JSON.stringify({scriptSha256:hash(source),models:'../yerevan-full-v1/voice-sources.json',lines},null,2)+'\n');
console.log(lines.map(row=>[row.id,row.seconds.toFixed(3),row.text].join(' ')).join('\n'));
