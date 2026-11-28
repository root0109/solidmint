"""Original Form & Field storefront art direction and homepage compositions."""

SHELVES = {
    "play": ("Games & collectibles", "Chess sets, display characters and tabletop pieces."),
    "sacred": ("Devotional & heritage", "Ganesha figures, shrine reliefs and architectural models."),
    "interior": ("For the home", "Vessels, planters, shade shells and wall reliefs."),
    "space": ("For the desk & shelf", "Coordinated desk sets and standalone sculptures."),
}
COLLECTION_HANDLES = {
    "play": "games-and-collectibles",
    "sacred": "devotional-and-heritage",
    "interior": "for-the-home",
    "space": "for-the-desk-and-shelf",
}

DESIGNS = {
    "bazaar": {
        "name": "Bazaar", "layout": "aisles", "heading": "Find something worth keeping",
        "body": "Shop by aisle for devotional pieces, games, home objects and gifts.",
        "focus": ("FF-DEV-002", "FF-GAM-001", "FF-COL-007"),
        "shelves": ("sacred", "play", "interior", "space"),
        "description": "A walkable Indian market with illustrated product stalls and direct routes into four aisles.",
        "colors": ("#fbf0dd", "#252019", "#a63825", "#f5cc78", "#351f18"),
    },
    "market": {
        "name": "Market", "layout": "feature", "heading": "Play, display, collect.",
        "body": "From a classic chess night to a carefully placed collectible.",
        "focus": ("FF-GAM-001", "FF-COL-007", "FF-DEV-002"),
        "shelves": ("play", "sacred", "space", "interior"),
        "description": "A theatrical product spotlight with selectable objects and a connected shopping ribbon.",
        "colors": ("#fff5ed", "#381824", "#9b2948", "#ffad9e", "#521b36"),
    },
    "atlas": {
        "name": "Atlas", "layout": "directory", "heading": "An index of objects",
        "body": "Browse by department, from devotional pieces to scale models.",
        "focus": ("FF-ARC-001", "FF-GAM-004", "FF-DEV-002"),
        "shelves": ("sacred", "play", "interior", "space"),
        "description": "A printed-object index with an open table of contents and editorial product photography.",
        "colors": ("#eaf3f1", "#142725", "#126358", "#bee2d5", "#133e3a"),
    },
    "gridline": {
        "name": "Gridline", "layout": "search-led", "heading": "Find your next piece.",
        "body": "Search by name or head straight to games, devotional pieces, home and workspace.",
        "focus": ("FF-GAM-004", "FF-DEV-002", "FF-SHA-0521"),
        "shelves": ("play", "sacred", "space", "interior"),
        "description": "A dark search console with compact product mosaics and a dense scan-friendly catalogue.",
        "colors": ("#eef3eb", "#152824", "#245436", "#caf477", "#111e24"),
    },
    "exchange": {
        "name": "Exchange", "layout": "list-led", "heading": "The collector’s shortlist",
        "body": "Browse chess sets, scale models and sculptural pieces. Save the ones you want to revisit.",
        "focus": ("FF-COL-007", "FF-GAM-003", "FF-DE-ARCH-001"),
        "shelves": ("play", "space", "sacred", "interior"),
        "description": "A collector's registry with a separate inspection file and a side-by-side comparison path.",
        "colors": ("#f6f6f3", "#23362b", "#375f42", "#d9edda", "#223d2d"),
    },
    "blockparty": {
        "name": "Blockparty", "layout": "collage", "heading": "Make room for play",
        "body": "Start with a game night, give a memorable gift or bring a shelf to life.",
        "focus": ("FF-GAM-002", "FF-WAL-0521", "FF-COL-007"),
        "shelves": ("play", "interior", "sacred", "space"),
        "description": "An asymmetric activity board that takes shoppers straight to pieces for play, hosting and gifting.",
        "colors": ("#fff9ef", "#331b42", "#68218c", "#ffd85e", "#491461"),
    },
    "gather": {
        "name": "Gather", "layout": "gallery", "heading": "Give something personal",
        "body": "Considered pieces for milestones, quiet corners and the people you shop for.",
        "focus": ("FF-DEV-003", "FF-GAM-001", "FF-DE-ARCH-001"),
        "shelves": ("sacred", "space", "play", "interior"),
        "description": "A gift lookbook with a full-height object, occasion choices and an intimate buying page.",
        "colors": ("#fff7ec", "#50213b", "#682744", "#efd6df", "#481e36"),
    },
    "switchyard": {
        "name": "Switchyard", "layout": "category-led", "heading": "Pick a department",
        "body": "Browse devotional pieces, games, display models and home collections in one shop.",
        "focus": ("FF-DE-ARCH-001", "FF-DEV-005", "FF-GAM-002"),
        "shelves": ("sacred", "play", "interior", "space"),
        "description": "A high-contrast department switchboard with every department available from the opening view.",
        "colors": ("#e8f0ff", "#102b4e", "#164cc1", "#ffba4b", "#092d72"),
    },
}


def lead(slug, **ui):
    """Render the same composition with local or Shopify product destinations."""
    if slug in {"bazaar", "exchange"}:
        from design_refresh.workshop import render
    elif slug in {"atlas", "switchyard"}:
        from design_refresh.discovery import render
    elif slug in {"market", "blockparty"}:
        from design_refresh.play import render
    else:
        from design_refresh.finder import render
    return render(slug, ui)
