"""Homepage compositions built from the preview or Shopify's own product links."""


def bazaar(ui):
    main, side, lower = ui["features"]
    aisle_names = ("sacred", "play", "interior", "space")
    aisles = "".join(
        f'<li><span aria-hidden="true">{number:02}</span>{ui["shelves"][key]}</li>'
        for number, key in enumerate(aisle_names, 1)
    )
    return f"""
<section class="bz-market" data-storefront-experience="bazaar-aisles" aria-labelledby="BazaarTitle">
  <div class="bz-street">
    <div class="bz-sign">
      <p class="bz-sign-label">The Bazaar</p>
      <h1 id="BazaarTitle">{ui["heading"]}</h1>
      <p class="bz-story">{ui["copy"]}</p>
      {ui["action"]}
    </div>
    <div class="bz-gateway">{main}</div>
    <div class="bz-shopfront">
      <div class="bz-awning" aria-hidden="true"></div>
      <div class="bz-counter">{side}{lower}</div>
    </div>
  </div>
  <nav class="bz-aisles" aria-label="Shop by aisle">
    <h2>Shop by aisle</h2>
    <ol>{aisles}</ol>
  </nav>
</section>"""


def exchange(ui):
    notes = ui.get("feature_notes", [])
    lots = []
    for number, feature in enumerate(ui["features"], 1):
        note = notes[number - 1] if number <= len(notes) else ""
        lots.append(f"""
    <li class="ex-entry">
      <div class="ex-folio" aria-hidden="true"><small>Fig.</small><b>{number:02}</b></div>
      <div class="ex-object">{feature}</div>
      <div class="ex-note">{note}</div>
    </li>""")
    return f"""
<section class="ex-register" data-storefront-experience="exchange-register" aria-labelledby="ExchangeTitle">
  <header class="ex-mast">
    <p>Form &amp; Field <span aria-hidden="true">/</span> Object register</p>
    <h1 id="ExchangeTitle">{ui["heading"]}</h1>
    <div class="ex-deck"><p>{ui["copy"]}</p>{ui["action"]}</div>
  </header>
  <div class="ex-list-heading"><h2>Objects in focus</h2><span aria-hidden="true">Index / 01–03</span></div>
  <ol class="ex-list">{"".join(lots)}</ol>
  <details class="ex-guide">
    <summary>Collector’s viewing notes</summary>
    <dl><div><dt>Scale</dt><dd>Check the dimensions against the shelf or game table you have in mind.</dd></div>
    <div><dt>Profile</dt><dd>Look at the silhouette and how much space the piece needs around it.</dd></div>
    <div><dt>Shortlist</dt><dd>Use Compare on a product to view pieces side by side. Saved keeps individual favourites.</dd></div></dl>
  </details>
</section>"""


def render(slug, ui):
    return {"bazaar": bazaar, "exchange": exchange}[slug](ui)
