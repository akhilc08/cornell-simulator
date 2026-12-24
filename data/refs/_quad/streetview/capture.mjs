// Run on the existing forge from ~/far-above. No app build required.
import { createRequire } from 'node:module';
import fs from 'node:fs';
const require = createRequire(process.cwd() + '/web/package.json');
const puppeteer = require('puppeteer-core');
const out = process.cwd() + '/data/refs/_quad/streetview';
fs.mkdirSync(out, {recursive:true});
const browser = await puppeteer.launch({executablePath:'/usr/bin/google-chrome',headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-angle=vulkan','--enable-features=Vulkan','--disable-vulkan-surface'],defaultViewport:{width:1600,height:1000,deviceScaleFactor:1}});
try {
 const page = await browser.newPage();
 const views = [
  ['01-stone-row',42.4494,-76.4844,270],
  ['02-sibley-north',42.4494,-76.4844,0],
  ['03-goldwin-smith-east',42.4494,-76.4844,90],
  ['04-olin-uris-south',42.4494,-76.4844,180],
  ['05-quad-from-south',42.44835,-76.4846,0],
 ];
 const manifest = {capturedAt:new Date().toISOString(),size:[1600,1000],method:'Rendered Google Maps Street View in isolated headless Chrome on existing AWS forge',views:[]};
 for (const [name,lat,lng,heading] of views) {
  const url = `https://www.google.com/maps/@?api=1&map_action=pano&viewpoint=${lat},${lng}&heading=${heading}&pitch=5&fov=80`;
  await page.goto(url,{waitUntil:'domcontentloaded',timeout:60000});
  await new Promise(r=>setTimeout(r,15000));
  if (!page.url().includes('!1s')) throw new Error('No panorama resolved: '+url);
  const file = name+'.jpg';
  await page.screenshot({path:out+'/'+file,quality:92});
  const entry = {file,requested:{lat,lng,heading,pitch:5,fov:80},sourceUrl:url,resolvedUrl:page.url(),capturedAt:new Date().toISOString(),visibleText:await page.evaluate(()=>document.body.innerText)};
  manifest.views.push(entry);
  fs.writeFileSync(out+'/manifest.json',JSON.stringify(manifest,null,2)+'\n');
  console.log(name,entry.resolvedUrl.slice(0,110));
 }
} finally {await browser.close();}
