"""Author Shopify home sections from the storefront compositions."""

from html import escape
from pathlib import Path
import json
import re
import shutil
from zipfile import ZIP_DEFLATED, ZipFile

from marketplace_brand import COMPANY, NAME, RELEASE, liquid_icons, theme_zip
from marketplace_designs import COLLECTION_HANDLES, DESIGNS, SHELVES, lead
from marketplace_preview import DIALOG, write
from retail_data import DEPARTMENTS
from theme_zip_format import write_member

TOOLS = Path(__file__).resolve().parent
PACK = TOOLS.parent
THEMES = PACK / "themes"
TEMPLATES = {
    "product": "main-product", "collection": "main-collection", "list-collections": "main-list-collections",
    "cart": "main-cart", "search": "main-search", "page": "main-page", "page.contact": "main-contact", "page.site-map": "main-site-map",
    "404": "main-404", "password": "main-password", "blog": "main-blog", "article": "main-article",
}


SOCIAL_NETWORKS = (("instagram", "Instagram"), ("facebook", "Facebook"), ("youtube", "YouTube"),
                   ("pinterest", "Pinterest"), ("x", "X"), ("linkedin", "LinkedIn"))


def dump(path, data):
    write(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def section(path, markup, schema):
    write(path, markup.strip() + '\n{% schema %}\n' + json.dumps(schema, indent=2, ensure_ascii=False) + '\n{% endschema %}\n')


def field(kind, key, name, default=None, **attrs):
    result = dict(type=kind, id=key, label=name, **attrs)
    if default is not None:
        result["default"] = default
    return result


def luminance(hex_colour):
    digits = hex_colour.lstrip("#")
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    channels = [int(digits[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = (c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(first, second):
    high, low = sorted((luminance(first), luminance(second)), reverse=True)
    return (high + 0.05) / (low + 0.05)


def on_colour(background):
    """Readable text for a filled control: white unless it fails WCAG AA."""
    return "#fff" if contrast("#ffffff", background) >= 4.5 else "#111"


def style(slug, spec):
    bg, ink, action, highlight, header = spec["colors"]
    art_direction = (TOOLS / "design_refresh" / (slug + ".css")).read_text(encoding="utf-8")
    return (f'.shop-theme-{slug}{{--shop-bg:{bg};--shop-ink:{ink};--shop-action:{action};'
            f'--shop-highlight:{highlight};--shop-header:{header};--accent:{action};--on-accent:{on_colour(action)}}}\n'
            f'.shop-theme-{slug} .site-footer{{background:{header};color:white}}\n'
            f'.shop-theme-{slug} .site-footer a{{color:white}}\n' + art_direction)


HEADER = """
<header class="shop-head">
  <div class="shop-width shop-head-core">
    {% render 'brand' %}
    {% render 'store-search', search_id: 'ShopSearch' %}
    <nav class="shop-head-actions" aria-label="Shopping tools">
      <button type="button" class="shop-tool" data-shop-open="saved">{% render 'shop-icon', name: 'saved' %}<span class="shop-tool-label">Saved</span></button>
      <button type="button" class="shop-tool" data-shop-open="compare">{% render 'shop-icon', name: 'compare' %}<span class="shop-tool-label">Compare</span></button>
      {% if shop.customer_accounts_enabled %}
        <shopify-account menu="{{ section.settings.customer_account_menu.handle | default: 'customer-account-main-menu' | escape }}"></shopify-account>
        <noscript><a class="shop-tool" href="{{ routes.account_url }}">{% render 'shop-icon', name: 'account' %}<span class="shop-tool-label">Account</span></a></noscript>
      {% endif %}
      <a class="shop-tool" href="{{ routes.cart_url }}" data-cart-drawer-open>{% render 'shop-icon', name: 'bag' %}<span class="shop-tool-label">Bag</span> <span class="shop-bag-count">{{ cart.item_count }}</span></a>
    </nav>
  </div>
  <nav class="shop-nav" aria-label="Shop"><div class="shop-width">
    <details class="shop-departments" name="shop-navigation-{{ section.id }}" data-close-on-escape>
      <summary>Departments</summary>
      <ul>{% render 'shop-department-links', entries: section.blocks %}</ul>
    </details>
    {%- if section.settings.main_menu != blank -%}
      {%- for link in section.settings.main_menu.links -%}
        {%- if link.links.size > 0 -%}
          {%- assign menu_title = link.title | escape -%}
          <details class="shop-mega" name="shop-navigation-{{ section.id }}" data-shop-mega data-close-on-escape>
            <summary>{{ menu_title }}</summary>
            <div class="shop-mega__panel">
              {%- if link.url != blank and link.url != '#' -%}
                <a class="shop-mega__all" href="{{ link.url | escape }}" tabindex="0"{% if link.current %} aria-current="page"{% endif %}>{{ 'navigation.view_menu' | t: title: menu_title }}</a>
              {%- endif -%}
              <div class="shop-mega__columns">
                {%- for child in link.links -%}
                  <div class="shop-mega__column">
                    {%- if child.url != blank and child.url != '#' -%}
                      <a class="shop-mega__heading" href="{{ child.url | escape }}" tabindex="0"{% if child.current %} aria-current="page"{% endif %}>{{ child.title | escape }}</a>
                    {%- else -%}
                      <span class="shop-mega__heading">{{ child.title | escape }}</span>
                    {%- endif -%}
                    {%- if child.links.size > 0 -%}
                      <ul>
                        {%- for grandchild in child.links -%}
                          {%- if grandchild.url != blank and grandchild.url != '#' -%}
                            <li><a href="{{ grandchild.url | escape }}" tabindex="0"{% if grandchild.current %} aria-current="page"{% endif %}>{{ grandchild.title | escape }}</a></li>
                          {%- endif -%}
                        {%- endfor -%}
                      </ul>
                    {%- endif -%}
                  </div>
                {%- endfor -%}
              </div>
            </div>
          </details>
        {%- elsif link.url != blank and link.url != '#' -%}
          <a href="{{ link.url | escape }}" tabindex="0"{% if link.current %} aria-current="page"{% endif %}>{{ link.title | escape }}</a>
        {%- endif -%}
      {%- endfor -%}
    {%- endif -%}
    <a href="{{ routes.all_products_collection_url }}">Shop all</a>
    <button class="shop-nav-button" type="button" data-shop-open="recent">Recently viewed</button>
    {% if shop.shipping_policy.url != blank %}<a href="{{ shop.shipping_policy.url }}">Delivery</a>{% endif %}
  </div></nav>
</header>"""

DEPARTMENT_LINKS = """
{% for block in entries %}
  {% assign automatic_collection = collections[block.settings.handle] %}
  {% assign destination = block.settings.destination | default: automatic_collection.url %}
  {% capture department_query %}tag:"ff-dept-{{ block.settings.handle | handleize }}"{% endcapture %}
  <li {{ block.shopify_attributes }}>
    {% if destination != blank %}
      <a href="{{ destination }}">{{ block.settings.title | escape }}</a>
    {% else %}
      <a href="{{ routes.search_url }}?type=product&amp;q={{ department_query | strip | url_encode }}">{{ block.settings.title | escape }}</a>
    {% endif %}
  </li>
{% endfor %}
"""

BUYER_TOOLS = """
{% assign chosen = product.selected_or_first_available_variant %}
{% assign second_image = product.images[1] %}
<div class="shop-buyer-tools" data-shop-product{% if request.page_type == 'product' and current_product %} data-shop-recent{% endif %}
  data-shop-id="{{ product.id }}" data-shop-title="{{ product.title | escape }}" data-shop-href="{{ product.url }}"
  {% if product.featured_image %}data-shop-image="{{ product.featured_image | image_url: width: 960 }}" data-shop-image-alt="{{ product.featured_image.alt | default: product.title | escape }}"{% endif %}
  {% if second_image != blank and second_image.id != product.featured_image.id %}data-shop-detail-image="{{ second_image | image_url: width: 960 }}" data-shop-detail-alt="{{ second_image.alt | default: product.title | escape }}"{% endif %}
  data-shop-price="{% if product.price_varies %}{{ 'product.from' | t }} {% endif %}{{ product.price_min | money | escape }}"
  data-shop-details="{{ chosen.metafields.custom.dimensions.value | default: product.metafields.custom.dimensions.value | default: product.type | escape }}">
  <button type="button" data-shop-toggle="saved" aria-pressed="false">Save</button>
  <button type="button" data-shop-toggle="compare" aria-pressed="false">Compare</button>
  {% if current_product %}<button type="button" data-shop-share>Share product</button>{% endif %}
  {% if quick_look %}<a href="{{ product.url }}" data-shop-look>Quick look</a>{% endif %}
</div>
"""

CARD = """
{% assign card_image = item.featured_media.preview_image %}
{% assign chosen = item.selected_or_first_available_variant %}
<article class="shop-tile">
  {% if card_image != blank %}<a href="{{ item.url }}" aria-label="{{ item.title | escape }}">
      {% assign card_alt = item.featured_media.alt | default: card_image.alt | default: item.title %}
      {{ card_image | image_url: width: 720 | image_tag: widths: '240,360,540,720', sizes: '(max-width: 560px) 47vw, (max-width: 830px) 31vw, 23vw', alt: card_alt, loading: 'lazy' }}
  </a>{% endif %}
  <div class="shop-tile-copy">
    {% render 'product-badges', product: item %}
    {% if item.type != blank %}<p>{{ item.type | escape }}</p>{% endif %}
    {% if heading_level == 2 %}
      <h2 class="shop-card-title"><a href="{{ item.url }}">{{ item.title | escape }}</a></h2>
    {% else %}
      <h3><a href="{{ item.url }}">{{ item.title | escape }}</a></h3>
    {% endif %}
    <p class="shop-card-price">
      {% if item.price_varies %}{{ 'product.from' | t }} {{ item.price_min | money }}{% else %}{% render 'price', amount: item.price, compare_at: item.compare_at_price %}{% endif %}
    </p>
    <div class="shop-card-cta">
      {% if item.available and item.gift_card? == false and item.has_only_default_variant and item.requires_selling_plan == false and chosen.quantity_rule.min == 1 and chosen.quantity_rule.increment == 1 and item.metafields.custom.personalization_enabled.value != true %}
        {% assign quick_form_id = 'QuickAdd-' | append: section_id | append: '-' | append: item.id %}
        {% form 'product', item, id: quick_form_id %}
          <input type="hidden" name="id" value="{{ chosen.id }}">
          <input type="hidden" name="quantity" value="1">
          <button class="shop-action" type="submit">Add to bag<span class="sr-only"> {{ item.title | escape }}</span></button>
        {% endform %}
      {% else %}
        <a class="shop-action shop-secondary" href="{{ item.url }}">{% if item.available %}View options{% else %}View product{% endif %}</a>
        {% unless item.available %}<p class="card-stock">{{ 'product.sold_out' | t }}</p>{% endunless %}
      {% endif %}
    </div>
    {% render 'buyer-tools', product: item, quick_look: true %}
  </div>
</article>"""


def header_settings():
    settings = [field("text", "title", "Department name", "Department"),
                field("text", "handle", "Collection handle"),
                field("url", "destination", "Collection, page or external link")]
    return [{"name": "Department", "type": "department", "settings": settings}]


def setup_navigation(folder, table):
    section(folder / "sections/site-header.liquid", HEADER, {
        "name": "Marketplace header", "max_blocks": 14, "blocks": header_settings(),
        "settings": [field("link_list", "customer_account_menu", "Customer account menu", "customer-account-main-menu"),
                     field("link_list", "main_menu", "Main menu", info="Optional. Top-level links appear in the navigation bar. Links with child links open a panel with up to three levels.")],
    })
    write(folder / "snippets/shop-department-links.liquid", DEPARTMENT_LINKS)
    # Only default to departments that the draft catalogue actually stocks, so no header
    # link opens an empty search. Merchants can add the others back in the theme editor.
    stocked = {row["category"] for row in table}
    if any(category.endswith("-devotional") for category in stocked):
        stocked.add("devotional")
    blocks = {key.replace("-", ""): {
        "type": "department", "settings": {"title": name, "handle": key}
    } for key, name in DEPARTMENTS.items() if key in stocked}
    dump(folder / "sections/header-group.json", {
        "name": "Header", "type": "header",
        "sections": {
            "announcement": {"type": "announcement-bar", "blocks": {"dispatch": {
                "type": "announcement", "settings": {"text": "Dispatched from Lucknow across India"}}},
                "block_order": ["dispatch"], "settings": {}},
            "header": {"type": "site-header", "blocks": blocks, "block_order": list(blocks), "settings": {}},
        },
        "order": ["announcement", "header"],
    })
    dump(folder / "sections/footer-group.json", {
        "name": "Footer", "type": "footer",
        "sections": {"footer": {"type": "site-footer", "settings": {}}}, "order": ["footer"],
    })
    # The two directory layouts include a separate adjustable department section above the shelves.
    section(folder / "sections/shop-directory.liquid", """
    <aside class="shop-directory shop-width shop-home-directory">
      <details open><summary>Shop by department</summary><ul>{% render 'shop-department-links', entries: section.blocks %}</ul></details>
    </aside>""", {"name": "Department directory", "max_blocks": 14, "blocks": header_settings(),
                   "presets": [{"name": "Department directory"}], "enabled_on": {"templates": ["index"]}})
    return blocks


FEATURE = """
{% assign featured = spotlightNUMBER %}
{% assign lead_image = section.settings.imageNUMBER | default: featured.featured_image %}
{% assign destination = featured.url | default: section.settings.destination | default: routes.all_products_collection_url %}
<a class="shop-feature{% if lead_image == blank %} shop-feature-text{% endif %}" href="{{ destination }}">
  {% if lead_image != blank %}
    {{ lead_image | image_url: width: 960 | image_tag: widths: '320,480,720,960', sizes: '(max-width: 560px) 95vw, (max-width: 960px) 38vw, 33vw', loading: 'eager' }}
  {% endif %}
  {% capture feature_caption %}
    {% if featured != blank %}{{ featured.title | escape }}
    {% elsif section.settings.labelNUMBER != blank %}{{ section.settings.labelNUMBER | escape }}
    {% elsif request.design_mode %}ITEM-TITLE
    {% else %}Browse products{% endif %}
  {% endcapture %}
  {% if lead_image == blank %}<strong>{{ feature_caption }}</strong>{% else %}<span>{{ feature_caption }}</span>{% endif %}
</a>"""

SHELF = """
{% assign stock_collection = section.settings.collection | default: collections[section.settings.collection_handle] %}
{% assign starter_tag = 'ff-shelf-' | append: section.settings.category %}
{% capture starter_query %}tag:"{{ starter_tag }}"{% endcapture %}
{% capture shelf_cards %}
  {% if stock_collection != blank %}
    {% for item in stock_collection.products limit: section.settings.maximum %}{% render 'card', item: item, section_id: section.id %}{% endfor %}
  {% else %}
    {% assign shown = 0 %}
    {% for item in collections.all.products limit: 50 %}
      {% if item.tags contains starter_tag %}
        {% render 'card', item: item, section_id: section.id %}
        {% assign shown = shown | plus: 1 %}
        {% if shown >= section.settings.maximum %}{% break %}{% endif %}
      {% endif %}
    {% endfor %}
  {% endif %}
{% endcapture %}
{% assign shelf_cards = shelf_cards | strip %}
{% if shelf_cards != blank or request.design_mode %}
  <section class="shop-shelf shop-width">
    <div class="shop-shelf-head">
      <div><h2>{{ section.settings.heading | escape }}</h2>
      {% if section.settings.copy != blank %}<p>{{ section.settings.copy | escape }}</p>{% endif %}</div>
      {% if stock_collection != blank %}<a href="{{ stock_collection.url }}">View all</a>
      {% elsif shelf_cards != blank %}<a href="{{ routes.search_url }}?type=product&amp;q={{ starter_query | strip | url_encode }}">View all</a>{% endif %}
    </div>
    <div class="shop-grid">
      {% if shelf_cards != blank %}
        {{ shelf_cards }}
      {% elsif request.design_mode %}
        {% case section.settings.category %}
          {% when 'play' %}{% render 'editor-play' %}
          {% when 'sacred' %}{% render 'editor-sacred' %}
          {% when 'interior' %}{% render 'editor-interior' %}
          {% when 'space' %}{% render 'editor-space' %}
        {% endcase %}
      {% endif %}
    </div>
  </section>
{% endif %}"""


def home_contents(folder, slug, spec, table):
    index = {item["id"]: item for item in table}
    settings = [field("text", "heading", "Heading", spec["heading"]), field("text", "copy", "Description", spec["body"]),
                field("url", "destination", "Browse destination")]
    features = []
    titles = []
    notes = []
    spotlights = []
    for number, sku in enumerate(spec["focus"], 1):
        item = index[sku]
        features.append(FEATURE.replace("NUMBER", str(number)).replace("ITEM-TITLE", escape(item["title"])))
        featured = f"spotlight{number}"
        spotlights.append(f"""{{% assign {featured} = section.settings.product{number} | default: all_products['{item['handle']}'] %}}""")
        sample = escape(item["title"])
        titles.append(f"""{{% if {featured} != blank %}}{{{{ {featured}.title | escape }}}}
{{% elsif section.settings.label{number} != blank %}}{{{{ section.settings.label{number} | escape }}}}{{% elsif request.design_mode %}}{sample}{{% else %}}Browse products{{% endif %}}""")
        notes.append(f"""{{% if {featured} != blank %}}{{{{ {featured}.metafields.custom.dimensions.value | default: {featured}.type | escape }}}}{{% endif %}}""")
        settings.extend([field("product", f"product{number}", f"Product {number}"),
                         field("image_picker", f"image{number}", f"Image {number}"),
                         field("text", f"label{number}", f"Caption {number}")])
    routes = {}
    for key, (title, _) in SHELVES.items():
        routes[key] = f"""{{% assign group_collection = collections['{COLLECTION_HANDLES[key]}'] %}}
<a href="{{% if group_collection != blank %}}{{{{ group_collection.url }}}}{{% else %}}{{{{ routes.search_url }}}}?type=product&amp;q=tag%3A%22ff-shelf-{key}%22{{% endif %}}">{escape(title)}</a>"""
    category_links = []
    for number, (key, name) in enumerate(DEPARTMENTS.items(), 1):
        destination = f"category{number}"
        settings.append(field("url", destination, name))
        category_links.append(
            f"""{{% assign destination = section.settings.{destination} | default: collections['{key}'].url %}}
<a href="{{% if destination != blank %}}{{{{ destination }}}}{{% else %}}{{{{ routes.search_url }}}}?type=product&amp;q=tag%3A%22ff-dept-{key}%22{{% endif %}}">{escape(name)}</a>"""
        )
    action = '<a class="shop-action" href="{{ section.settings.destination | default: routes.all_products_collection_url }}">Browse products</a>'
    content = lead(slug, heading="{{ section.settings.heading | escape }}", copy="{{ section.settings.copy | escape }}",
                   action=action, features=features, categories="".join(category_links), shelves=routes, native=True,
                   feature_titles=titles, feature_notes=notes, uid="{{ section.id }}")
    if slug not in {"atlas", "switchyard", "blockparty", "market"}:
        settings = [entry for entry in settings if not entry["id"].startswith("category")]
    section(folder / "sections/marketplace-lead.liquid", "\n".join(spotlights) + '<div class="shop-home shop-width">' + content + '</div>', {
        "name": "Marketplace highlights", "limit": 1, "settings": settings, "presets": [{"name": "Marketplace highlights"}],
        "enabled_on": {"templates": ["index"]},
    })
    shelf_settings = [
        field("collection", "collection", "Product collection"), field("text", "collection_handle", "Fallback collection handle"),
        field("text", "heading", "Heading", "Featured products"), field("text", "copy", "Description"),
        field("range", "maximum", "Maximum products", 12, min=4, max=24, step=1),
        field("select", "category", "Editor preview group", "play", options=[{"value": key, "label": title} for key, (title, _) in SHELVES.items()]),
    ]
    section(folder / "sections/marketplace-shelf.liquid", SHELF, {
        "name": "Marketplace shelf", "settings": shelf_settings, "presets": [{"name": "Marketplace shelf"}],
        "enabled_on": {"templates": ["index"]},
    })
    sections = {"highlights": {"type": "marketplace-lead", "settings": {}}}
    for key in spec["shelves"]:
        title, copy = SHELVES[key]
        sections[key] = {"type": "marketplace-shelf", "settings": {
            "category": key, "heading": title, "copy": copy, "collection_handle": COLLECTION_HANDLES[key], "maximum": 24,
        }}
        templates = []
        for row in table:
            if row["group"] != key:
                continue
            title = escape(row["title"])
            templates.append(f'<article class="shop-tile"><div class="shop-tile-copy"><p>{escape(row["type"])}</p><h3>{title}</h3></div></article>')
        write(folder / "snippets" / f"editor-{key}.liquid", "\n".join(templates))
    sections["projects"] = {"type": "project-inquiry", "settings": {}}
    dump(folder / "templates/index.json", {"sections": sections, "order": list(sections)})


def ensure_paths(paths, parent):
    for path in paths:
        assert path.resolve().parent == parent.resolve(), f"Path escapes {parent}: {path}"


def build_native(slug, table):
    spec = DESIGNS[slug]
    dest = THEMES / "source" / slug
    archive = THEMES / theme_zip(slug)
    stage_root = PACK.parent / ".runtime" / "marketplace-build"
    stage_root.mkdir(parents=True, exist_ok=True)
    stage = stage_root / slug
    temporary_archive = stage_root / archive.name
    ensure_paths([dest], THEMES / "source")
    ensure_paths([stage, temporary_archive], stage_root)
    assert stage_root.resolve().is_relative_to(PACK.parent.resolve())
    if stage.exists():
        shutil.rmtree(stage)
    shutil.copytree(TOOLS / "theme-source", stage)
    (stage / "sections/shop-departments.liquid").unlink()
    for name, kind in TEMPLATES.items():
        data = {"sections": {"main": {"type": kind, "settings": {}}}, "order": ["main"]}
        if name == "password":
            data["layout"] = "password"
        dump(stage / "templates" / (name + ".json"), data)
    shutil.copytree(TOOLS / "shop-commerce", stage, dirs_exist_ok=True)
    dump(stage / "config/settings_schema.json", [
        {'name': 'theme_info', 'theme_name': f'{NAME} {spec["name"]}', 'theme_author': NAME,
         'theme_version': RELEASE, 'theme_documentation_url': 'https://help.shopify.com/en/manual/online-store/themes/adding-themes',
         'theme_support_url': 'https://help.shopify.com/en/manual/online-store/themes'},
        {"name": "Brand", "settings": [field("text", "brand_name", "Wordmark text", NAME, info="Leave blank to show the Shopify store name."),
                                        field("text", "company_name", "Operating company", COMPANY),
                                        field("checkbox", "use_solidmint_mark", "Use the default Solidmint mark", True),
                                        field("image_picker", "logo", "Store logo"), field("image_picker", "favicon", "Favicon")]},
        {"name": "Social media", "settings": [field("url", f"social_{key}", label) for key, label in SOCIAL_NETWORKS] + [
            field("url", "social_whatsapp", "WhatsApp chat link", info="Use a click-to-chat link such as https://wa.me/91XXXXXXXXXX. Shown in the footer only.")]},
        {"name": "Product badges", "settings": [
            field("number", "badge_new_days", "Show a New badge for this many days after publishing", 30,
                  info="Set to 0 to turn off. Sale badges and badge:<label> product tags always show.")]},
    ])
    dump(stage / "config/settings_data.json", {"current": {}, "presets": {"Default": {}}})
    setup_navigation(stage, table)
    write(stage / "snippets/shop-icon.liquid", liquid_icons())
    home_contents(stage, slug, spec, table)
    write(stage / "snippets/buyer-tools.liquid", BUYER_TOOLS)
    write(stage / "snippets/card.liquid", CARD)
    write(stage / "snippets/buyer-dialog.liquid", DIALOG)
    write(stage / "assets/design.css", style(slug, spec))
    for name in ("marketplace.css", "marketplace.js"):
        shutil.copyfile(TOOLS / name, stage / "assets" / name)
    head = stage / "snippets/head.liquid"
    head_assets = """
{{ 'marketplace.css' | asset_url | stylesheet_tag }}
{{ 'shop-commerce.css' | asset_url | stylesheet_tag }}
<script src="{{ 'marketplace.js' | asset_url }}" defer></script>
<script src="{{ 'shop-commerce.js' | asset_url }}" defer></script>
"""
    custom_style = "{{ 'design.css' | asset_url | stylesheet_tag }}"
    write(head, head.read_text(encoding="utf-8").replace(custom_style + "\n", "") + head_assets + custom_style + "\n")
    layout = stage / "layout/theme.liquid"
    markup = layout.read_text(encoding="utf-8").replace('class="template-', f'class="shop-theme-{slug} template-')
    write(layout, markup.replace("</body>", "{% render 'buyer-dialog' %}\n  </body>"))
    # Remove unused inherited pieces before Theme Check.
    while True:
        markup = "\n".join(p.read_text(encoding="utf-8") for p in stage.rglob("*.liquid"))
        used = set(re.findall(r"""\brender\s+['"]([^'"]+)['"]""", markup))
        unused = [p for p in (stage / "snippets").glob("*.liquid") if p.stem not in used]
        if not unused:
            break
        for path in unused:
            path.unlink()
    with ZipFile(temporary_archive, "w", compression=ZIP_DEFLATED, compresslevel=6) as z:
        for path in sorted(stage.rglob("*")):
            if path.is_file():
                write_member(z, path.relative_to(stage).as_posix(), path.read_bytes())
    with ZipFile(temporary_archive) as z:
        assert z.testzip() is None
    if dest.exists():
        shutil.rmtree(dest)
    stage.replace(dest)
    temporary_archive.replace(archive)
