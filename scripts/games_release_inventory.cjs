/* Read-only release provenance. Generated evidence only; never deploys or reads secrets. */
const fs=require('node:fs/promises'),path=require('node:path'),crypto=require('node:crypto');
const {execFileSync}=require('node:child_process');
const root=path.resolve(__dirname,'..'),release=path.join(root,'tmp/games-release-20261008');
const phase=process.argv[2]||'before';if(!['before','after'].includes(phase))throw Error('Unknown phase');
const hash=async file=>crypto.createHash('sha256').update(await fs.readFile(file)).digest('hex');
async function files(dir,prefix=''){const result=[];for(const entry of await fs.readdir(dir,{withFileTypes:true})){const relative=path.posix.join(prefix,entry.name);if(entry.isDirectory())result.push(...await files(path.join(dir,entry.name),relative));else if(entry.isFile())result.push(relative);}return result.sort();}
async function differences(base,candidate){const changes=[];for(const relative of await files(candidate)){const file=path.join(candidate,relative);let previous=null;try{previous=await hash(path.join(base,relative));}catch{}const next=await hash(file);if(previous!==next)changes.push({path:relative,before:previous,after:next});}return changes;}
(async()=>{
 const services=[];for(const name of ['indian-ott-tracker-frontend-1','indian_ott_api','indian_ott_postgres','indian_ott_redis','indian-ott-tracker-worker-1','indian-ott-tracker-beat-1','indian_ott_cloudflared']){
  const [id,image,status]=execFileSync('docker',['inspect','--format','{{.Id}}|{{.Image}}|{{.State.Status}}',name],{encoding:'utf8'}).trim().split('|');services.push({name,id,image,status});
 }
 const result={at:new Date().toISOString(),phase,services,stoppedQaPids:[46736,56804,14092,40568]};
 await fs.mkdir(path.join(release,'evidence'),{recursive:true});
 if(phase==='after'){
  const before=JSON.parse(await fs.readFile(path.join(release,'evidence/production-before.json'),'utf8'));
  result.productionIdentitiesUnchanged=services.every(service=>before.services.some(old=>old.name===service.name&&old.id===service.id&&old.image===service.image));
  if(!result.productionIdentitiesUnchanged)throw Error('Protected production identity changed; investigate, never deploy');
  const cleanupCommand="$listeners=@(Get-NetTCPConnection | Where-Object {$_.LocalPort -in 5191,5192,8020,8021 -and $_.State -eq 'Listen'} | Select-Object LocalPort,OwningProcess); $browsers=@(Get-CimInstance Win32_Process | Where-Object {$_.Name -in 'msedge.exe','chrome.exe' -and $_.CommandLine -match 'playwright_chromiumdev_profile'} | Select-Object ProcessId,ParentProcessId); [pscustomobject]@{QaListeners=$listeners;HeadlessQaBrowsers=$browsers}|ConvertTo-Json -Depth 4";
  result.qaCleanup=JSON.parse(execFileSync('powershell',['-NoProfile','-Command',cleanupCommand],{encoding:'utf8'}));
 }
 await fs.writeFile(path.join(release,'evidence/production-'+phase+'.json'),JSON.stringify(result,null,2));
 const baseline=path.join(root,'tmp/property-printed-release-20261006/stage-frontend'),candidate=path.join(release,'stage-frontend');
 const source=await differences(path.join(baseline,'src'),path.join(candidate,'src'));
 if(source.some(item=>!item.path.startsWith('games/')))throw Error('Non-game source change in candidate');
 for(const item of source)if(await hash(path.join(root,'frontend/src',item.path))!==item.after)throw Error('Current game source drifted from tested stage: '+item.path);
 const allGameDrift=await differences(path.join(root,'frontend/src/games'),path.join(candidate,'src/games'));
 if(allGameDrift.length)throw Error('Current registry/game implementation differs from tested stage: '+allGameDrift.map(file=>file.path).join(', '));
 const currentArtwork=[];
 for(const relative of await files(path.join(root,'frontend/public/games'))){
  const workspaceHash=await hash(path.join(root,'frontend/public/games',relative));
  let liveHash=null;try{liveHash=await hash(path.join(release,'live-html/games',relative));}catch(error){if(error.code!=='ENOENT')throw error;}
  currentArtwork.push({path:'games/'+relative,workspace:workspaceHash,live:liveHash,match:workspaceHash===liveHash});
 }
 const publicChanges=await differences(path.join(baseline,'public'),path.join(candidate,'public'));
 if(publicChanges.length)throw Error('Unexpected public artwork change');
 const baselineDist=path.join(baseline,'dist'),live=path.join(release,'live-html');
 const mismatchedBaseline=[];for(const relative of await files(baselineDist))if(await hash(path.join(baselineDist,relative))!==await hash(path.join(live,relative)))mismatchedBaseline.push(relative);
 if(mismatchedBaseline.length)throw Error('Frozen baseline assets differ from live image');
 const dist=[];for(const relative of await files(path.join(candidate,'dist')))dist.push({path:relative,sha256:await hash(path.join(candidate,'dist',relative))});
 const overwritten=[];for(const item of dist){try{const old=await hash(path.join(live,item.path));if(old!==item.sha256)overwritten.push(item.path);}catch{}}
 if(overwritten.some(item=>item!=='index.html'))throw Error('Candidate overwrites an existing static asset');
 const backend=[];
 const apiCapture=path.join(release,'live-games-api');
 for(const relative of (await files(path.join(apiCapture,'core-games'))).filter(file=>file.endsWith('.py'))){
  const deployed=await hash(path.join(apiCapture,'core-games',relative)),fixture=await hash(path.join(root,'app/core/games',relative));
  backend.push({path:'app/core/games/'+relative,live:deployed,fixture,match:deployed===fixture});
 }
 for(const [capture,relative] of [['games.py','app/api/v1/games.py'],['games_multiplayer.py','app/api/v1/games_multiplayer.py'],['multiplayer.py','app/core/multiplayer.py']]){
  const deployed=await hash(path.join(apiCapture,capture)),fixture=await hash(path.join(root,relative));
  backend.push({path:relative,live:deployed,fixture,match:deployed===fixture});
 }
 const manifest={liveFrontend:services[0].image,liveApi:services[1].image,sourceChanges:source,publicChanges,frozenBaselineFilesVerified:(await files(baselineDist)).length,
  nginxPreservedSha256:await hash(path.join(release,'live-nginx.conf')),dist,overwritten,deployRuntimeFiles:source.filter(item=>!item.path.includes('.test.')).map(item=>'frontend/src/'+item.path),
  candidateImageTag:'otttracker-games-mobile:candidate-20261009',frontendOnly:true,noBackendPayload:true,keepExistingAssets:true,backendFixtureSource:backend,backendFixtureMatchesLive:backend.every(file=>file.match),currentGameSourceMatchesStage:true,currentGameArtwork:currentArtwork,currentGameArtworkMatchesLive:currentArtwork.every(file=>file.match)};
 manifest.candidateImageId=execFileSync('docker',['image','inspect',manifest.candidateImageTag,'--format','{{.Id}}'],{encoding:'utf8'}).trim();
 if(phase==='after'){
  const imageHtml=path.join(release,'candidate-html');let preserved=0;
  for(const relative of await files(live)){
   if(relative==='index.html')continue;
   if(await hash(path.join(live,relative))!==await hash(path.join(imageHtml,relative)))throw Error('Candidate lost/modified live asset '+relative);preserved++;
  }
  for(const item of dist)if(await hash(path.join(imageHtml,item.path))!==item.sha256)throw Error('Image payload mismatch '+item.path);
  if(await hash(path.join(release,'candidate-nginx.conf'))!==manifest.nginxPreservedSha256)throw Error('Candidate changed live nginx');
  manifest.imagePayloadVerified=true;manifest.existingAssetsPreserved=preserved;
 }
 await fs.writeFile(path.join(release,'evidence/release-manifest.json'),JSON.stringify(manifest,null,2));
 console.log(JSON.stringify({phase,productionUnchanged:result.productionIdentitiesUnchanged,sourceChanges:source.length,runtimeFiles:manifest.deployRuntimeFiles.length,distFiles:dist.length,publicChanges:publicChanges.length,baselineVerified:manifest.frozenBaselineFilesVerified}));
})().catch(error=>{console.error(error);process.exitCode=1;});
