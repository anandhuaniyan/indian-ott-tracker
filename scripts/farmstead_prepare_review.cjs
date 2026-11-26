// Source-only review payload. Does not inspect Docker, build images or deploy.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.resolve(__dirname,'..'),out=path.join(root,'ops/farmstead-quality-20261015');
const files=['FarmBuild.jsx','Farmstead.jsx','FarmArt.jsx','farmstead.js','farmstead.css'];
const entries=[];
for(const file of files){const relative='frontend/src/games/'+file,from=path.join(root,relative),to=path.join(out,'source',relative),bytes=fs.readFileSync(from);fs.mkdirSync(path.dirname(to),{recursive:true});if(fs.existsSync(to)&&!fs.readFileSync(to).equals(bytes))throw Error('Existing review payload differs: '+file);if(!fs.existsSync(to))fs.copyFileSync(from,to);entries.push({path:relative,bytes:bytes.length,sha256:crypto.createHash('sha256').update(bytes).digest('hex')});}
const manifest={status:'SOURCE_REVIEW_ONLY_NOT_DEPLOYABLE',productionInspected:false,imagesBuilt:false,backendRequired:false,migrationsRequired:false,baselineReconciliationRequired:true,files:entries};
fs.writeFileSync(path.join(out,'source-manifest.json'),JSON.stringify(manifest,null,2));console.log('Five-file source-only review payload prepared. No production access.');
