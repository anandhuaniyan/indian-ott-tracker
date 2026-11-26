/* Read-only regression of the isolated production-dist fixture, not deployment. */
const fs=require('node:fs/promises'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),origin='http://127.0.0.1:5192';
const sha=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
(async()=>{
 const checks=[];
 const expected=sha(await fs.readFile(path.join(root,'tmp/games-release-20261008/stage-frontend/dist/index.html')));
 for(const route of ['/','/games','/games/movie-rush']){
  const response=await fetch(origin+route);assert.equal(response.status,200);
  const hash=sha(Buffer.from(await response.arrayBuffer()));assert.equal(hash,expected);
  checks.push({route,status:200,exactProductionIndex:true,sha256:hash});
 }
 for(const route of ['/assets/absent-regression.js','/api/v1/absent-regression','/__games_test__/absent-regression']){
  const response=await fetch(origin+route);assert.equal(response.status,404);
  assert(!response.headers.get('content-type').includes('text/html'),'Missing API/assets must not become SPA success');
  checks.push({route,status:404,noSpaFallback:true});
 }
 const health=await (await fetch(origin+'/__games_test__/health')).json();assert.equal(health.production,false);assert.equal(health.sqlite,'file-wal');
 const result={at:new Date().toISOString(),passed:true,checks,health};
 await fs.writeFile(path.join(root,'tmp/games-release-20261008/evidence/fixture-static-check.json'),JSON.stringify(result,null,2));
 console.log(JSON.stringify(result));
})().catch(error=>{console.error(error);process.exitCode=1;});
