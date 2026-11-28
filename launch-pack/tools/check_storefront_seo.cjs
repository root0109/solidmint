// Verify the generated Liquid metadata and search output with deterministic Shopify-shaped data.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {Liquid} = require('liquidjs');

const pack = path.resolve(__dirname, '..');
const themes = path.join(pack, 'themes');
const manifest = JSON.parse(fs.readFileSync(path.join(themes, 'manifest.json'), 'utf8'));
const origin = 'https://solidmint.test';
const routes = {root_url:'/en-in', collections_url:'/en-in/collections', all_products_collection_url:'/en-in/collections/all'};
const shop = {name:'Solidmint', url:origin};
const settings = {brand_name:'Solidmint', company_name:'Zaprit Technologies', use_solidmint_mark:true};

const structured = markup => [...markup.matchAll(/<script type="application\/ld\+json">\s*([\s\S]*?)<\/script>/g)].map(match => JSON.parse(match[1]));
const isNoindex = head => head.includes('<meta name="robots" content="noindex">');

function engineFor(dir, globals) {
  const translations = JSON.parse(fs.readFileSync(path.join(dir, 'locales/en.default.json'), 'utf8'));
  const engine = new Liquid({partials:path.join(dir, 'snippets'), extname:'.liquid', strictFilters:true, globals});
  engine.registerFilter('asset_url', asset => '/assets/' + asset);
  engine.registerFilter('stylesheet_tag', asset => `<link rel="stylesheet" href="${asset}">`);
  engine.registerFilter('image_url', image => image.src);
  engine.registerFilter('image_tag', image => `<img src="${image}" alt="">`);
  engine.registerFilter('money', amount => '₹' + amount / 100);
  engine.registerFilter('t', (key, ...pairs) => {
    const entry = key.split('.').reduce((node, part) => node[part], translations);
    const tokens = Object.fromEntries(pairs);
    const text = typeof entry === 'string' ? entry : entry[tokens.count === 1 ? 'one' : 'other'];
    return text.replace(/\{\{\s*(\w+)\s*\}\}/g, (_, name) => tokens[name]);
  });
  return engine;
}

async function run() {
  const results = [];
  for (const {slug} of manifest.themes) {
    const dir = path.join(themes, 'source', slug);
    const globals = {routes, shop, settings, request:{origin}};
    const liquid = engineFor(dir, globals);
    const source = file => fs.readFileSync(path.join(dir, file), 'utf8');
    const head = async (pageType, options = {}) => liquid.parseAndRender(source('snippets/head.liquid'), {
      request:{page_type:pageType, origin}, page_title:'Sample page', current_page:1, page_description:'Description for Solidmint',
      canonical_url:origin + '/en-in/' + pageType, ...options,
    });
    const home = await head('index');
    assert.deepEqual(structured(home)[0]['@graph'], [
      {'@type':'WebSite', name:'Solidmint', url:origin},
      {'@type':'OnlineStore', name:'Solidmint', url:origin, legalName:'Zaprit Technologies', logo:'/assets/solidmint-mark.svg'},
    ]);
    assert.match(home, /<title>Sample page · Solidmint<\/title>/);
    const page2Url = origin + '/en-in/collections/home?page=2';
    const collection = {all_products_count:20, default_sort_by:'manual', sort_by:'manual', filters:[]};
    const page2 = await head('collection', {collection, current_page:2, canonical_url:page2Url});
    assert.ok(page2.includes(`rel="canonical" href="${page2Url}"`));
    assert.ok(!isNoindex(page2));
    assert.ok(isNoindex(await head('collection', {collection:{...collection, all_products_count:0}})));
    assert.ok(isNoindex(await head('collection', {collection:{...collection, filters:[{active_values:['Blue']}]}})));
    assert.ok(isNoindex(await head('collection', {collection:{...collection, filters:[{active_values:[], min_value:{value:0}}]}})));
    assert.ok(isNoindex(await head('collection', {collection:{...collection, sort_by:'price-ascending'}})));
    for (const type of ['search','cart','404','password']) assert.ok(isNoindex(await head(type)));
    for (const type of ['product','article']) {
      const rendered = await head(type, {page_image:{src:'//cdn.shopify.com/product.jpg', alt:'Side view of a chess piece'}});
      assert.ok(!isNoindex(rendered));
      assert.ok(rendered.includes(`property="og:type" content="${type}"`));
      assert.match(rendered, /twitter:card" content="summary_large_image/);
      assert.match(rendered, /og:image" content="https:\/\/cdn\.shopify\.com\/product\.jpg/);
      assert.match(rendered, /og:image:alt" content="Side view of a chess piece/);
    }
    const trail = await liquid.parseAndRender(source('snippets/store-breadcrumbs.liquid'), {parent_path:'/en-in/collections/games', parent_title:'Games', current_title:'Chess'});
    const breadcrumb = structured(trail)[0];
    assert.equal(breadcrumb['@type'], 'BreadcrumbList');
    assert.deepEqual(breadcrumb.itemListElement.map(crumb => [crumb.position, crumb.name, crumb.item]), [
      [1,'Home',origin + '/en-in'], [2,'Games',origin + '/en-in/collections/games'], [3,'Chess',undefined],
    ]);
    assert.match(trail, /aria-current="page">Chess/);
    const suggestions = await liquid.parseAndRender(source('sections/predictive-search.liquid').replace(/{% schema %}[\s\S]*?{% endschema %}/g, ''), {
      predictive_search:{performed:true, resources:{products:[{title:'Chess', url:'/products/chess', available:true, price_min:250000,
        featured_media:{preview_image:{src:'//cdn.shopify.com/chess.jpg'}}}],
        collections:[{title:'Games', url:'/collections/games'}], pages:[{title:'Product Care', url:'/pages/product-care'}],
        articles:[{title:'Care instructions', url:'/blogs/news/care'}], queries:[{text:'chess set', url:'/search?q=chess'}]}},
    });
    assert.equal((suggestions.match(/role="option"/g) || []).length, 5);
    assert.match(suggestions, /5 suggestions available/);
    assert.match(suggestions, /href="\/pages\/product-care"/);
    assert.doesNotMatch(source('snippets/store-search.liquid'), /name="type" value="product"/);
    assert.match(source('snippets/card.liquid'), /featured_media\.alt[\s\S]+alt: card_alt/);
    assert.match(source('sections/main-product.liquid'), /product \| structured_data/);
    assert.ok(!fs.existsSync(path.join(dir,'templates/robots.txt.liquid')));
    results.push({theme:slug, metadata:true, breadcrumbs:true, mixedSuggestions:true, shopifyRobots:true});
  }
  fs.writeFileSync(path.join(pack, 'validation/marketplaces/storefront-seo-checks.json'), JSON.stringify({release:manifest.theme_version,
    fixtureRenderer:'LiquidJS', shopifyRuntime:false, themes:results}, null, 2));
  console.log(`${results.length} SEO and mixed-search theme fixtures passed`);
}

run().catch(error => { console.error(error); process.exitCode = 1; });
