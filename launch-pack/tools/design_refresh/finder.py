"""Gridline's product finder and Gather's occasion-led shop."""


def render(slug, ui):
    first, second, third = ui["features"]
    shelves = ui["shelves"]
    if slug == "gridline":
        return f"""<section class="finder-front" data-storefront-experience="specification-finder">
  <div class="finder-command">
    <h1>{ui["heading"]}</h1>
    <p>{ui["copy"]}</p>
    <a class="finder-search-button" href="#ShopSearch" data-shop-focus-search>Find a product</a>
    <nav class="finder-scopes" aria-label="Popular departments">{shelves["play"]}{shelves["sacred"]}{shelves["interior"]}{shelves["space"]}</nav>
  </div>
  <div class="finder-display">
    <div class="finder-primary">{first}</div>
    <div class="finder-secondary">{second}{third}</div>
  </div>
</section>"""
    return f"""<section class="gather-front" data-storefront-experience="gift-occasion-finder">
  <div class="gather-cover">{first}</div>
  <div class="gather-note">
    <h1>{ui["heading"]}</h1>
    <p>{ui["copy"]}</p>
    <div class="gather-choices"><details open>
      <summary>For a new home</summary><div>{shelves["sacred"]}{shelves["interior"]}</div>
    </details><details>
      <summary>For a host or a colleague</summary><div>{shelves["play"]}{shelves["space"]}</div>
    </details></div>
  </div>
  <div class="gather-margins">{second}{third}</div>
</section>"""
