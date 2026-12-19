const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [lay,fps]=[process.argv[2],+process.argv[3]];const [w,h]=lay=="wide"?[1920,1080]:[1080,1920];
const dir=`frames_${lay}`;fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir);
const b=await chromium.launch();const p=await b.newPage({viewport:{width:w,height:h}});
await p.goto(`http://localhost:8770/index.html?manual&layout=${lay}`);await p.evaluate(()=>window.ready);
const T=await p.evaluate(()=>window.TOTAL),N=Math.ceil(T*fps),el=p.locator('#c');
for(let i=0;i<N;i++){await p.evaluate(t=>window.renderAt(t),i/fps);await el.screenshot({path:`${dir}/f_${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:92});}
console.log(lay,'frames',N);await b.close();})();
