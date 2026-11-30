// Real localhost Woo pages versus archived offline preview fixtures. No source writes.
const fs = require('fs');
const path = require('path');
const {pathToFileURL} = require('url');
const {execFileSync} = require('child_process');
const root = path.resolve(__dirname,'../..');
const {chromium} = require(process.env.SOLIDMINT_PLAYWRIGHT || path.join(root,'shopify/launch-pack/tools/node_modules/playwright-core'));
const executablePath = process.env.SOLIDMINT_CHROMIUM || path.join(root,'shopify/.runtime/browser-audit/chromium-1255/chrome-win64/chrome.exe');
const phase = process.argv[2] || 'baseline';
const themes = process.argv.slice(3).length ? process.argv.slice(3) : ['bazaar','market','atlas','gridline','exchange','blockparty','gather','switchyard'];
const out = path.join(root,'woo/.runtime/parity',phase);
fs.mkdirSync(out,{recursive:true});
function cli(args) { return execFileSync('docker',['compose','-f',path.join(__dirname,'compose.yaml'),'run','--rm','cli',...args],{cwd:root,encoding:'utf8',timeout:120000,stdio:['ignore','pipe','pipe']}); }
function validateNativeStructure(item,theme,report){
 if(phase==='baseline'||item.source!=='woo')return;
 const issues=[];
 if(!item.structure.returnsLinks.some(a=>a.visible&&a.href.startsWith('http://localhost:18080/')))issues.push('Visible native Returns and refunds footer link missing');
 if(item.route==='/'){
  if(item.structure.shelves.length!==4)issues.push('Expected four curated department shelves for this fixture');
  if(!item.structure.toolbar)issues.push('Native department/sort toolbar missing');
  if(!item.structure.nativeCards.length)issues.push('No real native product cards');
 }
 if(item.structure.nativeCards.some(card=>!card.price||!card.action))issues.push('Native card missing real price or Woo action URL');
 if(item.route==='/product/dummy-devotional-study/'&&(!item.structure.productPrice||!item.structure.cartAddAction))issues.push('Single product missing real price/add-to-cart action');
 if(item.route==='/checkout/'&&!item.structure.checkoutForm)issues.push('Populated real Woo checkout missing');
 if(item.route==='/returns/'&&!item.structure.returnsContent)issues.push('Returns route did not render the published return policy copy');
 if(issues.length)report.failures.push({theme,width:item.width,route:item.route,issues});
}
async function measure(page) {
 const decodeFailures = await page.locator('img').evaluateAll(async imgs => {
  for (const img of imgs) img.loading='eager';
  const results = await Promise.all(imgs.filter(img => img.currentSrc || img.getAttribute('src')).map(async img => {
   try { await img.decode(); return null; }
   catch(error) { return {src:img.currentSrc || img.src, error:String(error)}; }
  }));
  return results.filter(Boolean);
 });
 const result = await page.evaluate(()=>{
  const rect=s=>{const e=document.querySelector(s); if(!e)return null; const r=e.getBoundingClientRect(),c=getComputedStyle(e); return {x:Math.round(r.x),y:Math.round(r.y+scrollY),width:Math.round(r.width),height:Math.round(r.height),font:c.fontFamily,fontSize:c.fontSize,color:c.color,background:c.backgroundColor};};
  const headings=[...document.querySelectorAll('main h1,main h2,main h3')].map(e=>({tag:e.tagName,text:e.textContent.trim(),y:Math.round(e.getBoundingClientRect().y+scrollY)}));
  const returnsLinks=[...document.querySelectorAll('footer a')].filter(a=>/return|refund/i.test(a.textContent)).map(a=>({text:a.textContent.trim(),href:a.href,visible:!!(a.offsetWidth||a.offsetHeight||a.getClientRects().length)}));
  const structure={returnsLinks,shelves:[...document.querySelectorAll('.shop-shelf')].map(e=>({title:e.querySelector('h2')?.textContent.trim(),productCount:e.querySelectorAll('li.product').length})),toolbar:!!document.querySelector('.shop-toolbar select[name="department"]'),nativeCards:[...document.querySelectorAll('li.product')].map(e=>({name:e.querySelector('.shop-card-title,.woocommerce-loop-product__title')?.textContent.trim(),price:e.querySelector('.price')?.textContent.trim(),action:e.querySelector('.shop-card-cta a')?.getAttribute('href'),saved:!!e.querySelector('[data-item-toggle="saved"]'),quickLook:!!e.querySelector('[data-quick-product]')})),productPrice:document.querySelector('.summary .price')?.textContent.trim(),cartAddAction:!!document.querySelector('form.cart .single_add_to_cart_button'),checkoutForm:!!document.querySelector('.wc-block-checkout,.woocommerce-checkout'),returnsContent:/Start a return or report a problem/.test(document.querySelector('main .entry-content')?.textContent||'')};
  return {structure,title:document.title,url:location.href,viewport:innerWidth,scrollWidth:document.documentElement.scrollWidth,overflow:Math.max(0,document.documentElement.scrollWidth-innerWidth),height:document.documentElement.scrollHeight,header:rect('header'),main:rect('main'),home:rect('.shop-home'),hero:rect('[data-storefront-experience]'),footer:rect('footer'),footerColumns:document.querySelectorAll('footer .footer-column,footer .shop-foot-col,footer .footer-link-column').length,footerLinks:[...document.querySelectorAll('footer a')].map(a=>({text:a.textContent.trim(),href:a.href})),setupText:/complete.*setup|setup.*complete|finish.*setup/i.test(document.querySelector('footer')?.innerText||''),headings,productCards:document.querySelectorAll('.shop-product-card,.shop-card,.shop-tile,.product-card,ul.products li.product').length,featureCount:document.querySelectorAll('.shop-feature').length,images:[...document.images].map(i=>({src:i.currentSrc,alt:i.alt,broken:i.complete&&i.currentSrc&&!i.naturalWidth})),links:[...document.querySelectorAll('main a[href]')].map(a=>({text:a.textContent.trim().slice(0,100),href:a.href})),buttons:[...document.querySelectorAll('main button')].map(e=>e.textContent.trim()),fonts:document.fonts.status};
 });
 return {...result,decodeFailures};
}
(async()=>{
 const report={phase,started:new Date().toISOString(),scope:'Archived offline HTML previews versus real localhost WordPress/WooCommerce pages. Native final UI intentionally modernizes styling while retaining source merchandising structure. Dummy content; different platform-specific routes and content; no pixel-perfection claim.',themes:[],failures:[]};
 const browser=await chromium.launch({executablePath,headless:true});
 const productId=Number(cli(['eval','echo wc_get_product_id_by_sku("PARITY-QA-DEVOTIONAL");']).trim());
 if(!productId)throw Error('Run parity-fixtures.php first');
 for(const theme of themes){
  console.log('Auditing '+theme);
  cli(['theme','install','/dist/solidmint-'+theme+'.zip','--force','--activate']);
  cli(['eval','set_theme_mod("nav_menu_locations", ["primary" => (int) get_option("solidmint_qa_menu")]);']);
  const result={theme,cases:[],links:[]};
  if(phase!=='baseline'){
   result.returnsPage=JSON.parse(cli(['eval','if(!function_exists("solidmint_refunds_page")){echo "null";return;} $p=solidmint_refunds_page(true); echo wp_json_encode($p ? ["id"=>$p->ID,"status"=>$p->post_status,"type"=>$p->post_type,"passwordProtected"=>(bool)$p->post_password,"url"=>get_permalink($p)] : null);']).trim());
   if(!result.returnsPage||result.returnsPage.status!=='publish'||result.returnsPage.passwordProtected)report.failures.push({theme,issue:'Returns must resolve to a genuinely published public WP page',found:result.returnsPage});
  }
  await Promise.all([390,768,1440].map(async width=>{
   const context=await browser.newContext({viewport:{width,height:900}});
   const page=await context.newPage();
   for(const source of ['archive','woo']){
    const errors=[]; const onError=e=>errors.push(String(e)); page.on('pageerror',onError);
    const url=source==='archive'?pathToFileURL(path.join(root,'shopify/launch-pack/themes/preview',theme+'.html')).href:'http://localhost:18080/';
    const response=await page.goto(url,{waitUntil:'load',timeout:45000}); await page.waitForTimeout(150);
    const item={source,width,route:'/',status:response?.status()||null,errors,...await measure(page)};
    item.screenshot=path.relative(root,path.join(out,`${theme}-${source}-${width}.png`)).replaceAll('\\','/');
    await page.screenshot({path:path.join(root,item.screenshot),fullPage:true});
    result.cases.push(item); page.off('pageerror',onError);
    validateNativeStructure(item,theme,report);
    if(item.overflow>2 || item.decodeFailures.length || item.images.some(i=>i.broken) || errors.length) report.failures.push({theme,source,width,route:'/',overflow:item.overflow,errors,decodeFailures:item.decodeFailures,brokenImages:item.images.filter(i=>i.broken)});
   }
   if(width!==768||phase!=='baseline'){
    for(const route of ['/shop/','/product/dummy-devotional-study/','/product-category/devotional-and-heritage/','/contact/','/returns/','/cart/','/checkout/']){
     const errors=[]; const onError=e=>errors.push(String(e)); page.on('pageerror',onError);
     if(route==='/cart/') await page.goto('http://localhost:18080/?add-to-cart='+productId,{waitUntil:'domcontentloaded'});
     const response=await page.goto('http://localhost:18080'+route,{waitUntil:'load',timeout:45000});
     const item={source:'woo',width,route,status:response.status(),errors,...await measure(page)};
     const slug=route.replaceAll('/','-').replace(/^-|-$/g,'');
     item.screenshot=path.relative(root,path.join(out,`${theme}-${slug}-${width}.png`)).replaceAll('\\','/');
     await page.screenshot({path:path.join(root,item.screenshot),fullPage:true});
     result.cases.push(item);page.off('pageerror',onError);
     validateNativeStructure(item,theme,report);
     if(item.status!==200 || item.overflow>2 || item.decodeFailures.length || item.images.some(i=>i.broken) || errors.length) report.failures.push({theme,source:'woo',width,route,status:item.status,overflow:item.overflow,errors,decodeFailures:item.decodeFailures,brokenImages:item.images.filter(i=>i.broken)});
    }
   }
   await context.close();
  }));
  const context=await browser.newContext();
  const links=new Set(result.cases.filter(x=>x.source==='woo'&&x.route==='/'&&x.width===1440).flatMap(x=>[...x.footerLinks,...x.links]).map(x=>x.href).filter(x=>x.startsWith('http://localhost:18080/')&&!/[?]|wp-admin|wp-login/.test(x)));
  for(const url of links){const response=await context.request.get(url); result.links.push({url,status:response.status()}); if(response.status()>=400) report.failures.push({theme,url,status:response.status()});}
  await context.close(); report.themes.push(result);
  fs.writeFileSync(path.join(out,'report.json'),JSON.stringify(report,null,2));
  console.log(JSON.stringify({theme,cases:result.cases.length,checkedLinks:result.links.length,failures:report.failures.filter(x=>x.theme===theme).length}));
 }
 await browser.close(); report.finished=new Date().toISOString();
 fs.writeFileSync(path.join(out,'report.json'),JSON.stringify(report,null,2));
 fs.writeFileSync(path.join(__dirname,`parity-${phase}-summary.json`),JSON.stringify({phase,scope:report.scope,started:report.started,finished:report.finished,artifactDirectory:path.relative(root,out).replaceAll('\\','/'),themeCount:report.themes.length,caseCount:report.themes.reduce((n,t)=>n+t.cases.length,0),failures:report.failures,themes:report.themes.map(t=>({theme:t.theme,caseCount:t.cases.length,checkedLinks:t.links.length,home:t.cases.filter(x=>x.route==='/').map(x=>({source:x.source,width:x.width,height:x.height,header:x.header,home:x.home,hero:x.hero,footer:x.footer,footerColumns:x.footerColumns,featureCount:x.featureCount,productCards:x.productCards,setupText:x.setupText,headings:x.headings}))}))},null,2));
 console.log('Report '+out); if(report.failures.length)process.exitCode=1;
})().catch(e=>{console.error(e);process.exitCode=2});
