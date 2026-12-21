# Visite le vrai site comme une personne sur téléphone : ouvre une pochette, écrit les erreurs et de petites captures.
import base64, collections
from playwright.sync_api import sync_playwright
S = 'https://jd136413-lab.github.io/Application-science/'
with sync_playwright() as p:
    b = p.chromium.launch(); g = b.new_page(viewport={'width': 390, 'height': 780}, locale='fr-FR')
    n = collections.Counter(); rates = []
    def rep(r):
        h = r.url.split('/')[2]; n[(h, r.status)] += 1
        if r.status >= 400: rates.append((r.status, r.url[:140]))
    g.on('response', rep); g.on('requestfailed', lambda r: rates.append(('échec', r.url[:140], r.failure)))
    g.on('console', lambda m: m.type == 'error' and rates.append(('console', m.text[:200])))
    def cap(nom):
        print('IMG', nom, base64.b64encode(g.screenshot(type='jpeg', quality=45)).decode(), flush=True)
    g.goto(S + 'jouer.html'); g.wait_for_timeout(9000); cap('jouer')
    g.mouse.click(300, 285); g.wait_for_timeout(2500); cap('collection')
    g.mouse.click(195, 520); g.wait_for_timeout(6000); cap('pochette')
    for y in (190, 190, 330, 330, 480):
        g.mouse.click(140 if y != 480 else 195, y); g.wait_for_timeout(700); g.mouse.click(250 if y != 480 else 195, y); g.wait_for_timeout(2500)
    g.wait_for_timeout(5000); cap('cartes')
    print(dict(n)); [print(r) for r in rates[:20]]
    b.close()
