// Original, hand-authored studio artwork. Never substituted into ranked/Daily runs.
const art = (id, name, tier, unlockAt, palette, rows) => {
  const width = rows.length;
  if (rows.some(row => row.length !== width || /[^0-4]/.test(row))) throw Error('Invalid pixel art: '+id);
  return Object.freeze({id,name,tier,unlockAt,width,palette:Object.freeze(palette),cells:Object.freeze(rows.flatMap(row=>[...row].map(Number)))});
};
export const PIXEL_COLLECTION = Object.freeze([
  art('sunrise-bloom','Sunrise Bloom','Easy',0,['#183944','#f9c65d','#ed8066','#7bb996','#f5ead6'],[
    '00011000','00122100','01244210','01244210','00122100','00033000','00333000','00033000']),
  art('little-kite','Little Kite','Easy',0,['#22364e','#f2b76a','#e58eac','#79cbd1','#eee8cf'],[
    '00010000','00121000','01232100','00121000','00010000','00004000','00044000','00004000']),
  art('cozy-cup','Cozy Cup','Easy',0,['#29334a','#dc91aa','#e6b35f','#f0e3cf','#8ab6c3'],[
    '00303000','00030000','00111100','00144120','00144102','00111120','00011000','03333330']),
  art('moon-snail','Moon Snail','Easy',0,['#25344a','#c59abf','#f2ca77','#90c5bd','#ede3d6'],[
    '00002200','00211200','02142100','02112100','00222030','00033333','00333330','00000000']),
  art('berry-basket','Berry Basket','Easy',0,['#263a42','#de7e91','#e0b578','#a4c19b','#f0e5c9'],[
    '00022000','00200200','03113100','01111100','02222220','00242400','00222200','00022000']),
  art('harbour-light','Harbour Light','Medium',0,['#233650','#e99982','#ead3a1','#7abcc9','#f4ead7'],[
    '000000040000','000000444000','000002222200','000000110000','000002442000','000002222000','000002112000','000002112000','000002442000','000022222200','033333333330','003303303300']),
  art('orchard-fox','Orchard Fox','Medium',0,['#263b48','#df9e72','#efcc94','#e7e3d3','#6ea89e'],[
    '001000001000','011100011100','012111112100','011111111100','001311310000','001333310000','000133100000','000111100000','001111110000','001131111100','000131122100','044444444440']),
  art('silk-butterfly','Silk Butterfly','Medium',2,['#283746','#dc86b3','#e8bb73','#72b5be','#f0e8d2'],[
    '000004400000','011004400110','122104401221','123214412321','123314413321','012214412210','001144441100','012214412210','123104401321','121004400121','010004400010','000000000000']),
  art('quiet-sail','Quiet Sail','Medium',4,['#25394e','#e8c27c','#efdfc7','#83c7cd','#df938d'],[
    '000001000000','000021000000','000221400000','002221440000','022221444000','222221444400','000001000000','011111111110','001111111100','033333333330','330033003303','003300330030']),
  art('pond-lotus','Pond Lotus','Medium',6,['#243c4a','#e69daa','#efc97c','#7bb9a1','#93c8ce'],[
    '000000000000','000001000000','000011100000','000111110000','001121211000','011122211100','001122211000','000111110000','003333333000','033303033330','004444444400','044004400440']),
  art('festival-lantern','Festival Lantern','Advanced',0,['#29334b','#d97d85','#efbc68','#80b7b5','#eee0be'],[
    '0000000220000000','0000022222200000','0000200000020000','0000200000020000','0000111111100000','0001222222210000','0012242244221000','0012242244221000','0012222222221000','0012242244221000','0012242244221000','0001222222210000','0000111111100000','0000000330000000','0000003333000000','0000000330000000']),
  art('peacock-garden','Peacock Garden','Advanced',3,['#24384d','#70bfc3','#ddb570','#91b995','#e9dfc3'],[
    '0000333333000000','0003121121300000','0031242242130000','0312414414213000','0312444444213000','0031242242130000','0003111111300000','0000331133000000','0000001100000000','0000011440000000','0000111100000000','0001111110000000','0001112111000000','0000112211000000','0000020020000000','0333333333333300']),
  art('hill-train','Hill Train','Advanced',5,['#273b51','#db8f80','#e4c276','#83b4b2','#ece4cf'],[
    '0000000004400000','0000000044000000','0000000440000000','0000000000000000','0000000000200000','0011111001210000','0014411001210000','0014411111110000','0011111111111000','0021221221222000','0002200220020000','0333333333333300','0000333300000000','0003333333000000','0033333333300000','0333333333333000']),
  art('starlight-dome','Starlight Dome','Advanced',7,['#263650','#e4b96f','#d394af','#79b6c4','#f1e5cf'],[
    '0004000000004000','0000000004000000','0000001111000000','0000113333110000','0001333333331000','0013333333333100','0013333333333100','0011111111111100','0002222222222000','0002442442442000','0002442442442000','0002222222222000','0002222442222000','0002222442222000','0011111111111100','0000000000000000']),
  art('alpine-reflection','Alpine Reflection','Advanced',9,['#273b50','#e9c378','#ece4d2','#81b5bf','#94b698'],[
    '0000000000110000','0000000001111000','0000020000110000','0000222000000000','0002232200200000','0022333222220000','0223333322332000','2233333333333200','0444444444444400','0333333333333300','0033333333333000','0003333333330000','0000333333300000','0000033333000000','0000003330000000','0000000300000000']),
]);
export const PIXEL_BY_ID = Object.fromEntries(PIXEL_COLLECTION.map(p=>[p.id,p]));
export const PIXEL_STORAGE_KEY = 'otttracker.pixel.collection.v1';
const count = n => Number.isFinite(n) ? Math.max(0,Math.min(10000,Math.floor(n))) : 0;
export function cleanPixelProgress(raw){
  const value={version:1,completed:{},guidanceDismissed:false};
  if(!raw || raw.version!==1)return value;
  value.guidanceDismissed=raw.guidanceDismissed===true;
  for(const p of PIXEL_COLLECTION){const row=raw.completed?.[p.id];if(row && typeof row==='object' && count(row.plays)>0)value.completed[p.id]={plays:count(row.plays),bestCorrections:count(row.bestCorrections)};}
  return value;
}
export function readPixelProgress(){try{return cleanPixelProgress(JSON.parse(localStorage.getItem(PIXEL_STORAGE_KEY)));}catch{return cleanPixelProgress(null);}}
export function savePixelProgress(value){try{localStorage.setItem(PIXEL_STORAGE_KEY,JSON.stringify(cleanPixelProgress(value)));return true;}catch{return false;}}
export function completePixelProgress(value,id,corrections){
  const next=cleanPixelProgress(value);if(!PIXEL_BY_ID[id])return next;
  const old=next.completed[id];next.completed[id]={plays:Math.min(10000,(old?.plays||0)+1),bestCorrections:old?Math.min(old.bestCorrections,count(corrections)):count(corrections)};return next;
}
export const availablePixelArt = (p,value) => Object.keys(cleanPixelProgress(value).completed).length>=p.unlockAt;
export function nextPixelArt(id,value){
  const start=PIXEL_COLLECTION.findIndex(p=>p.id===id);
  const ordered=[...PIXEL_COLLECTION.slice(start+1),...PIXEL_COLLECTION.slice(0,start+1)];
  return ordered.find(p=>availablePixelArt(p,value)&&!value.completed[p.id])||ordered.find(p=>availablePixelArt(p,value));
}
