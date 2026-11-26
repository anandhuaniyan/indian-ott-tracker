// Verify exact Pixel-only staged payload, preserving every other baseline file.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),base=path.join(root,'tmp/property-camera-20261009/stage-frontend'),stage=path.join(root,'tmp/pixel-art-20261009/stage-frontend');
const overlays=['ArcadeGame.jsx','PixelStudio.jsx','pixelCollection.js','pixelStudioEngine.js','pixel-studio.css','pixelCollection.test.js','PixelStudio.test.jsx'].map(f=>'src/games/'+f);
const sha=f=>crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
function files(dir){return fs.readdirSync(dir,{withFileTypes:true}).filter(e=>!['node_modules','dist'].includes(e.name)).flatMap(e=>e.isDirectory()?files(path.join(dir,e.name)).map(f=>e.name+'/'+f):[e.name]);}
const original=files(base),candidate=files(stage),changed=candidate.filter(f=>!original.includes(f)||sha(path.join(base,f))!==sha(path.join(stage,f)));
assert.deepEqual(changed.sort(),[...overlays].sort(),'Only seven Pixel source/test overlays');
assert(original.every(f=>candidate.includes(f)),'No baseline file removed');
const source=overlays.map(f=>{const digest=sha(path.join(stage,f));assert.equal(digest,sha(path.join(root,'frontend',f)),f+' current source parity');return {path:'frontend/'+f,sha256:digest};});
const manifest={at:new Date().toISOString(),localOnly:true,deployed:false,runtimeSource:source.filter(f=>!f.path.includes('.test.')),tests:source.filter(f=>f.path.includes('.test.')),unchangedBaselineFiles:original.length-1,baseline:'Verified deployed Property Empire camera/mobile source stage',buildConfigPreserved:true,backendChanged:false,seoChanged:false,productionChanged:false};
const dist=path.join(stage,'dist');manifest.dist=files(dist).map(f=>({path:f,sha256:sha(path.join(dist,f))}));
fs.writeFileSync(path.join(root,'tmp/pixel-art-20261009/scope-manifest.json'),JSON.stringify(manifest,null,2));
console.log(JSON.stringify({passed:true,runtimeFiles:manifest.runtimeSource.length,testFiles:manifest.tests.length,distFiles:manifest.dist.length,unchangedBaselineFiles:manifest.unchangedBaselineFiles}));
