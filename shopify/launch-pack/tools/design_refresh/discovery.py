"""Distinct discovery compositions for the Atlas and Switchyard storefronts."""


def render(slug, ui):
    heading, copy, action = ui['heading'], ui['copy'], ui['action']
    features = ui['features']
    categories = ui['categories']
    shelves = ui['shelves']
    if slug == 'atlas':
        return f'''<section class="atlas-index" data-storefront-experience="atlas-index" aria-label="Discover the shop">
  <div class="atlas-spine"><span>FORM &amp; FIELD</span><span>OBJECT INDEX / 01—14</span></div>
  <div class="atlas-introduction"><p class="atlas-kicker">A collection for curious spaces</p><h1>{heading}</h1><p>{copy}</p>{action}</div>
  <div class="atlas-object"><div class="atlas-object-label"><span>IN THE COLLECTION</span><span>01 / 03</span></div>{features[0]}</div>
  <nav class="atlas-contents" aria-label="Shop departments"><div class="atlas-contents-head"><span>THE INDEX</span><span>01—14</span></div><h2>Find your<br>way in.</h2><div class="atlas-links">{categories}</div></nav>
  <div class="atlas-object atlas-object-small"><div class="atlas-object-label"><span>MORE TO DISCOVER</span><span>02 / 03</span></div>{features[1]}</div>
  <div class="atlas-object atlas-object-small"><div class="atlas-object-label"><span>MORE TO DISCOVER</span><span>03 / 03</span></div>{features[2]}</div>
  <div class="atlas-paths"><span>EXPLORE BY INTEREST</span>{shelves['play']}{shelves['sacred']}{shelves['interior']}{shelves['space']}</div>
</section>'''
    if slug == 'switchyard':
        return f'''<section class="switchboard" data-storefront-experience="switchyard-switchboard" aria-label="Discover the shop">
  <div class="switchboard-heading"><div><p class="switchboard-kicker">PICK A DIRECTION <span>↗</span></p><h1>{heading}</h1><p>{copy}</p>{action}</div><div class="switchboard-stamp" aria-hidden="true">THE<br>GOOD<br>STUFF<span>↘</span></div></div>
  <div class="switchboard-body"><nav class="switchboard-directory" aria-label="All departments"><div class="switchboard-title"><h2>Where to?</h2><span>ALL DEPARTMENTS ↘</span></div><div class="switchboard-links">{categories}</div></nav>
  <div class="switchboard-products"><div class="switchboard-title"><h2>Take a look</h2><span>FEATURED OBJECTS</span></div><div class="switchboard-product-main">{features[0]}</div><div class="switchboard-product-pair">{features[1]}{features[2]}</div></div></div>
  <div class="switchboard-paths"><span>QUICK ROUTES ↗</span>{shelves['play']}{shelves['sacred']}{shelves['interior']}{shelves['space']}</div>
</section>'''
    raise ValueError(f'Unsupported discovery theme: {slug}')

