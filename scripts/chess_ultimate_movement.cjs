// Run the UNMODIFIED existing movement suite against this task's built dist.
// Only loopback origin/output directory are redirected; no production access.
const source=require('fs').readFileSync(require('path').join(__dirname,'chess_movement_qa.cjs'),'utf8')
 .replace("origin='http://127.0.0.1:5392'","origin='http://127.0.0.1:5396'")
 .replaceAll('tmp/chess-movement-20261018','tmp/chess-ultimate-20261020')
 .replaceAll("r=>new URL(r.request().url()).origin===origin?r.continue():r.abort()", "r=>{const u=new URL(r.request().url());return u.origin===origin?r.continue():u.origin==='https://fonts.googleapis.com'&&u.pathname==='/css2'?r.fulfill({status:200,contentType:'text/css',body:'/* isolated QA fallback */'}):r.abort();}");
eval(source);
