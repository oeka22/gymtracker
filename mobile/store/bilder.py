#!/usr/bin/env python3
"""Erzeugt Screenshots (App Store 1320x2868, Google Play 1080x1920), Vorstellungsgrafik und Icon aus mobile/www.
Aufruf: python3 bilder.py ZIELORDNER [Sprache …] (vorher `npm run sync` in mobile/, braucht Playwright)."""
import base64, functools, http.server, pathlib, sys, threading
from playwright.sync_api import sync_playwright
here = pathlib.Path(__file__).resolve().parent
www, out = here.parent / 'www', pathlib.Path(sys.argv[1])
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(www)))
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://127.0.0.1:{srv.server_port}/'
CAP = {
 'de': ['Dein Training auf einen Blick', 'Satz für Satz geführt', 'Pausen starten von selbst', 'Fertige Pläne für jedes Niveau', 'Sieh, wie du stärker wirst'],
 'en': ['Your training at a glance', 'Guided set by set', 'Rests start by themselves', 'Ready-made plans for every level', 'See yourself get stronger'],
 'tr': ['Antrenmanın tek bakışta', 'Set set rehberlik', 'Dinlenme kendiliğinden başlar', 'Her seviyeye hazır planlar', 'Güçlendiğini gör'],
 'es': ['Tu entreno de un vistazo', 'Te guía serie a serie', 'Los descansos empiezan solos', 'Planes listos para cada nivel', 'Mira cómo ganas fuerza'],
 'ar': ['تمرينك في لمحة', 'إرشاد مجموعة بمجموعة', 'تبدأ الراحة تلقائياً', 'خطط جاهزة لكل مستوى', 'شاهد قوتك تزداد'],
}
LOC = {'de': 'de-DE', 'en': 'en-GB', 'tr': 'tr-TR', 'es': 'es-ES', 'ar': 'ar'}
b64 = lambda b: 'data:image/png;base64,' + base64.b64encode(b).decode()
with sync_playwright() as p:
    b = p.chromium.launch()
    for lang, caps in CAP.items():
        if sys.argv[2:] and lang not in sys.argv[2:]: continue
        for store, W, H_, vw, vh in (('appstore', 1320, 2868, 412, 800), ('googleplay', 1080, 1920, 412, 640)):
            cx = b.new_context(viewport={'width': vw, 'height': vh}, device_scale_factor=3, locale=LOC[lang])
            pg = cx.new_page(); pg.goto(BASE); pg.wait_for_timeout(400)
            js = pg.evaluate
            pg.select_option('#langSel', lang)
            js("location.hash='daten'"); pg.wait_for_timeout(100)
            js("document.querySelector('[data-act=demo]').click()"); pg.wait_for_timeout(2900)
            js("location.hash='training'"); pg.wait_for_timeout(300)
            shots = []
            def snap(): js('scrollTo(0,0)'); js('document.fonts.ready.then(()=>1)'); pg.wait_for_timeout(250); shots.append(pg.screenshot())
            snap()
            js("document.querySelector('[data-act=start][data-id]').click()"); pg.wait_for_timeout(200)
            js("document.querySelector('[data-act=wdone]').click()"); pg.wait_for_timeout(200); snap()
            js("document.querySelector('[data-act=gdone]').click()"); pg.wait_for_timeout(9000); snap()
            js("location.hash='plaene'"); pg.wait_for_timeout(200)
            js("document.querySelector('.timer').style.visibility='hidden'"); snap()
            js("location.hash='statistik'"); pg.wait_for_timeout(500); snap()
            cx.close()
            d = out / store / lang; d.mkdir(parents=True, exist_ok=True)
            fr = b.new_page(viewport={'width': W, 'height': H_}); fr.goto(BASE + 'fonts.css')
            k = W / 1320
            for i, (s, c) in enumerate(zip(shots, caps), 1):
                top = 470 if store == 'appstore' else 330
                iw = min(W - 150 * k, (H_ - top - 60) * vw / vh)
                fr.set_content(f'''<base href="{BASE}"><link rel="stylesheet" href="{BASE}fonts.css"><body dir="{'rtl' if lang == 'ar' else 'ltr'}" style="margin:0;background:#212428;overflow:hidden">
<h1 style="margin:0;height:{top}px;display:flex;align-items:center;justify-content:center;text-align:center;padding:0 {90 * k}px;box-sizing:border-box;color:#f3f2ee;font:700 {124 * k}px/1.08 'Barlow Condensed','Noto Sans Arabic';text-wrap:balance">{c}</h1>
<img src="{b64(s)}" style="display:block;margin:0 auto;width:{iw}px;border-radius:{44 * k}px;box-shadow:0 0 0 {5 * k}px #3b3f45">''')
                fr.evaluate('document.fonts.ready.then(()=>1)'); fr.wait_for_timeout(150)
                fr.screenshot(path=str(d / f'{i}.png'))
            fr.close()
        print(lang)
    icon = (here.parents[1] / 'icons/icon.svg').read_text()
    g = out / 'googleplay'; g.mkdir(parents=True, exist_ok=True)
    fr = b.new_page(viewport={'width': 512, 'height': 512})
    fr.set_content('<style>*{margin:0}svg{display:block}</style>' + icon.replace('rx="112"', '')); fr.screenshot(path=str(g / 'icon-512.png'))
    fr.set_viewport_size({'width': 1024, 'height': 500}); fr.goto(BASE + 'fonts.css')
    fr.set_content(f'<link rel="stylesheet" href="{BASE}fonts.css"><body style="margin:0;background:#212428;display:flex;flex-direction:column;align-items:center;justify-content:center;height:500px"><div style="width:420px;height:190px;overflow:hidden;position:relative"><div style="position:absolute;top:-115px;width:420px">{icon.replace("<svg", "<svg width=420")}</div></div><div style="font:700 120px/1.1 Barlow Condensed;color:#f3f2ee">Gym<span style="color:#ff5d62">Tracker</span></div>')
    fr.evaluate('document.fonts.ready.then(()=>1)'); fr.wait_for_timeout(200); fr.screenshot(path=str(g / 'vorstellungsgrafik-1024x500.png'))
    b.close()
