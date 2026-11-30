// Contact sheets for review only; each panel clips the top of a complete raw capture.
const fs=require('fs'),path=require('path'),{pathToFileURL}=require('url');
const root=path.resolve(__dirname,'../..');
const {chromium}=require(process.env.SOLIDMINT_PLAYWRIGHT||path.join(root,'shopify/launch-pack/tools/node_modules/playwright-core'));
const phase=process.argv[2]||'final';
const dir=path.join(root,'woo/.runtime/parity',phase);
const report=JSON.parse(fs.readFileSync(path.join(dir,'report.json'),'utf8'));
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.SOLIDMINT_CHROMIUM||path.join(root,'shopify/.runtime/browser-audit/chromium-1255/chrome-win64/chrome.exe')});
 for(const viewport of [390,1440]){
  const cell=viewport===1440?600:300,clip=viewport===1440?430:700;
  const html=`<!doctype html><style>body{margin:0;background:#ddd;font:14px system-ui}h1{margin:12px}section{display:grid;grid-template-columns:repeat(2,${cell}px);gap:8px;padding:8px}.panel{background:white}h2{margin:0;padding:8px;font-size:15px}.crop{height:${clip}px;overflow:hidden}img{display:block;width:100%;height:auto}</style><h1>${phase}: archived offline HTML / actual Woo — top-of-page panels, ${viewport}px</h1><section>`+report.themes.flatMap(t=>['archive','woo'].map(source=>`<div class="panel"><h2>${t.theme} · ${source}</h2><div class="crop"><img src="${pathToFileURL(path.join(dir,`${t.theme}-${source}-${viewport}.png`)).href}"></div></div>`)).join('')+'</section>';
  const file=path.join(dir,`contact-${viewport}.html`);fs.writeFileSync(file,html);
  const page=await browser.newPage({viewport:{width:cell*2+24,height:900}});
  await page.goto(pathToFileURL(file).href);await page.locator('img').evaluateAll(imgs=>Promise.all(imgs.map(i=>i.decode())));
  await page.screenshot({path:path.join(dir,`contact-${viewport}.png`),fullPage:true});await page.close();
 }
 await browser.close();
})().catch(e=>{console.error(e);process.exitCode=1});
