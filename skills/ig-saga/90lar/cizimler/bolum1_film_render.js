const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [out,fps,only]=[process.argv[2],+process.argv[3]||24,process.argv[4]];fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});
const p=await b.newPage({viewport:{width:720,height:1280}});p.on('pageerror',e=>console.log('err:',e.message));
await p.goto('http://localhost:8765/film.html');await p.waitForFunction('window.READY===true');
const times=only?only.split(',').map(Number):[...Array(Math.round(30*fps)).keys()].map(i=>i/fps);
let i=0;for(const t of times){await p.evaluate(t=>renderAt(t),t);await p.screenshot({path:`${out}/${only?('t'+t):String(i).padStart(4,'0')}.png`});i++;}
await b.close();console.log('frames',i);})();
