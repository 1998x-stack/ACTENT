// Delayed account A data must never populate account B, even after JSON decoding.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

async function testSessionChange() {
  const values = new Map();
  const pending = Promise.withResolvers();
  const requested = Promise.withResolvers();
  const context = {
    AbortSignal, CustomEvent, window:new EventTarget(),
    localStorage:{
      getItem:key=>values.get(key) ?? null,
      setItem:(key,value)=>values.set(key,value),
      removeItem:key=>values.delete(key),
    },
    fetch:async (path,options)=>{
      if (path.startsWith('/api/auth/')) {
        const {email} = JSON.parse(options.body);
        return Response.json({token:email,user:{email}});
      }
      if (options.headers.Authorization==='Bearer alice') {
        return {ok:true,json(){ requested.resolve(); return pending.promise; }};
      }
      return Response.json([{title:'Bob',subtasks:[]}]);
    },
  };
  vm.runInNewContext(fs.readFileSync('data.js','utf8'),context);
  const C = context.window.CEQT;
  const first = C.login('alice','test').catch(error=>error);
  await requested.promise;
  await C.login('bob','test');
  pending.resolve([{title:'Alice',subtasks:[]}]);
  await first;
  assert.equal(C.state.userEmail,'bob');
  assert.equal(C.state.tasks.length,1);
  assert.equal(C.state.tasks[0].title,'Bob');
  console.log('PASS delayed account response discarded');
}

testSessionChange().catch(error=>{console.error(error);process.exitCode=1;});
