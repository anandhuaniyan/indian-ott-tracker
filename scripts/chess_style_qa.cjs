// Reuse the reviewed Chess interaction audit, restricted to Chess and fresh evidence.
const fs=require('fs'),path=require('path'),vm=require('vm');
const touch=process.argv.includes('--touch');
let source=fs.readFileSync(path.join(__dirname,touch?'chess_advanced_touch.cjs':'chess_advanced_browser.cjs'),'utf8')
 .replace("http://127.0.0.1:5238","http://127.0.0.1:5241")
 .replace('../tmp/chess-advanced-20261013/browser','../tmp/game-style-loading-20261014/chess')
 .replace('../tmp/chess-advanced-20261013/touch','../tmp/game-style-loading-20261014/chess-touch')
 .replace('for(const game of catalogue.games)','for(const game of catalogue.games.filter(g=>g.key===\'chess\'))')
 .replace("await page.getByRole('button',{name:'Confirm resignation',exact:true}).tap();","await audit(key,'resign-dialog');await page.getByRole('button',{name:'Confirm resignation',exact:true}).tap();");
if(touch)source=source.replace("await audit(key,'resign-dialog');",'');
else source=source.replace('canvas:[...document.querySelectorAll',"dialogOutside:[...document.querySelectorAll('dialog[open],dialog[open] button')].filter(e=>{const b=e.getBoundingClientRect();return b.left < -1 || b.top < -1 || b.right > innerWidth+1 || b.bottom > innerHeight+1;}).map(e=>e.tagName),smallDialogButtons:[...document.querySelectorAll('dialog[open] button')].filter(e=>e.getBoundingClientRect().height<44).length,canvas:[...document.querySelectorAll")
 .replace('&&!result.outside.length','&&!result.outside.length&&!result.dialogOutside.length&&!result.smallDialogButtons');
vm.runInNewContext(source,{require,__dirname,console,process,URL,setTimeout,clearTimeout},{filename:'chess-style-local-qa.cjs'});
