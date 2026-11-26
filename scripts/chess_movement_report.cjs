// Local evidence only: no network, Docker, database or production commands.
const fs=require('fs'),path=require('path'),cp=require('child_process'),crypto=require('crypto'),assert=require('assert/strict');
const root=path.resolve('.'),out=path.join(root,'tmp/chess-movement-20261018'),read=name=>JSON.parse(fs.readFileSync(path.join(out,name)));
const full=read('frontend-tests-final.json'),target=read('chess-tests-final.json'),before=read('chromium-baseline.json');
assert(full.success&&full.numFailedTests===0&&full.numPassedTests===1115);assert(target.success&&target.numPassedTests===84);
for(const name of ['remote-opponent','AI','castle'])assert.equal(before.results.find(r=>r.label===name).intermediate.length,0);
const browsers={};
for(const engine of ['chromium','webkit']){
 const r=read(engine+'-movement.json');assert.equal(r.results.length,23);assert.equal(r.errors.length,0);assert(r.results.every(r=>r.intermediate.length>0));
 const videos=fs.readdirSync(path.join(out,engine+'-video')).filter(n=>n.endsWith('.webm')).map(n=>({name:n,time:fs.statSync(path.join(out,engine+'-video',n)).mtimeMs})).sort((a,b)=>b.time-a.time);
 assert(videos.length);fs.copyFileSync(path.join(out,engine+'-video',videos[0].name),path.join(out,engine+'-gameplay.webm'));
 browsers[engine]={cases:r.results.length,minIntermediateFrames:Math.min(...r.results.map(r=>r.intermediate.length)),uncaughtPageErrorsAnd5xx:r.errors,recording:engine+'-gameplay.webm'};
}
const hash=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
assert.equal(hash('frontend/src/games/ChessArt.jsx'),hash('ops/chess-premium-release-20261018/source/src/games/ChessArt.jsx'));
const build=cp.spawnSync(process.execPath,['node_modules/vite/bin/vite.js','build','--outDir','../tmp/chess-movement-20261018/dist'],{cwd:path.join(root,'frontend'),encoding:'utf8',timeout:120000});
fs.writeFileSync(path.join(out,'build.log'),build.stdout+build.stderr);assert.equal(build.status,0);
const files=['frontend/src/games/Chess.jsx','frontend/src/games/ChessMotion.jsx','frontend/src/games/chess.css','frontend/src/games/ChessMotion.test.jsx','scripts/chess_movement_preview.py','scripts/chess_movement_qa.cjs','scripts/chess_movement_report.cjs','docs/chess-movement-20261018.md'];
const evidence={at:new Date().toISOString(),deployed:false,productionCommandsPerformed:false,frontendTests:{passed:full.numPassedTests,failed:full.numFailedTests,files:full.testResults.length},targetedTests:{passed:target.numPassedTests,failed:target.numFailedTests},productionBuild:{exitCode:build.status},browsers,premiumArtSHA256:hash('frontend/src/games/ChessArt.jsx'),sourceHashes:Object.fromEntries(files.map(f=>[f,hash(f)])),physicalDevices:'NOT_VERIFIED'};
fs.writeFileSync(path.join(out,'final-evidence.json'),JSON.stringify(evidence,null,2));console.log(JSON.stringify(evidence,null,2));
