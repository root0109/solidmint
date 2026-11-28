// Render the actual footer navigation snippets with local shop fixtures.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {Liquid} = require('liquidjs');
const root = path.resolve(__dirname, '..');
const themes = JSON.parse(fs.readFileSync(path.join(root, 'themes/manifest.json'), 'utf8')).themes;
const routes = {all_products_collection_url:'/en-in/collections/all', collections_url:'/en-in/collections', account_url:'/en-in/account'};
const page = (handle, title, published_at = '2020-01-01T00:00:00Z') => ({url:'/en-in/pages/' + handle, title, published_at});
const policy = (handle, title, body) => ({url:'/en-in/policies/' + handle, title, body});

async function render(theme, globals, args) {
  const dir = path.join(root, 'themes/source', theme.slug);
  const translations = JSON.parse(fs.readFileSync(path.join(dir, 'locales/en.default.json'), 'utf8'));
  const engine = new Liquid({partials:path.join(dir, 'snippets'), extname:'.liquid', strictFilters:true, globals:{
    routes, request:{path:'/en-in/pages/contact'}, ...globals,
  }});
  engine.registerFilter('t', key => key.split('.').reduce((object, part) => object[part], translations));
  return await engine.parseAndRender("{% render 'site-link-columns', show_policies: show_policies, show_site_map: show_site_map, extra_menu: extra_menu %}", args);
}

async function run() {
  const records = [];
  for (const theme of themes) {
    const empty = await render(theme, {pages:{}, collections:{}, shop:{policies:[]}}, {show_policies:true, show_site_map:true});
    assert.match(empty, /href="\/en-in\/collections\/all"/);
    assert.doesNotMatch(empty, /Customer care|Company|Store policies|\/pages\/|\/policies\/|\/account/);
    const globals = {
      pages:{contact:page('contact','Contact & support'), help:page('help','Help',null),
        'track-order':page('track-order','Tracking','2099-01-01T00:00:00Z'), 'site-map':page('site-map','Site Map')},
      collections:{'games-and-collectibles':{url:'/en-in/collections/games-and-collectibles',title:'Games & collectibles'}},
      shop:{customer_accounts_enabled:true, policies:[policy('privacy-policy','Privacy policy','<p>Published</p>'), policy('refund-policy','Refund policy','')]},
    };
    const configured = await render(theme, globals, {show_policies:true, show_site_map:true, extra_menu:{links:[
      {title:'Grouping',url:'#',links:[{title:'Privacy choices',url:'/en-in/pages/privacy-choices',
        links:[{title:'Data choices',url:'/en-in/pages/data-choices'}]}]},
    ]}});
    assert.match(configured, /href="\/en-in\/pages\/contact" aria-current="page">Contact &amp; support/);
    assert.match(configured, /href="\/en-in\/account"/);
    assert.match(configured, /href="\/en-in\/pages\/site-map"/);
    assert.match(configured, /href="\/en-in\/policies\/privacy-policy"/);
    assert.match(configured, /href="\/en-in\/collections\/games-and-collectibles"/);
    assert.match(configured, /href="\/en-in\/pages\/privacy-choices"/);
    assert.match(configured, /href="\/en-in\/pages\/data-choices"/);
    assert.doesNotMatch(configured, /href="#"|\/pages\/(help|track-order)|\/policies\/refund-policy/);
    const directory = await render(theme, globals, {show_policies:true, show_site_map:false});
    assert.match(directory, /\/policies\/privacy-policy/);
    assert.doesNotMatch(directory, /\/pages\/site-map/);
    records.push({theme:theme.slug, unconfigured:true, configured:true, directory:true});
  }
  const report = {renderer:'LiquidJS with Shopify fixture objects', shopifyRuntime:false, themes:records};
  fs.writeFileSync(path.join(root, 'validation/marketplaces/footer-liquid-checks.json'), JSON.stringify(report, null, 2));
  console.log(`${records.length * 3} footer snippet fixture checks passed`);
}

run().catch(error => { console.error(error); process.exitCode = 1; });
