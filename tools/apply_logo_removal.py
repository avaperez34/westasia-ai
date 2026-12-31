#!/usr/bin/env python3
"""WestAsia logo/icon sweep: run after any page rebuild.
Removes old top-left logo, Ghost floating button version, Ghost Google icons."""
import os

def apply_logo_removal_sweep(root):
    """Perez 2026-12-31: simply remove the old top-left header logo everywhere
    (text brand remains), strip badger srcset/source residuals from static
    pages the generator does not rebuild, Ghost in footer network heading,
    and bump the agent widget version so phones drop the cached infinity
    floating button. Runs last at deploy; Analytics untouched."""
    import os as _os, re as _re
    _ghost = ('<img class="ghost-logo" src="https://infinitle.com/assets/img/ghost-logo.svg?v=20261231" '
              'alt="" width="44" height="36" style="width:44px;height:36px;object-fit:cover;'
              'border-radius:10px;background:#000;vertical-align:middle">')
    for _base, _dirs, _files in _os.walk(root):
        _dirs[:] = [d for d in _dirs if d not in (".git", ".github", "notrack", "node_modules")]
        for _name in _files:
            if not _name.endswith(".html"):
                continue
            _fp = _os.path.join(_base, _name)
            _h = open(_fp, encoding="utf-8", errors="replace").read()
            _nh = _re.sub(r'<picture>(?:(?!</picture>).)*?(?:brand-logo|infinitle-badger)(?:(?!</picture>).)*?</picture>', '', _h, flags=_re.S | _re.I)
            _nh = _re.sub(r'<img[^>]*class="[^"]*brand-logo[^"]*"[^>]*>', '', _nh, flags=_re.I)
            _nh = _re.sub(r'<img[^>]*infinitle-badger[^>]*>', '', _nh, flags=_re.I)
            _nh = _re.sub(r'<source[^>]*infinitle-badger[^>]*>', '', _nh, flags=_re.I)
            _nh = _re.sub(r'(<div class="f-net-h">)<svg.*?</svg>', lambda m: m.group(1) + _ghost, _nh, flags=_re.S | _re.I)
            _nh = _nh.replace('infinitle-agent-widget.css?v=20261227-mobile1', 'infinitle-agent-widget.css?v=20261231-ghost2')
            _nh = _nh.replace('infinitle-agent-widget.css?v=20261231-ghost&', 'infinitle-agent-widget.css?v=20261231-ghost2&')
            _nh = _nh.replace('infinitle-agent-widget.js?v=20261227-r6', 'infinitle-agent-widget.js?v=20261231-ghost2')
            _nh = _nh.replace('infinitle-agent-widget.js?v=20261231-ghost"', 'infinitle-agent-widget.js?v=20261231-ghost2"')
            if _nh != _h:
                open(_fp, "w", encoding="utf-8").write(_nh)


def apply_ghost_icons_sweep(root):
    """Perez 2026-12-31: Google icons = Ghost everywhere — favicon,
    apple-touch-icon, og:image/twitter:image and schema logo point to the
    central Ghost assets (versioned URL so Google/browsers drop the old
    infinity icon on recrawl). Generator-surviving, runs at deploy."""
    import os as _os, re as _re
    _fav = "https://infinitle.com/assets/img/ghost-logo-512.png?v=20261231"
    _og = "https://infinitle.com/assets/img/ghost-og.jpg?v=20261231"
    _apple = "https://infinitle.com/assets/img/apple-touch-icon.png?v=20261231"
    for _base, _dirs, _files in _os.walk(root):
        _dirs[:] = [d for d in _dirs if d not in (".git", ".github", "notrack", "node_modules")]
        for _name in _files:
            if not _name.endswith(".html"):
                continue
            _fp = _os.path.join(_base, _name)
            _h = open(_fp, encoding="utf-8", errors="replace").read()
            _nh = _h
            _nh = _re.sub(r'<link[^>]+rel="(?:shortcut )?icon"[^>]*>',
                          '<link rel="icon" type="image/png" sizes="512x512" href="' + _fav + '">', _nh, flags=_re.I)
            if 'rel="icon"' not in _nh and "</head>" in _nh:
                _nh = _nh.replace("</head>", '<link rel="icon" type="image/png" sizes="512x512" href="' + _fav + '">\n</head>', 1)
            _nh = _re.sub(r'<link[^>]+rel="apple-touch-icon"[^>]*>',
                          '<link rel="apple-touch-icon" href="' + _apple + '">', _nh, flags=_re.I)
            if 'apple-touch-icon' not in _nh and "</head>" in _nh:
                _nh = _nh.replace("</head>", '<link rel="apple-touch-icon" href="' + _apple + '">\n</head>', 1)
            _nh = _re.sub(r'(<meta[^>]+(?:property="og:image"|name="twitter:image")[^>]+content=")[^"]*(")',
                          lambda m: m.group(1) + _og + m.group(2), _nh, flags=_re.I)
            _nh = _re.sub(r'(<meta[^>]+content=")[^"]*("[^>]+(?:property="og:image"|name="twitter:image"))',
                          lambda m: m.group(1) + _og + m.group(2), _nh, flags=_re.I)
            _nh = _re.sub(r'(<meta[^>]+property="og:image:width"[^>]+content=")\d+(")', r'\g<1>1200\g<2>', _nh, flags=_re.I)
            _nh = _re.sub(r'(<meta[^>]+property="og:image:height"[^>]+content=")\d+(")', r'\g<1>630\g<2>', _nh, flags=_re.I)
            if 'property="og:image"' not in _nh and "</head>" in _nh:
                _nh = _nh.replace("</head>", '<meta property="og:image" content="' + _og + '">\n'
                                  '<meta property="og:image:width" content="1200">\n'
                                  '<meta property="og:image:height" content="630">\n</head>', 1)
            if 'name="twitter:image"' not in _nh and "</head>" in _nh:
                _card = '' if 'name="twitter:card"' in _nh else '<meta name="twitter:card" content="summary_large_image">\n'
                _nh = _nh.replace("</head>", _card + '<meta name="twitter:image" content="' + _og + '">\n</head>', 1)
            _nh = _re.sub(r'("logo"\s*:\s*")[^"]+(")', lambda m: m.group(1) + _fav + m.group(2), _nh)
            if '"logo"' not in _nh and "</head>" in _nh:
                _nh = _nh.replace("</head>", '<script type="application/ld+json">{"@context":"https://schema.org",'
                                  '"@type":"Organization","name":"Infinitle","url":"https://infinitle.com/",'
                                  '"logo":"' + _fav + '"}</script>\n</head>', 1)
            if _nh != _h:
                open(_fp, "w", encoding="utf-8").write(_nh)


GHOST_BLACK_CSS = r'''/* Ghost black design 2026-12-31: black/silver/white, design-only override.
   Perez: same black design all pages/websites, fast/light. No content/link changes. */
:root{--bg:#050505!important;--bg2:#0a0a0a!important;--bg-soft:#0d0d0d!important;--panel:#121212!important;--card:#121212!important;--ink:#f5f5f5!important;--tx:#f0f0f0!important;--muted:#b8bcc2!important;--mut:#b8bcc2!important;--line:#2e2e2e!important;--line-strong:#454545!important;--accent:#d7dbe0!important;--accent-ink:#ffffff!important;--accent-soft:#1a1a1a!important;--cy:#e8e8e8!important;--gold:#c0c6ce!important;--acc:#e8e8e8!important;--acc-soft:#1a1a1a!important;--ok:#d7dbe0!important;--ok-bg:#161616!important;--warn:#e8e8e8!important;--warn-bg:#1c1c1c!important;--hue-1:#c0c6ce!important;--hue-2:#9aa0a8!important;--hue-3:#d7dbe0!important;--hue-4:#7d838c!important;color-scheme:dark}
html{background:#050505!important}
html body{background:#050505!important;background-image:none!important;color:#f0f0f0!important}
body :where(p,li,td,th,dd,dt,figcaption,small,label,legend,summary){color:#e6e6e6}
body :where(h1,h2,h3,h4,h5,h6,strong,b){color:#ffffff}
body :where(.muted,.meta,.small,.lead,.lede,.sub,.hint,.desc,.description,.caption,.eyebrow,.kicker,.breadcrumb,.crumbs,.f-about,.f-founder-bio,.founder-role,.f-fr-role,.src-org,.data-meta,.ag-res-desc,.iaw-card-desc,.iaw-card-meta){color:#b8bcc2!important}
body a{color:#e8ecf1!important;text-decoration-color:#6b7280!important;text-underline-offset:3px}
body a:hover,body a:focus-visible{color:#ffffff!important;text-decoration-color:#ffffff!important}
body :where(header,footer,nav,.site-header,.site-footer,.top-hdr,.inf-mobile-header,.inf-mobile-bar,.foot,.f-top,.f-bottom){background:#000000!important;background-image:none!important;color:#f5f5f5!important;border-color:#2e2e2e!important}
body :where(.inf-mobile-panel,.menu-panel,.vb-panel,.iaw-panel,.iaw-drawer,.iaw-bar,.iaw-bridge){background:#0d0d0d!important;background-image:none!important;color:#f5f5f5!important;border-color:#3a3a3a!important}
body :where(.inf-visible-bar summary,.inf-mobile-toggle,.lang-switch a,.langs a,.lang a,.nav a,.menu a){background:#111111!important;color:#ffffff!important;border-color:#454545!important}
body :where(.inf-mobile-panel a,.menu-panel a,.vb-panel a,.inf-mobile-langs a,.inf-mobile-links a){color:#f0f0f0!important;background:transparent!important;border-color:#2e2e2e!important}
body :where(.inf-mobile-map,.inf-mobile-cta){background:#f5f5f5!important;color:#000000!important;border-color:#f5f5f5!important}
body :where(main,section,article,aside,.section,.section-alt,.p-sec,.wrap,.container,.layout,.hero,.page-hero,.mea-hero,.data-hero,.nw,.wp){background-color:#050505!important;background-image:none!important;color:#f0f0f0!important;border-color:#2e2e2e!important}
body :where(.hero,.page-hero,.mea-hero,.data-hero){background:linear-gradient(180deg,#000000,#141414)!important}
body :where([class*="card"]:not(.has-img),[class*="tile"]:not(.has-img),[class*="panel"],[class*="box"],.plate,.item,.result,.ag-res,.iaw-card,.nw-card,.stat,.kpi,.data-kpi,.slot,.rule-item,.notice,.notice-banner,.data-callout,.related-box,.sources-box,.compare-bar,.toolbar,.filter-bar,.controls,.search-row,.nl-sec,.nl-box,.founder-card,.model,.demo,.bubble,.step,.partner,.site,.topic,.agent){background:#121212!important;background-image:none!important;color:#f0f0f0!important;border-color:#333333!important;box-shadow:0 10px 30px rgba(0,0,0,.55)!important}
body :where([class*="card"] a,[class*="tile"] a,.nw-card a){color:#ffffff!important}
body :where(.pill,.chip,.tag,.badge,.cat,.meta-pill,.filter-pill,.chip-btn,.pill-btn,.ag-pill,.ag-chip,.iaw-chip,.iaw-site-pill,.tile-badge,.mea-badge-sq,.tab,.slot-row,.lang-group span){background:#1a1a1a!important;background-image:none!important;color:#e8ecf1!important;border:1px solid #454545!important}
body :where(.pill.active,.chip.active,.tag.active,.tab.active,.filter-pill.active,.chip-btn.active,.ag-pill.is-on,.iaw-chip.is-active,[aria-current="page"],[aria-selected="true"]){background:#f5f5f5!important;color:#000000!important;border-color:#f5f5f5!important}
body :where(.btn,.button,button,.mea-btn,.inf-btn,.ag-submit,.iaw-submit,.hdr-cta,.inf-contact-btn){background:#1c1c1c!important;background-image:none!important;color:#ffffff!important;border:1px solid #555555!important;box-shadow:none!important}
body :where(.btn-primary,.btn-p,.primary,.mea-btn.primary,button[type="submit"],input[type="submit"]){background:#f5f5f5!important;background-image:none!important;color:#000000!important;border-color:#f5f5f5!important}
body :where(.btn:hover,button:hover,.mea-btn:hover){background:#2a2a2a!important;color:#ffffff!important;border-color:#c0c6ce!important}
body :where(.btn-primary:hover,.btn-p:hover,button[type="submit"]:hover){background:#ffffff!important;color:#000000!important}
body :where(input,select,textarea,.ag-input,.iaw-input){background:#111111!important;color:#ffffff!important;border:1px solid #4a4a4a!important;caret-color:#ffffff!important}
body :where(input,textarea)::placeholder{color:#9aa0a8!important;opacity:1!important}
body :where(input[type="checkbox"],input[type="radio"]){accent-color:#c0c6ce!important}
body select option{background:#111111!important;color:#ffffff!important}
body :where(table,.data-table,.p-tbl){background:#0d0d0d!important;color:#f0f0f0!important;border-color:#333333!important}
body :where(th){background:#1c1c1c!important;color:#ffffff!important;border-color:#3a3a3a!important}
body :where(td){background:#0d0d0d!important;color:#e6e6e6!important;border-color:#2e2e2e!important}
body tr:nth-child(even) td{background:#141414!important}
body :where(hr,.divider,.model-divider){border-color:#333333!important;background:#333333!important}
body :where([class*="ticker"],[class*="news"],[class*="jobs"],[class*="review"],[class*="worship"],[class*="vault"],.nw,.wp){background:#0d0d0d!important;background-image:none!important;color:#f0f0f0!important;border-color:#333333!important}
body :where(.grad,.gradient-text){background:linear-gradient(180deg,#ffffff,#9aa0a8)!important;-webkit-background-clip:text!important;background-clip:text!important;color:transparent!important}
body :where(.brand,.brand-name,.iaw-brand,.iaw-brand-name,.f-brand){color:#ffffff!important}
body :where(.ghost-logo,.brand-logo){background:#000000!important}
body :where(img,video,canvas){filter:none!important}
body iframe{background:#ffffff!important;border-color:#333333!important}
body :where(.map,.mena-map-wrap,[class*="map-wrap"],[class*="map"]){background:#111111!important;border-color:#333333!important}
body :where(code,pre,kbd){background:#161616!important;color:#f0f0f0!important;border-color:#333333!important}
body :where(blockquote){background:#101010!important;color:#e6e6e6!important;border-inline-start:3px solid #c0c6ce!important}
body :focus-visible{outline:2px solid #ffffff!important;outline-offset:2px!important}
body ::selection{background:#c0c6ce!important;color:#000000!important}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto!important}body *,body *::before,body *::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}}
'''

def apply_ghost_black_sweep(root):
    """Perez 2026-12-31: black Ghost design (black/silver/white) on ALL pages.
    Design-only: injects one shared <style id="ghost-black"> before </head>,
    idempotent, runs last at deploy so it overrides atlas/mobile/inline styles.
    No content, href, SEO/meta, Analytics or form changes."""
    import os as _os, re as _re
    _style = '<style id="ghost-black">' + GHOST_BLACK_CSS + '</style>'
    for _base, _dirs, _files in _os.walk(root):
        _dirs[:] = [d for d in _dirs if d not in (".git", ".github", "notrack", "node_modules", "ghost")]
        for _name in _files:
            if not _name.endswith(".html") or _name.startswith("google"):
                continue
            _fp = _os.path.join(_base, _name)
            _h = open(_fp, encoding="utf-8", errors="replace").read()
            if "</head>" not in _h:
                continue
            _nh = _re.sub(r'<style id="ghost-black">.*?</style>', "", _h, flags=_re.S)
            _nh = _nh.replace("</head>", _style + "</head>", 1)
            if _nh != _h:
                open(_fp, "w", encoding="utf-8").write(_nh)


if __name__=='__main__':
    apply_logo_removal_sweep(os.getcwd()); apply_ghost_icons_sweep(os.getcwd()); apply_ghost_black_sweep(os.getcwd())
    print('westasia: logo removed, Ghost icons applied')
