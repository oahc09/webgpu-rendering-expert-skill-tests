// Run Node >=24 with a separate candidate checkout; no real GPU claims.
import assert from 'node:assert/strict';import {resolve} from 'node:path';import {pathToFileURL} from 'node:url';
const {negotiate,GenerationSlot}=await import(pathToFileURL(resolve(process.argv[2],'templates/typescript/device.ts')));
const a={features:['timestamp-query','r16unorm'],limits:{maxTextureDimension2D:4096,minUniformBufferOffsetAlignment:256}};
const p={required:[],optional:['timestamp-query','shader-f16'],forbidden:[],limits:{maxTextureDimension2D:{value:2048,direction:'maximum'},minUniformBufferOffsetAlignment:{value:256,direction:'minimum-alignment'}}};
assert.equal(negotiate(null,p).status,'NO_ADAPTER');assert.deepEqual(negotiate(a,p).skipped,['shader-f16']);
assert.equal(negotiate(a,{...p,required:['shader-f16']}).status,'REQUIRED_FEATURE_UNAVAILABLE');
assert.equal(negotiate(a,{...p,required:['timestamp-query'],forbidden:['timestamp-query']}).status,'CONTRADICTORY_POLICY');
assert.equal(negotiate(a,{...p,limits:{maxTextureDimension2D:{value:8192,direction:'maximum'}}}).status,'REQUIRED_LIMIT_UNAVAILABLE');
assert.equal(negotiate(a,{...p,limits:{minUniformBufferOffsetAlignment:{value:64,direction:'minimum-alignment'}}}).status,'REQUIRED_LIMIT_UNAVAILABLE');
assert.deepEqual(negotiate(a,{...p,forbidden:['timestamp-query']}).features,[]);
const slot=new GenerationSlot(), old=slot.begin();assert.ok(slot.install(old,{name:'old'}));
assert.ok(slot.end(old,'destroyed'));assert.equal(slot.snapshot().state,'destroyed');
const fresh=slot.begin();assert.equal(slot.install(old,{name:'late'}),false);
assert.ok(slot.install(fresh,{name:'fresh'}));assert.equal(slot.accept(old,()=>assert.fail()),false);
assert.equal(slot.end(old,'lost'),false);assert.ok(slot.accept(fresh,r=>assert.equal(r.name,'fresh')));
assert.ok(slot.end(fresh,'lost'));assert.equal(slot.snapshot().state,'lost');assert.equal(slot.accept(fresh,()=>assert.fail()),false);
console.log('PASS: capability, limit direction, optional omission, generation ownership; mock CPU scope only.');
