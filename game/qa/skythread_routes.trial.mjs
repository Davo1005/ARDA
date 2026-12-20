// No file replacement. This loader is passed to Node only for the trial processes.
import {registerHooks} from 'node:module';
import assert from 'node:assert/strict';
const old='part("kasaTimber",u,1.36,0,.082,2.72,.183);';
const fit='const inset = sign < 0 && direction < 0 ? .0015 : 0; part("kasaTimber",u,1.36,-inset/2,.082,2.72,.183-inset);';
registerHooks({load(url,ctx,next){
  const r=next(url,ctx);
  if(!url.endsWith('/tokyo/umbrella-yard.js'))return r;
  const src=Buffer.from(r.source).toString();
  assert.equal(src.split(old).length,2);
  return {...r,source:src.replace(old,fit)};
}});
