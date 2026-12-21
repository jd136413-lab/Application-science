# Visite la page d'essai des reflets sur le vrai site : captures et erreurs.
import base64, time
from playwright.sync_api import sync_playwright
S = 'https://jd136413-lab.github.io/Application-science/jouer/index.html?demo=reflets'
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader']); g = b.new_page(viewport={'width': 1100, 'height': 1000}, locale='fr-FR'); r = []
    g.on('response', lambda x: x.status >= 400 and r.append((x.status, x.url[:140])))
    g.on('console', lambda m: m.type == 'error' and r.append(('console', m.text[:200])))
    g.goto(S); g.wait_for_timeout(12000)
    for k, (x, y) in enumerate([(200, 300), (560, 760)]):
        g.mouse.move(x, y); g.wait_for_timeout(1500)
        print('IMG', 'v%d' % k, base64.b64encode(g.screenshot(type='jpeg', quality=50)).decode(), flush=True)
    for x in r[:15]: print('RATE', x)
    b.close()
