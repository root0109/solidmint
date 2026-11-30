// Native section layout checks with Shopify-shaped fixtures; this is not a Shopify runtime.
const assert = require('node:assert/strict');
const fs=require('fs'), path=require('path');
const {Liquid}=require('liquidjs');
const {decodeFixtureImages, launchBrowser}=require('./qa_browser.cjs');
const engineName=process.env.RESPONSIVE_ENGINE||'chromium';
if(!['chromium','webkit','firefox'].includes(engineName)) throw Error('Unknown engine: '+engineName);
const pack=path.resolve(__dirname,'..'), source=path.join(pack,'themes/source');
const slugs=JSON.parse(fs.readFileSync(path.join(pack,'themes/manifest.json'))).themes.map(x=>x.slug);
const sections=['main-cart','main-product','main-collection','main-search','main-list-collections','main-page','main-contact','main-404','main-password','main-blog','main-article','main-site-map','index','gift-card','policy-wrapper'];
const widths=[[320,568],[390,844],[768,1024],[820,1180],[1024,1366],[568,320],[844,390],[1024,768],[1180,820],[1366,1024]];
function preprocess(sourceText) {
  // LiquidJS does not implement Shopify-specific block tags. Preserve their contents.
  return sourceText
    .replace(/{%\s*(schema|javascript|stylesheet)\s*%}[\s\S]*?{%\s*end\1\s*%}/g, '')
    .replace(/{%\s*paginate\s+[^%]*%}/g, '')
    .replace(/{%\s*endpaginate\s*%}/g, '')
    .replace(/{%\s*form\s+([^%]*)%}/g, (_, args) => {
      const formClass = args.match(/class:\s*'([^']+)'/);
      return '<form' + (formClass ? ' class="' + formClass[1] + '"' : '') + '>';
    })
    .replace(/{%\s*endform\s*%}/g, '</form>')
    .replace(/{%\s*render\s+block\s*%}/g, '');
}
const image={id:1,src:'https://fixture.test/image.svg',alt:'Sample',media_type:'image'};image.preview_image=image;
const variant={id:1,title:'Blue / Large',available:true,price:125000,compare_at_price:150000,quantity_rule:{min:1,increment:1},metafields:{custom:{}},featured_media:image};
const product={id:1,object_type:'product','gift_card?':false,requires_selling_plan:false,title:'Detailed multicolour sample product for a modern home',url:'/products/sample',type:'Decor',available:true,price:125000,featured_image:image,featured_media:image,media:[image],selected_or_first_available_variant:variant,variants:[variant],has_only_default_variant:true,metafields:{custom:{},reviews:{}},description:'<p>A sample description for checking layout.</p>',selling_plan_groups:[]};
const filters=[{label:'Colour',type:'list',active_values:[],values:Array.from({length:12},(_,i)=>({label:'Colour '+i,count:2,param_name:'filter.color',value:String(i)}))},{label:'Price',type:'price_range',active_values:[],range_max:300000,min_value:{param_name:'min'},max_value:{param_name:'max'}}];
const coll={featured_image:image,title:'Colourful products for every room',url:'/collections/all',products:[product,{...product,id:2,has_only_default_variant:false},product],products_count:3,filters,sort_options:[{name:'Featured',value:'featured'}],default_sort_by:'featured'};
const cart={item_count:1,items:[{image,product,title:product.title,url:product.url,variant,quantity:2,final_line_price:250000,original_line_price:250000,properties:{Personalization:'Averylongunbrokenpersonalizationvaluewithlettersandnumbers1234567890'},discount_allocations:[]}],total_price:250000,checkout_charge_amount:250000,currency:{iso_code:'INR'},requires_shipping:true};
const routes={all_products_collection_url:'/collections/all',collections_url:'/collections',account_url:'/account',cart_url:'/cart',search_url:'/search',root_url:'/'};
const page={title:'About Solidmint',content:'<p>We create products for homes and businesses.</p>',url:'/pages/about'};
const globals={routes,product,collection:coll,collections:[coll],cart,page,shop:{name:'Solidmint',customer_accounts_enabled:true,policies:[]},request:{path:'/collections/all',locale:{iso_code:'en'}},section:{id:'fixture',blocks:[],settings:{show_notes:true}},search:{performed:true,terms:'sample',types:['product'],results:[product,{...product,id:2,has_only_default_variant:false},{object_type:'page',title:'How to care for your purchase',url:'/pages/care',content:'<p>Helpful guidance on care and cleaning.</p>'}],results_count:3,filters,sort_options:coll.sort_options},blog:{title:'Stories',articles:Array.from({length:3},(_,i)=>({title:'Caring for a hand-finished devotional piece through the festival season '+i,url:'/blogs/news/story-'+i,image,published_at:'2026-11-0'+(i+1),excerpt_or_content:'<p>How to dust, place and display a finished piece so it keeps its colour for years.</p>'}))},article:{title:'A story',content:'<p>Story text</p>',comments:[]},paginate:{pages:1},settings:{},pages:{},all_products:{'courtyard-campus-architectural-model':product,'celestial-survey-chess-set':product,'torana-ganesha-sculpture':product},gift_card:{balance:100000,initial_value:100000,enabled:true,code:'ABCD-EFGH-IJKL-MNOP',message:'A thoughtful gift'}};
async function render(slug, name, sectionSettings = {}) {
  const dir = path.join(source, slug);
  const locale = JSON.parse(fs.readFileSync(path.join(dir, 'locales/en.default.json')));
  const reader = file => preprocess(fs.readFileSync(file, 'utf8'));
  const fileSystem = {
    exists: async file => fs.existsSync(file), existsSync: fs.existsSync,
    readFile: async file => reader(file), readFileSync: reader,
    resolve: (dir, file, ext) => path.resolve(dir, file.endsWith(ext) ? file : file + ext),
    sep: path.sep, dirname: path.dirname,
  };
  const engine = new Liquid({
    partials: path.join(dir, 'snippets'), extname: '.liquid', fs: fileSystem,
    globals: {...globals, section: {...globals.section, settings: {...globals.section.settings, ...sectionSettings}}},
    strictFilters: false,
  });
  engine.registerFilter('t', (key, ...args) => {
    const variables = Object.fromEntries(args);
    const entry = key.split('.').reduce((obj, part) => obj?.[part], locale);
    const translation = typeof entry === 'string' ? entry : entry?.[variables.count === 1 ? 'one' : 'other'] || key;
    return translation.replace(/{{\s*(\w+)\s*}}/g, (token, name) => variables[name] ?? token);
  });
  engine.registerFilter('money', value => '₹' + (Number(value || 0) / 100).toLocaleString('en-IN'));
  engine.registerFilter('money_with_currency', value => '₹' + (Number(value || 0) / 100).toLocaleString('en-IN') + ' INR');
  engine.registerFilter('image_url', () => '/image.svg');
  engine.registerFilter('image_tag', () => '<img src="/image.svg" alt="Sample product">');
  engine.registerFilter('placeholder_svg_tag', () => '<svg viewBox="0 0 100 100" aria-hidden="true"></svg>');
  engine.registerFilter('metafield_tag', value => String(value || ''));
  const target = name === 'gift-card'
    ? path.join(dir, 'templates/gift_card.liquid')
    : path.join(dir, 'sections', name + '.liquid');
  return engine.parseAndRender(reader(target).replace(/{%\s*layout\s+none\s*%}/g, ''));
}

const longTitle = 'PersonalisedArchitecturalModelsForCorporateEventsAndCollectibleDisplays';
const primaryMenu = {links: [
  {title: 'Collections & gifting', url: '#', links: [
    {title: 'Gift collections', url: '#', links: [
      {title: 'Festive gifts', url: '/collections/festive-gifts', current: true},
      {title: longTitle, url: '/collections/architectural-models'},
      {title: 'Unused leaf', url: '#'},
    ]},
  ]},
  {title: longTitle, url: '/collections/new', links: [
    {title: 'New arrivals', url: '/collections/new-arrivals'},
  ]},
  {title: 'Customer help', url: '/pages/help?topic=orders&source=menu'},
  {title: 'Unused item', url: '#'},
]};

async function checkNavigation(browser, slug, css, browserSettings) {
  const page = await browser.newPage(browserSettings);
  page.setDefaultTimeout(5000);
  const {width} = browserSettings.viewport;
  try {
    const header = await render(slug, 'site-header', {main_menu: primaryMenu});
    await page.setContent(`<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><style>${css}</style><body class="shop-theme-${slug}">${header}<main style="padding-block:12rem"><button type="button">Outside navigation</button></main></body>`);
    const enhanced = browserSettings.javaScriptEnabled !== false;
    if (enhanced) {
      await page.addScriptTag({path: path.join(source, slug, 'assets/theme.js')});
    }
    const nav = page.getByRole('navigation', {name: 'Shop', exact: true});
    const menus = nav.locator('[data-shop-mega]');
    const firstToggle = menus.nth(0).locator('summary');
    const secondToggle = menus.nth(1).locator('summary');
    const departments = nav.locator('.shop-departments');
    const festiveGifts = nav.getByRole('link', {name: 'Festive gifts', exact: true});
    const outside = page.getByRole('button', {name: 'Outside navigation'});
    const toggle = control => browserSettings.hasTouch ? control.tap() : control.press('Enter');

    assert.equal(await menus.count(), 2);
    assert.equal(await firstToggle.textContent(), 'Collections & gifting');
    const helpLink = nav.getByRole('link', {name: 'Customer help'});
    assert.equal(await helpLink.getAttribute('href'), '/pages/help?topic=orders&source=menu');
    assert.equal(await nav.locator('a[href="#"], a[href=""]').count(), 0);
    assert.equal(await festiveGifts.count(), 0, 'A closed panel should hide links from accessibility navigation');
    await toggle(firstToggle);
    await festiveGifts.waitFor({state: 'visible'});
    assert.equal(await festiveGifts.getAttribute('aria-current'), 'page');
    assert.equal(await festiveGifts.getAttribute('href'), '/collections/festive-gifts');
    assert.equal(await menus.nth(0).locator('span.shop-mega__heading').textContent(), 'Gift collections');
    const dimensions = await nav.evaluate(node => {
      const panel = node.querySelector('[data-shop-mega][open] .shop-mega__panel');
      const rect = panel.getBoundingClientRect();
      return {documentWidth: document.documentElement.scrollWidth, panelWidth: panel.clientWidth,
        panelScrollWidth: panel.scrollWidth, left: rect.left, right: rect.right};
    });
    assert.ok(dimensions.documentWidth <= width + 1 && dimensions.left >= -1 && dimensions.right <= width + 1 &&
      dimensions.panelScrollWidth <= dimensions.panelWidth + 1, `Menu overflows at ${width}px ${JSON.stringify(dimensions)}`);

    if (!browserSettings.hasTouch) {
      await firstToggle.press('Tab');
      assert.ok(await festiveGifts.evaluate(link => document.activeElement === link), 'Keyboard traversal should reach the first destination');
      await festiveGifts.press('Escape');
      await menus.nth(0).locator('.shop-mega__panel').waitFor({state: 'hidden'});
      assert.ok(await firstToggle.evaluate(summary => document.activeElement === summary), 'Escape should restore focus');
      await toggle(firstToggle);
      await helpLink.press('Escape');
      await menus.nth(0).locator('.shop-mega__panel').waitFor({state: 'hidden'});
      await toggle(firstToggle);
      await outside.focus();
      await menus.nth(0).locator('.shop-mega__panel').waitFor({state: 'hidden'});
    }
    await toggle(departments.locator('summary'));
    await nav.locator('.shop-departments[open]').waitFor();
    await toggle(secondToggle);
    await nav.getByRole('link', {name: `View ${longTitle}`, exact: true}).waitFor();
    assert.equal(await nav.getByRole('link', {name: `View ${longTitle}`, exact: true}).getAttribute('href'), '/collections/new');
    assert.equal(await nav.locator('details[open]').count(), 1, 'Only one navigation panel should remain open');
    if (enhanced) {
      if (browserSettings.hasTouch) await outside.tap();
      else await outside.click();
      await menus.nth(1).locator('.shop-mega__panel').waitFor({state: 'hidden'});
    }
    return {slug, width, touch: Boolean(browserSettings.hasTouch), javaScript: enhanced};
  } finally {
    await page.close();
  }
}

(async () => {
  const navigationOnly = process.argv.includes('--navigation-only');
  const navigationScenarios = [
    {viewport: {width: 1024, height: 768}},
    {viewport: {width: 320, height: 568}},
    {viewport: {width: 320, height: 568}, hasTouch: true, isMobile: true},
    {viewport: {width: 320, height: 568}, hasTouch: true, isMobile: true, javaScriptEnabled: false},
  ];
  const report = {
    renderer: 'LiquidJS with Shopify-shaped fixtures and ' + engineName +
      '; navigation checks run the generated theme.js; policy wrapper uses representative fixture HTML',
    sections, widths, results: [], renderErrors: [], navigation: [], navigationErrors: [],
  };
  const browser = await launchBrowser(engineName);
  try {
    for (const slug of slugs) {
      const css = ['base.css', 'marketplace.css', 'shop-commerce.css', 'design.css']
        .map(f => fs.readFileSync(path.join(source, slug, 'assets', f), 'utf8')).join('\n');
      for (const scenario of navigationScenarios) {
        try {
          report.navigation.push(await checkNavigation(browser, slug, css, scenario));
        } catch (error) {
          report.navigationErrors.push({slug, ...scenario, error: String(error)});
        }
      }
      if (navigationOnly) continue;
      let header;
      try {
        header = await render(slug, 'site-header');
      } catch (error) {
        report.renderErrors.push({slug, section: 'site-header', error: String(error)});
        continue;
      }
      header = header.replace('<shopify-account menu="customer-account-main-menu"></shopify-account>',
        '<shopify-account aria-label="Account" style="min-width:44px;min-height:44px">Account</shopify-account>');
      for (const section of sections) {
        let body;
        try {
          if (section === 'index') {
            const index = JSON.parse(fs.readFileSync(path.join(source, slug, 'templates/index.json')));
            body = '';
            for (const id of index.order) {
              const spec = index.sections[id];
              const raw = fs.readFileSync(path.join(source, slug, 'sections', spec.type + '.liquid'), 'utf8');
              const match = raw.match(/{%\s*schema\s*%}([\s\S]*?){%\s*endschema\s*%}/);
              const schema = match ? JSON.parse(match[1]) : {};
              const defaults = Object.fromEntries((schema.settings || [])
                .filter(x => x.id && x.default !== undefined).map(x => [x.id, x.default]));
              body += await render(slug, spec.type, {
                ...defaults, ...spec.settings, product1: product, product2: product, product3: product,
              });
            }
          } else if (section === 'policy-wrapper') {
            body = '<div class="shopify-policy__container"><div class="shopify-policy__title"><h1>Privacy policy</h1></div><div class="shopify-policy__body richtext"><p>A sample policy with realistic text for layout checks.</p></div></div>';
          } else {
            body = await render(slug, section);
          }
        } catch (error) {
          report.renderErrors.push({slug, section, error: String(error)});
          continue;
        }
        const page = await browser.newPage();
        await page.route('https://fixture.test/**', route => route.fulfill({
          contentType: 'image/svg+xml',
          body: '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 500 400"><rect width="500" height="400" fill="#ddd"/></svg>',
        }));
        const markup = section === 'gift-card'
          ? body.replace('<head>', '<head><base href="https://fixture.test/"><style>' + css + '</style>')
          : '<!doctype html><base href="https://fixture.test/"><meta name="viewport" content="width=device-width,initial-scale=1"><style>' + css + '</style><body class="shop-theme-' + slug + '">' + header + '<main>' + body + '</main></body>';
        await page.setContent(markup);
        for (const [width, height] of widths) {
          await page.setViewportSize({width, height});
          const images = await decodeFixtureImages(page);
          const result = await page.evaluate(() => {
            const offenders = [...document.querySelectorAll('body *')].filter(element => {
              const rect = element.getBoundingClientRect(), style = getComputedStyle(element);
              if (!rect.width || style.position === 'fixed' || style.visibility === 'hidden' ||
                  (rect.right <= innerWidth + 1 && rect.left >= -1)) return false;
              for (let parent = element.parentElement; parent && parent !== document.body; parent = parent.parentElement) {
                if (/auto|scroll|hidden|clip/.test(getComputedStyle(parent).overflowX)) return false;
              }
              return true;
            }).slice(0, 8).map(element => ({
              tag: element.tagName, cls: typeof element.className === 'string' ? element.className : 'svg',
              text: (element.innerText || '').slice(0, 60), right: Math.round(element.getBoundingClientRect().right),
            }));
            // Card copy squeezed beside an image is unreadable even without page overflow.
            const squeezed = [...document.querySelectorAll('main .product-grid .shop-tile-copy')]
              .map(element => Math.round(element.getBoundingClientRect().width))
              .filter(width => width > 0 && width < 96);
            return {
              scrollWidth: document.documentElement.scrollWidth, bodyWidth: document.body.scrollWidth,
              offenders, squeezed,
            };
          });
          report.results.push({slug, section, width, height, ...result, images});
        }
        await page.close();
      }
      console.log('checked ' + slug);
    }
  } finally {
    await browser.close();
  }
  if (navigationOnly) {
    console.log(JSON.stringify({engineName, navigationTested: report.navigation.length, navigationErrors: report.navigationErrors}, null, 2));
    if (report.navigationErrors.length) process.exitCode = 1;
  } else {
    const out = path.join(pack, 'validation/marketplaces/native-responsive-checks' +
      (engineName === 'chromium' ? '' : '-' + engineName) + '.json');
    fs.mkdirSync(path.dirname(out), {recursive: true});
    const overflow = report.results.filter(r => r.scrollWidth > r.width + 1 || r.bodyWidth > r.width + 1);
    const imageSections = ['main-cart', 'main-product', 'main-collection', 'main-search', 'main-list-collections', 'index'];
    const missingImages = report.results.filter(r => imageSections.includes(r.section) && r.images.length === 0)
      .map(({slug, section, width, height}) => ({slug, section, width, height}));
    const unloaded = report.results.filter(r => r.images.some(i => !i.loaded))
      .map(({slug, section, width, height, images}) => ({slug, section, width, height, images: images.filter(i => !i.loaded)}));
    const squeezed = report.results.filter(r => r.squeezed.length)
      .map(({slug, section, width, height, squeezed}) => ({slug, section, width, height, squeezed}));
    report.failures = {missingImages, unloaded, overflow, squeezed};
    fs.writeFileSync(out, JSON.stringify(report, null, 2));
    console.log(JSON.stringify({tested: report.results.length, renderErrors: report.renderErrors, navigationTested: report.navigation.length, navigationErrors: report.navigationErrors, missingImages, unloaded, overflow, squeezed}, null, 2));
    if (report.renderErrors.length || overflow.length || missingImages.length || unloaded.length || squeezed.length ||
        report.navigationErrors.length || report.navigation.length !== slugs.length * navigationScenarios.length ||
        report.results.length !== slugs.length * sections.length * widths.length) process.exitCode = 1;
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
