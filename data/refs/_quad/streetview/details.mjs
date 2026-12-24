import {createRequire} from 'node:module';
import fs from 'node:fs';
const require=createRequire(process.cwd()+'/web/package.json'),puppeteer=require('puppeteer-core');
const dir=process.cwd()+'/data/refs/_quad/streetview';
const jobs=JSON.parse(fs.readFileSync(dir+'/detail-jobs.json'));
const browser=await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=gl-egl'],defaultViewport:{width:1920,height:1200,deviceScaleFactor:1}});
const report={method:'Rendered Google Maps browser screenshots on existing AWS forge',size:[1920,1200],views:[],unavailable:[]};
let next=0;
async function worker(){const page=await browser.newPage();try {while(next<jobs.length){const j=jobs[next++]; const sourceUrl=`https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=${j.lat},${j.lng}${j.pano ? "&pano="+j.pano : ""}&heading=${j.heading}&pitch=${j.pitch}&fov=${j.fov}`;try{await page.goto(sourceUrl,{waitUntil:'domcontentloaded',timeout:45000});await new Promise(r=>setTimeout(r,16000));const resolvedUrl=page.url();if(!resolvedUrl.includes('!1s')){report.unavailable.push({...j,sourceUrl});console.log('MISS',j.name);continue;}const file=j.name+'.jpg';await page.screenshot({path:dir+'/'+file,quality:95});report.views.push({file,requested:j,sourceUrl,resolvedUrl,capturedAt:new Date().toISOString(),visibleText:await page.evaluate(()=>document.body.innerText)});console.log('OK',j.name,resolvedUrl.slice(25,75));}catch(e){report.unavailable.push({...j,sourceUrl,error:String(e)});}finally{fs.writeFileSync(dir+'/details-manifest.json',JSON.stringify(report,null,2));}}}finally{await page.close();}}
try{await worker();}finally{await browser.close();}
