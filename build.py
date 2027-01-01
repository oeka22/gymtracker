#!/usr/bin/env python3
"""Baut die Einzeldatei-App aus src/.

  python3 build.py            -> index.html (GitHub Pages / PWA, mit Manifest und Offline-Modus)
  python3 build.py --mobile   -> mobile/www/ (Android-/iOS-App: native Brücke, Schriften lokal; vorher `npm ci` in mobile/)
  python3 build.py --artifact -> dist/gymtracker-artifact.html (ohne PWA-Teile, z. B. für Claude)
"""
import json, re, shutil, sys, pathlib
root = pathlib.Path(__file__).parent
app = (root / 'src/app.html').read_text(encoding='utf-8')
i18n = (root / 'src/i18n.js').read_text(encoding='utf-8')
PWA_HEAD = '''<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#212428">
<link rel="icon" href="icons/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="GymTracker">'''
PWA_JS = "if('serviceWorker' in navigator&&location.protocol==='https:'&&!window.claude)navigator.serviceWorker.register('sw.js').catch(()=>{});"
artifact = '--artifact' in sys.argv


def build_mobile():
    mob = root / 'mobile'
    www, mods = mob / 'www', mob / 'node_modules'
    version = json.loads((mob / 'package.json').read_text(encoding='utf-8'))['version']
    shutil.rmtree(www, ignore_errors=True)
    (www / 'fonts').mkdir(parents=True)
    # Schriften liegen in der App: offline nutzbar und keine Verbindung zu Google
    css = ''
    for fam, name, weights, subsets in (
            ('barlow', 'Barlow', (400, 500, 600, 700), ('latin-ext', 'latin')),
            ('barlow-condensed', 'Barlow Condensed', (600, 700), ('latin-ext', 'latin')),
            ('noto-sans-arabic', 'Noto Sans Arabic', (400, 600, 700), ('arabic',))):
        src = mods / '@fontsource' / fam
        shutil.copy(src / 'LICENSE', www / 'fonts' / f'{fam}-LICENSE.txt')
        for w in weights:
            for sub in subsets:
                f = f'{fam}-{sub}-{w}-normal.woff2'
                shutil.copy(src / 'files' / f, www / 'fonts' / f)
                rng = UNICODE[sub]
                css += f"@font-face{{font-family:'{name}';font-weight:{w};font-display:swap;src:url(fonts/{f}) format('woff2');unicode-range:{rng}}}\n"
    (www / 'fonts.css').write_text(css)
    shutil.copy(mods / '@capacitor/core/dist/capacitor.js', www / 'capacitor.js')
    native = (mob / 'src/native.js').read_text(encoding='utf-8').replace('@VERSION@', version)
    (www / 'native.js').write_text(native, encoding='utf-8')
    page = app.replace('/*@I18N@*/', i18n).replace('/*@PWA_JS@*/', '')
    page = re.sub(r'<link [^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>\n', '', page)
    page = page.replace('initial-scale=1">', 'initial-scale=1, viewport-fit=cover">', 1)
    page = page.replace('<!--@PWA_HEAD@-->', '<link rel="stylesheet" href="fonts.css">\n<script src="capacitor.js"></script>\n<script src="native.js"></script>')
    assert 'fonts.googleapis' not in page and 'viewport-fit=cover' in page
    (www / 'index.html').write_text(page, encoding='utf-8')
    print('geschrieben: mobile/www, Version', version)


UNICODE = {
    'latin': 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD',
    'latin-ext': 'U+0100-0130,U+0132-0151,U+0154-02BA,U+02BD-02C5,U+02C7-02CC,U+1E00-1E9F,U+1EF2-1EFF,U+20A0-20AB,U+20AD-20C0',
    'arabic': 'U+0600-06FF,U+0750-077F,U+0870-088E,U+0890-0891,U+0897-08E1,U+08E3-08FF,U+200C-200E,U+2010-2011,U+204F,U+2E41,U+FB50-FDFF,U+FE70-FEFC',
}
if '--mobile' in sys.argv:
    build_mobile()
    sys.exit()
out = app.replace('/*@I18N@*/', i18n)
out = out.replace('<!--@PWA_HEAD@-->', '' if artifact else PWA_HEAD)
out = out.replace('/*@PWA_JS@*/', '' if artifact else PWA_JS)
target = root / ('dist/gymtracker-artifact.html' if artifact else 'index.html')
target.parent.mkdir(exist_ok=True)
target.write_text(out, encoding='utf-8')
print('geschrieben:', target.relative_to(root))
