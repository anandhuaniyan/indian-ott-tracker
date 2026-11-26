/* Validate actual final evidence and local audit links; does not run/deploy games. */
const fs=require('node:fs/promises'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),evidence=path.join(root,'tmp/games-release-20261008/evidence');
(async()=>{
 const read=name=>fs.readFile(path.join(evidence,name),'utf8').then(JSON.parse);
 const [mobile,desktop,manifest,production,tests]=await Promise.all(['production-results.json','production-desktop-results.json','release-manifest.json','production-after.json','candidate-vitest.json'].map(read));
 assert.equal(mobile.passed,true);assert.equal(desktop.passed,true);assert.equal(mobile.registry.length,23);
 assert.equal(mobile.arcade.length,54);assert.equal(mobile.cinema.length,3);assert.equal(mobile.multiplayer.length,4);assert.equal(desktop.desktop.length,23);
 for(const entry of [...mobile.arcade,...mobile.cinema]){assert.equal(entry.status,'passed');assert.equal(entry.checks.length,9);}
 for(const entry of mobile.multiplayer){
  assert.equal(entry.status,'passed');assert.equal(entry.sixSeats.length,3);
  for(const level of entry.sixSeats){assert.equal(level.seats,6);assert.equal(level.lobby.length,9);assert.equal(level.playing.length,9);}
  const reconnect=entry.sixSeats.find(level=>level.difficulty==='Normal').reconnect;
  for(const value of Object.values(reconnect))assert.equal(value,true);
 }
 for(const report of [mobile,desktop]){
  assert.deepEqual(report.failures,[]);assert.deepEqual(report.networkFailures,[]);assert.deepEqual(report.pageErrors,[]);
  assert.equal(report.browserClosed,true);assert.equal(report.remainingContexts,0);assert.equal(report.fixtureAtEnd.connections,0);
  assert(report.maxContexts<=3);assert(report.httpBound.maxInFlight<=2);assert.equal(report.httpBound.remaining,0);assert.equal(report.httpBound.queued,0);
  assert.deepEqual(report.consoleMessages.filter(m=>m.type==='error'&&!m.expectedBlockedAsset&&!m.expectedGuestAuth&&!m.expectedSessionThrottle),[]);
 }
 assert.equal(tests.numPassedTests,575);assert.equal(tests.numFailedTests,0);assert.equal(manifest.frontendOnly,true);assert.equal(manifest.backendFixtureMatchesLive,true);assert.equal(manifest.imagePayloadVerified,true);assert.equal(production.productionIdentitiesUnchanged,true);
 assert.equal(manifest.currentGameSourceMatchesStage,true);assert.equal(manifest.currentGameArtworkMatchesLive,true);
 assert.deepEqual(production.qaCleanup.QaListeners,[]);assert.deepEqual(production.qaCleanup.HeadlessQaBrowsers,[]);
 const layouts=[];function visit(value){
  if(!value||typeof value!=='object')return;
  if(typeof value.client==='number'&&typeof value.page==='number')layouts.push(value);
  for(const child of Object.values(value))visit(child);
 }visit(mobile);visit(desktop);
 for(const layout of layouts){assert(layout.page<=layout.client+1);assert.equal(layout.scrollX,0);assert.deepEqual(layout.clipped,[]);assert.deepEqual(layout.smallPrimary,[]);}
 const html=await fs.readFile(path.join(root,'docs/games-mobile-audit-20261008.html'),'utf8');
 const rows=[...html.matchAll(/<th scope="row">.*?<small>([^<]+)<\/small>/g)].map(match=>match[1]);
 assert.deepEqual(rows.sort(),mobile.registry.map(game=>game.key).sort());
 const links=[...new Set([...html.matchAll(/(?:href|src)="([^"]+)"/g)].map(match=>match[1]).filter(link=>!link.startsWith('http')&&!link.startsWith('#')))];
 for(const link of links)await fs.access(path.resolve(root,'docs',link));
 const counts={};for(const m of mobile.consoleMessages){const kind=m.expectedGuestAuth?'guest401':m.expectedSessionThrottle?'session429':m.expectedBlockedAsset?'blockedExternalAsset':m.type;counts[kind]=(counts[kind]||0)+1;}
 const summary={at:new Date().toISOString(),automatedEvidencePassed:true,mobileGames:23,arcadeEditions:54,cineGuessModes:3,multiplayerGames:4,nativeDesktopGames:23,consoleCounts:counts,
  maxContexts:mobile.maxContexts,http:mobile.httpBound,contextsAtEnd:0,roomSocketsAtEnd:0,scoreAttempts:mobile.blockedRequests.filter(r=>r.url.startsWith(mobile.origin)).length,
  layoutChecks:layouts.length,candidateImage:manifest.candidateImageId,productionUnchanged:true,physicalAndroid:'OUTSTANDING',physicalIPhone:'OUTSTANDING',deployed:false,tableRows:rows.length,localAuditLinksVerified:links.length};
 await fs.writeFile(path.join(evidence,'release-verification.json'),JSON.stringify(summary,null,2));console.log(JSON.stringify(summary));
})().catch(error=>{console.error(error);process.exitCode=1;});
