// Diagnose Compose's serialization without printing secret values.
const fs=require('node:fs'),path=require('node:path'),{execFileSync}=require('node:child_process');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'ops/property-empire-release-20261009');
const before=JSON.parse(fs.readFileSync(path.join(dir,'production-before.json'))),manifest=JSON.parse(fs.readFileSync(path.join(dir,'manifest.json')));
const live=JSON.parse(execFileSync('docker',['inspect','indian_ott_api'],{encoding:'utf8'}))[0];
const env=Object.fromEntries(live.Config.Env.map(s=>{const i=s.indexOf('=');return [s.slice(0,i),s.slice(i+1)];}));
const config=JSON.parse(execFileSync('docker',['compose','-p','indian-ott-tracker','--project-directory',root,...before.composeFiles.flatMap(f=>['-f',f]),'-f',path.join(dir,'release.override.yml'),'config','--format','json'],{cwd:root,encoding:'utf8',env:{...process.env,GAMES_RELEASE_ADMIN_HASH:env.ADMIN_PASSWORD_HASH,PROPERTY_RELEASE_API_IMAGE:manifest.candidate.api,PROPERTY_RELEASE_FRONTEND_IMAGE:manifest.candidate.frontend}}));
console.log(JSON.stringify(Object.entries(config.services.api.environment).filter(([k,v])=>String(v??'')!==env[k]).map(([key,value])=>({key,liveLength:env[key]?.length,configLength:String(value??'').length,dollarUnescapeEqual:String(value??'').replaceAll('$$','$')===env[key]})),null,2));
