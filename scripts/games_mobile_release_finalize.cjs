// Read-only final evidence gate; writes only the generated release summary.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'ops/games-mobile-release-20261009');
const read=p=>JSON.parse(fs.readFileSync(path.join(root,p),'utf8'));
const deploy=read('ops/games-mobile-release-20261009/production-deploy.json');
const http=read('ops/games-mobile-release-20261009/live-after.json');
const browser=read('ops/games-mobile-release-20261009/live-browser.json');
const local=read('tmp/games-deployed-20261009/evidence/deployed-focus-results.json');
const logs=read('ops/games-mobile-release-20261009/health-logs.json');
const payload=read('ops/games-mobile-release-20261009/deployed-payload.json');
for(const r of [deploy,http,browser,local,logs,payload])assert.equal(r.passed,true);
assert.equal(new Set(browser.checks.filter(r=>r.game).map(r=>r.game)).size,23);
assert.equal(local.arcade.length,9);assert.equal(local.multiplayer.length,4);
for(const row of local.multiplayer){assert.equal(row.status,'passed');assert(row.sixSeats);}
assert.equal(local.remainingContexts,0);assert.equal(local.fixtureAtEnd.connections,0);assert(local.browserClosed);
assert.equal(local.httpBound.remaining,0);assert.equal(local.httpBound.queued,0);
assert.deepEqual(browser.errors,[]);assert.equal(browser.productionWrites,0);
assert.deepEqual(logs.qaCleanup.headlessQaBrowsers,[]);
assert.deepEqual(logs.qaCleanup.qaPort5192Listeners,[]);assert.deepEqual(logs.qaCleanup.taskFixtureProcess,[]);
const html=fs.readFileSync(path.join(root,'docs/games-mobile-audit-20261008.html'),'utf8');
assert.equal((html.match(/<th scope="row">/g)||[]).length,23);
const links=[...html.matchAll(/(?:href|src)="([^"]+)"/g)].map(m=>m[1]).filter(s=>!s.includes('://')&&!s.startsWith('#'));
for(const link of links)assert(fs.existsSync(path.resolve(root,'docs',link)),link);
let docLinks=0;
for(const file of ['games-mobile-production-release-20261009.md','games-mobile-physical-checks-20261008.md']){
  const text=fs.readFileSync(path.join(root,'docs',file),'utf8');
  for(const m of text.matchAll(/\]\(([^)]+)\)/g)){
    if(m[1].includes('://')||m[1].startsWith('#'))continue;
    assert(fs.existsSync(path.resolve(root,'docs',m[1])),m[1]);docLinks++;
  }
}
const result={at:new Date().toISOString(),deployedImage:deploy.expected,
  previousImage:read('ops/games-mobile-release-20261009/rollback.json').previous,passed:true,
  httpChecks:http.checks.length,browserChecks:browser.checks.length,liveRegistryGames:23,
  fixtureArcadeEditionEntries:9,fixtureMultiplayerGames:4,unexpectedErrors:0,stableLogErrors:0,
  existingCloudflareCspMessages:browser.existingIssue.count,physicalAndroid:'OUTSTANDING',physicalIPhone:'OUTSTANDING',
  qaCleanup:logs.qaCleanup,auditRows:23,auditLocalLinksChecked:links.length,documentationLocalLinksChecked:docLinks};
fs.writeFileSync(path.join(dir,'release-result.json'),JSON.stringify(result,null,2));console.log(JSON.stringify(result));
