const fs=require('fs'),path=require('path');
const phase=process.argv[2]||'final';
const root=path.resolve(__dirname,'../..');
const source=path.join(root,'woo/.runtime/parity',phase,'report.json');
const report=JSON.parse(fs.readFileSync(source,'utf8'));
const output={phase,scope:report.scope,generated:new Date().toISOString(),rawReport:path.relative(root,source).replaceAll('\\','/'),themeCount:report.themes.length,caseCount:report.themes.reduce((n,t)=>n+t.cases.length,0),failureCount:report.failures.length,failures:report.failures,themes:report.themes.map(theme=>({theme:theme.theme,returnsPage:theme.returnsPage,routesChecked:[...new Set(theme.cases.filter(c=>c.source==='woo').map(c=>c.route))],linksChecked:theme.links.length,views:[390,768,1440].map(width=>{
 const a=theme.cases.find(c=>c.source==='archive'&&c.width===width&&c.route==='/');
 const w=theme.cases.find(c=>c.source==='woo'&&c.width===width&&c.route==='/');
 return {width,archive:{wrapperHeight:a.header.y,contentWidth:a.home.width,headerHeight:a.header.height,heroHeight:a.hero?.height,footerBackground:a.footer.background,footerHeight:a.footer.height},woo:{contentWidth:w.home.width,headerHeight:w.header.height,heroHeight:w.hero?.height,footerBackground:w.footer.background,footerHeight:w.footer.height,overflow:w.overflow,setupText:w.setupText,shelves:w.structure?.shelves,returnsLinks:w.structure?.returnsLinks,toolbar:w.structure?.toolbar},delta:{contentWidth:w.home.width-a.home.width,headerHeight:w.header.height-a.header.height,heroHeight:(w.hero?.height||0)-(a.hero?.height||0)}};
 })})),limitations:['Archived previews are offline HTML research fixtures with 37 demonstration product cards; Woo uses 10 real published local QA products with dummy geometric media. Total page height, text wrapping and hero image areas are content-dependent.','Archive preview wrapper is measured separately and intentionally absent on native Woo.','HTTP, overflow, image and JavaScript checks are automated. Screenshots support visual assessment; no pixel-perfect equivalence or production-readiness conclusion.']};
fs.writeFileSync(path.join(__dirname,`parity-${phase}-summary.json`),JSON.stringify(output,null,2));
console.log(JSON.stringify({phase,themes:output.themeCount,cases:output.caseCount,failures:output.failureCount}));
