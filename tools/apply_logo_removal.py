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


if __name__=='__main__':
    apply_logo_removal_sweep(os.getcwd()); apply_ghost_icons_sweep(os.getcwd())
    print('westasia: logo removed, Ghost icons applied')
