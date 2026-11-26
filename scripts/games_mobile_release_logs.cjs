// Bounded read-only service health/log evidence. No environment values or raw
// routine user requests are exported; error query strings are redacted.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {spawnSync}=require('node:child_process');
const http=require('node:http'),https=require('node:https');
const root=path.resolve(__dirname,'..'),out=path.join(root,'ops/games-mobile-release-20261009');
const before=JSON.parse(fs.readFileSync(path.join(out,'production-before.json')));
const deploy=JSON.parse(fs.readFileSync(path.join(out,'production-deploy.json')));
const failed=JSON.parse(fs.readFileSync(path.join(out,'failed-deploy.json')));
function docker(args) {
  const r=spawnSync('docker',args,{encoding:'utf8',maxBuffer:20*1024*1024});
  assert.equal(r.status,0,'Docker diagnostic failed: '+r.stderr);return r;
}
const report={startedAt:new Date().toISOString(),from:failed.startedAt,stableFrom:deploy.finishedAt,services:[],logs:[],passed:false};
try {
  for(const old of before.services) {
    const i=JSON.parse(docker(['inspect',old.name]).stdout)[0];
    if(old.name!=='indian-ott-tracker-frontend-1'){assert.equal(i.Id,old.id);assert.equal(i.Image,old.image);}
    else assert.equal(i.Image,deploy.expected);
    assert.equal(i.State.Status,'running');if(old.health==='healthy')assert.equal(i.State.Health?.Status,'healthy');
    report.services.push({name:old.name,id:i.Id,image:i.Image,status:i.State.Status,health:i.State.Health?.Status||null,restartCount:i.RestartCount});
  }
  for(const name of ['indian-ott-tracker-frontend-1','indian_ott_api','indian_ott_cloudflared']) {
    const r=docker(['logs','--since',report.from,'--timestamps',name]);
    const lines=(r.stdout+'\n'+r.stderr).split(/\r?\n/).filter(Boolean);
    const candidates=lines.filter(line=>/\b(error|err|critical|emerg|alert|panic|traceback|exception)\b|" [5][0-9][0-9] /i.test(line));
    const errors=candidates.map(line=>({at:line.slice(0,line.indexOf(' ')),message:line.replace(/\?[^\s" ]+/g,'?REDACTED')}));
    const stable=errors.filter(e=>Date.parse(e.at)>Date.parse(report.stableFrom));
    report.logs.push({service:name,lineCount:lines.length,errorCandidates:errors,stableErrorCount:stable.length,
      warningCount:lines.filter(l=>/\bwarn(?:ing)?\b/i.test(l)).length});
    assert.equal(stable.length,0,'Unexpected stable-period log errors: '+name);
  }
  report.passed=true;
}catch(e){report.error=e.message;console.error(e.message);process.exitCode=1;}
const agents={http:new http.Agent({keepAlive:true,maxSockets:1}),https:new https.Agent({keepAlive:true,maxSockets:1})};
function get(url) {return new Promise((resolve,reject)=>{
  const u=new URL(url);assert(['https://otttracker.in','http://127.0.0.1:5173'].includes(u.origin));
  const req=(u.protocol==='https:'?https:http).get(u,{agent:u.protocol==='https:'?agents.https:agents.http,
    headers:{Host:'otttracker.in','User-Agent':'Googlebot'}},res=>{res.resume();res.on('end',()=>resolve(res.statusCode));res.on('error',reject);});
  req.on('error',reject);req.setTimeout(20000,()=>req.destroy(Error('Startup-route recheck timed out')));
});}
(async()=>{
  report.recoveredStartupUrls=[];
  const paths=[...new Set(report.logs.flatMap(l=>l.errorCandidates).map(e=>e.message.match(/dest=https:\/\/otttracker\.in([^\s]+)/)?.[1]).filter(Boolean))];
  for(const route of paths) {
    const publicStatus=await get('https://otttracker.in'+route),originStatus=await get('http://127.0.0.1:5173'+route);
    report.recoveredStartupUrls.push({route,publicStatus,originStatus});
    assert(publicStatus<500);assert.equal(publicStatus,originStatus,'Restart URL still failing at edge');
  }
  const cleanup=dockerDiagnosticCleanup();report.qaCleanup=cleanup;
  assert.equal(cleanup.qaPort5192Listeners.length,0,'Task fixture still listening');
  assert.equal(cleanup.taskFixtureProcess.length,0,'Task fixture process remains');
})().catch(e=>{report.passed=false;report.error=e.message;console.error(e.message);process.exitCode=1;}).finally(()=>{
  for(const agent of Object.values(agents))agent.destroy();
  report.finishedAt=new Date().toISOString();fs.writeFileSync(path.join(out,'health-logs.json'),JSON.stringify(report,null,2));
  console.log(JSON.stringify({passed:report.passed,healthyServices:report.services.filter(s=>s.health==='healthy').length,
    runningTunnel:report.services.some(s=>s.name==='indian_ott_cloudflared'&&s.status==='running'),recoveredStartupUrls:report.recoveredStartupUrls,
    logs:report.logs.map(r=>({service:r.service,lines:r.lineCount,errors:r.errorCandidates.length,stableErrors:r.stableErrorCount}))}));
});
function dockerDiagnosticCleanup() {
  const command="$listeners=@(Get-NetTCPConnection -LocalPort 5192 -State Listen -ErrorAction SilentlyContinue | Select-Object LocalPort,OwningProcess); $fixture=@(Get-Process -Id 61168 -ErrorAction SilentlyContinue | Select-Object Id,ProcessName); $browsers=@(Get-CimInstance Win32_Process | Where-Object {$_.Name -in 'msedge.exe','chrome.exe' -and $_.CommandLine -match 'playwright_chromiumdev_profile'} | Select-Object ProcessId,ParentProcessId); [pscustomobject]@{qaPort5192Listeners=$listeners;taskFixtureProcess=$fixture;headlessQaBrowsers=$browsers}|ConvertTo-Json -Depth 4";
  const result=spawnSync('powershell',['-NoProfile','-Command',command],{encoding:'utf8',maxBuffer:1024*1024});
  assert.equal(result.status,0,'Cleanup diagnostic failed');return JSON.parse(result.stdout);
}
