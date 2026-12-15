const {chromium}=require('playwright');const fs=require('fs');
(async()=>{
 const [,,mode,a,b,out]=process.argv;
 const br=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await br.newPage({viewport:{width:1080,height:1920}});
 p.on('console',m=>{const s=m.text();if(!s.includes('GPU stall'))console.log('C:',s)});p.on('pageerror',e=>console.log('E:',e.message));
 await p.goto('http://localhost:8765/scene2.html');await p.waitForFunction('window.ready',null,{timeout:180000});
 fs.mkdirSync(out,{recursive:true});
 let frames;
 if(mode==='test')frames=a.split(',').map((t,i)=>[i,+t]);
 else {const s=+a,e=+b;frames=[];for(let i=s;i<e;i++)frames.push([i,i/30]);}
 const t0=Date.now();
 for(const [i,t] of frames){
   const d=await p.evaluate(t=>{renderAt(t);return document.querySelector('canvas').toDataURL('image/jpeg',0.93)},t);
   fs.writeFileSync(`${out}/f${String(i).padStart(4,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'));
 }
 console.log('done',frames.length,'frames',((Date.now()-t0)/frames.length/1000).toFixed(2),'s/frame');
 await br.close();})();
