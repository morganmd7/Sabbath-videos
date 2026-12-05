// node still_v.js <projectDir> <outDir> <scene:time> ...  -> outDir/v_XX.png at 1080x1920
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [dir,out,...shots]=process.argv.slice(2);let b;
 try{b=await chromium.launch()}catch(e){b=await chromium.launch({executablePath:'/usr/bin/google-chrome'})}
 const p=await b.newPage({viewport:{width:720,height:1280},deviceScaleFactor:1.5});fs.mkdirSync(out,{recursive:true});
 p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+dir+'/index.html');await p.evaluate(()=>document.fonts.ready);
 for(const s of shots){const [i,t]=s.split(':').map(Number);await p.evaluate(i=>loadScene(i),i);await p.evaluate(t=>draw(t),t);await p.waitForTimeout(150);await p.screenshot({path:`${out}/v_${String(i).padStart(2,'0')}.png`})}
 console.log('no errors');await b.close()})();
