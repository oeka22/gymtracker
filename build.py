#!/usr/bin/env python3
"""Baut die Einzeldatei-App aus src/.

  python3 build.py            -> index.html (GitHub Pages / PWA, mit Manifest und Offline-Modus)
  python3 build.py --artifact -> dist/gymtracker-artifact.html (ohne PWA-Teile, z. B. für Claude)
"""
import sys, pathlib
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
out = app.replace('/*@I18N@*/', i18n)
out = out.replace('<!--@PWA_HEAD@-->', '' if artifact else PWA_HEAD)
out = out.replace('/*@PWA_JS@*/', '' if artifact else PWA_JS)
target = root / ('dist/gymtracker-artifact.html' if artifact else 'index.html')
target.parent.mkdir(exist_ok=True)
target.write_text(out, encoding='utf-8')
print('geschrieben:', target.relative_to(root))
