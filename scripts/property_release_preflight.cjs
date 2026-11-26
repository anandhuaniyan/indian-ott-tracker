// Offline scoped-payload evidence only. No Docker, network or production writes.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..');
const baseline=path.join(root,'tmp/games-release-20261008/stage-frontend');
const stage=path.join(root,'tmp/property-camera-20261009/stage-frontend');
const out=path.join(root,'ops/property-empire-release-20261009');
const hash=file=>crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const walk=(dir,prefix='')=>fs.readdirSync(dir,{withFileTypes:true}).flatMap(e=>e.isDirectory()?walk(path.join(dir,e.name),prefix+e.name+'/'):[prefix+e.name]);
const allowed=['games/BoardCamera.jsx','games/board-camera.css','games/PropertyEmpire.jsx','games/PrintedBoard.jsx'];
const runtime=walk(path.join(stage,'src')).filter(f=>!/\.test\./.test(f));
const changed=runtime.filter(f=>!fs.existsSync(path.join(baseline,'src',f))||hash(path.join(stage,'src',f))!==hash(path.join(baseline,'src',f)));
assert.deepEqual(changed.sort(),allowed.sort(),'Runtime change exceeds the verified Property Empire scope');
for(const file of changed)assert.equal(hash(path.join(stage,'src',file)),hash(path.join(root,'frontend/src',file)),'Verified stage/local source drift');
assert.equal(hash(path.join(stage,'nginx.conf')),hash(path.join(baseline,'nginx.conf')),'SEO/nginx changed');
assert.equal(hash(path.join(stage,'vite.config.js')),hash(path.join(baseline,'vite.config.js')),'Build configuration changed');
const reports=['tmp/property-camera-20261009/evidence/camera-results.json','tmp/property-camera-20261009/evidence/multiplayer-results.json'];
for(const report of reports)assert.equal(JSON.parse(fs.readFileSync(path.join(root,report))).passed,true,'Verification report failed');
fs.mkdirSync(out,{recursive:true});
const result={at:new Date().toISOString(),offlinePayloadVerified:true,productionCompatibilityVerified:false,deployed:false,
  requiredServices:['api','frontend'],backendAuthoritativeNames:true,
  runtimeSource:changed.map(f=>({path:'frontend/src/'+f,sha256:hash(path.join(stage,'src',f))})),
  backendSource:{path:'app/core/games/property_empire.py',sha256:hash(path.join(root,'app/core/games/property_empire.py'))},
  nginxSha256:hash(path.join(stage,'nginx.conf')),
  dist:walk(path.join(stage,'dist')).map(f=>({path:f,sha256:hash(path.join(stage,'dist',f))})),
  reports,blocker:'Docker Desktop startup crashed at its dockerInference runtime socket. Current running images, Compose configuration, exact candidates and rollback must be verified once engine is available.'};
fs.writeFileSync(path.join(out,'offline-payload.json'),JSON.stringify(result,null,2));
console.log(JSON.stringify({offlinePayloadVerified:true,runtimeFiles:changed.length,requiredServices:result.requiredServices,distFiles:result.dist.length,deployed:false}));
