"""Product spotlight and activity-led storefront compositions."""


def market(ui):
    group = "MarketSpotlight-{{ section.id }}" if ui["native"] else "MarketSpotlight"
    titles = ui.get("feature_titles", ("First featured product", "Second featured product", "Third featured product"))
    controls = []
    panels = []
    for index, (title, feature) in enumerate(zip(titles, ui["features"], strict=True), 1):
        is_first = " checked" if index == 1 else ""
        controls.append(f"""<label class="market-control">
          <input type="radio" name="{group}" value="{index}"{is_first}>
          <span class="market-control-title"><span aria-hidden="true">{index:02d}</span>{title}</span>
        </label>""")
        panels.append(f'<div class="market-panel">{feature}</div>')
    shelves = ui["shelves"]
    return f"""<section class="market-stage" data-storefront-experience="product-spotlight">
  <div class="market-intro">
    <p class="market-kicker">Featured objects</p>
    <h1>{ui["heading"]}</h1>
    <p class="market-copy">{ui["copy"]}</p>
    {ui["action"]}
  </div>
  <fieldset class="market-selection">
    <legend class="sr-only">Select a featured product</legend>
    <div class="market-controls">{''.join(controls)}</div>
    <div class="market-panels">{''.join(panels)}</div>
  </fieldset>
</section>
<nav class="market-shelves" aria-label="Featured collections">{shelves["play"]}{shelves["sacred"]}{shelves["space"]}{shelves["interior"]}</nav>
<details class="market-departments">
  <summary>Browse every department</summary>
  <div class="market-department-links">{ui["categories"]}</div>
</details>"""


def blockparty(ui):
    game, devotional, collector = ui["features"]
    shelves = ui["shelves"]
    return f"""<section class="party-stage" data-storefront-experience="activity-chooser">
  <div class="party-intro">
    <h1>{ui["heading"]}</h1>
    <p>{ui["copy"]}</p>
    {ui["action"]}
  </div>
  <nav class="party-paths" aria-label="Shop by activity">
    <h2>Pick what to explore</h2>
    <div>{shelves["play"]}{shelves["space"]}{shelves["sacred"]}{shelves["interior"]}</div>
  </nav>
  <div class="party-game">{game}</div>
</section>
<section class="party-lineup" aria-label="More featured products">
  <div class="party-collector">{collector}</div>
  <div class="party-devotional">{devotional}</div>
</section>
<details class="party-departments">
  <summary>See all departments</summary>
  <div class="party-department-links">{ui["categories"]}</div>
</details>"""


def render(slug, ui):
    if slug == "market":
        return market(ui)
    if slug == "blockparty":
        return blockparty(ui)
    raise ValueError(f"Unknown play storefront: {slug}")
