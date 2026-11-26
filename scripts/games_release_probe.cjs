// Bounded, read-only localhost probe and Windows diagnostics. No service changes.
const http=require('node:http'),fs=require('node:fs/promises'),path=require('node:path');
const {execFileSync}=require('node:child_process');
const out=path.join(__dirname,'../tmp/games-release-20261008/evidence');
const agent=new http.Agent({keepAlive:true,maxSockets:2,maxFreeSockets:2});
const ports=process.env.GAMES_PROBE_PORTS ? process.env.GAMES_PROBE_PORTS.split(',').map(Number) : [8021,5192];
if(ports.some(port=>![8021,5192].includes(port)))throw Error('Only task-owned loopback fixture ports allowed');
const reportFile=process.env.GAMES_PROBE_REPORT||'fixture-probe.json';
if(path.basename(reportFile)!==reportFile)throw Error('Report must stay inside evidence');
const paths=['/api/v1/auth/me','/api/v1/games/cine-guess/leaderboard?limit=5'];
function get(port,url){return new Promise((resolve,reject)=>{
 const request=http.get({hostname:'127.0.0.1',port,path:url,agent,timeout:8000},response=>{response.resume();response.on('end',()=>resolve(response.statusCode));});
 request.on('error',reject);request.on('timeout',()=>request.destroy(Error('Probe timeout')));
});}
(async()=>{
 const results=[];try{for(const port of ports){
  const statuses=[];await Promise.all([0,1].map(async worker=>{for(let i=0;i<40;i++){const url=paths[(i+worker)%paths.length],status=await get(port,url);statuses.push(status);if(status!==(url.includes('auth/me')?401:200))throw Error('Unexpected HTTP '+status+' at '+port+url);}}));
  results.push({port,requests:statuses.length,maxConcurrency:2,statusCounts:statuses.reduce((counts,status)=>({...counts,[status]:(counts[status]||0)+1}),{})});
 }}finally{agent.destroy();}
 const ps="$events=@(Get-WinEvent -FilterHashtable @{LogName='System';StartTime=[datetime]'2026-10-08T16:35:00';Id=4227,4231,2019,2020} -MaxEvents 12 -ErrorAction SilentlyContinue | Select-Object TimeCreated,Id,ProviderName,Message); $states=@(Get-NetTCPConnection | Group-Object State | Select-Object Name,Count); [pscustomobject]@{Events=$events;SocketStates=$states}|ConvertTo-Json -Depth 5";
 const diagnostics=JSON.parse(execFileSync('powershell',['-NoProfile','-Command',ps],{encoding:'utf8'}));
 await fs.mkdir(out,{recursive:true});await fs.writeFile(path.join(out,reportFile),JSON.stringify({at:new Date().toISOString(),passed:true,results,diagnostics},null,2));
 console.log(JSON.stringify({passed:true,results,tcpResourceEvents:diagnostics.Events.length}));
})().catch(error=>{agent.destroy();console.error(error);process.exitCode=1;});
