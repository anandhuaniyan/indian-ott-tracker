/* Read-only comparisons against the pre-task source snapshot. */
const fs=require('fs'),path=require('path'),assert=require('assert/strict');
const {pathToFileURL}=require('url');
const root=path.resolve(__dirname,'..'),baseline=path.join(root,'tmp/multiplayer-20261011/baseline');
const allowed=new Set(['frontend/src/games/FiveLines.jsx','frontend/src/games/RoomGame.jsx',
  'frontend/src/games/useMultiplayer.js','frontend/src/games/catalogue.js','frontend/src/games/GameArt.jsx',
  'frontend/src/games/multiplayer.test.jsx','frontend/src/games/gameLogic.test.jsx',
  'frontend/src/pages/Games.jsx','frontend/src/app/App.jsx','app/core/games/__init__.py',
  'app/core/multiplayer.py','app/api/v1/games_multiplayer.py','app/api/v1/games.py',
  'app/models/__init__.py','app/config/settings.py','requirements.txt']);
function walk(dir){return fs.readdirSync(dir,{withFileTypes:true}).flatMap(item=>{
  const file=path.join(dir,item.name);return item.isDirectory()?walk(file):[file];
});}
(async()=>{
  const {GAMES,SCORE_LIMITS}=await import(pathToFileURL(path.join(root,'frontend/src/games/catalogue.js')));
  const original=JSON.parse(fs.readFileSync(path.join(baseline,'registry.json'),'utf8'));
  assert.equal(original.length,23);assert.equal(GAMES.length,24);
  assert.deepEqual(GAMES.slice(0,23),original);assert.equal(GAMES[23].key,'chess');
  assert(!('chess' in SCORE_LIMITS));
  const changed=[],unchanged=[];
  for(const file of walk(baseline)){
    const relative=path.relative(baseline,file).replaceAll('\\','/');
    if(relative==='registry.json'||relative.includes('__pycache__'))continue;
    assert(fs.existsSync(path.join(root,relative)),`Removed original file: ${relative}`);
    if(fs.readFileSync(file).equals(fs.readFileSync(path.join(root,relative))))unchanged.push(relative);
    else {assert(allowed.has(relative),`Unexpected snapshot change: ${relative}`);changed.push(relative);}
  }
  const old=fs.readFileSync(path.join(baseline,'requirements.txt')).toString('utf16le').replace(/^\uFEFF/,'').replaceAll('\r\n','\n');
  const current=fs.readFileSync(path.join(root,'requirements.txt'),'utf8').replaceAll('\r\n','\n');
  assert.equal(current.replace('# Server-only chess rules: GPL-3.0-or-later.\nchess==1.11.2\n',''),old);
  const originalApp=fs.readFileSync(path.join(baseline,'frontend/src/app/App.jsx'),'utf8');
  const currentApp=fs.readFileSync(path.join(root,'frontend/src/app/App.jsx'),'utf8');
  for(const match of originalApp.matchAll(/path="(\/games\/[^"\s]+)"/g))assert(currentApp.includes(match[0]),`Route lost: ${match[1]}`);
  const result={EXISTING_GAMES_BEFORE:23,NEW_GAMES_ADDED:1,TOTAL_GAMES_AFTER:24,
    exactOriginalMetadataPreserved:true,originalGameRoutesPreserved:true,changed,unchanged,
    requirements:'Only chess==1.11.2 plus its license comment; UTF-16LE normalized to UTF-8',pass:true};
  fs.writeFileSync(path.join(root,'tmp/multiplayer-20261011/scope.json'),JSON.stringify(result,null,2));
  console.log(JSON.stringify({...result,unchanged:unchanged.length},null,2));
})().catch(error=>{console.error(error);process.exitCode=1;});
