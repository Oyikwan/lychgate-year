# Turns the one-file saga reader into an installable offline web app in this repo.
# Run: python3 -I tools/pwa.py "<path to The Lychgate Year - Saga.html>"
import sys,os,hashlib
from PIL import Image,ImageDraw,ImageFont
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=open(sys.argv[1],encoding='utf-8').read()
v=hashlib.sha1(s.encode()).hexdigest()[:10]  # new cache name per build, so phones pick up edits
head='<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="icon-192.png">\n<link rel="apple-touch-icon" href="icon-192.png">\n'
s=s.replace('<title>',head+'<title>',1)  # first <title> is the app's; the bible's sits later in a text script
reg="<script>if('serviceWorker' in navigator&&isSecureContext)navigator.serviceWorker.register('sw.js');</script>\n"
a,b=s.rsplit('</body>',1); s=a+reg+'</body>'+b  # last </body> is the app's
open(f'{R}/index.html','w',encoding='utf-8').write(s)
open(f'{R}/manifest.webmanifest','w').write('{"name":"The Lychgate Year","short_name":"Lychgate","start_url":"./","scope":"./","display":"standalone","background_color":"#141012","theme_color":"#141012","icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}]}\n')
open(f'{R}/sw.js','w').write(f"""// Keeps the app on the phone: serve from cache, refresh the cache in the background.
const C = 'lychgate-{v}', FILES = ['./', 'index.html', 'manifest.webmanifest', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', e => {{ e.waitUntil(caches.open(C).then(c => c.addAll(FILES))); self.skipWaiting(); }});
self.addEventListener('activate', e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k))))); self.clients.claim(); }});
self.addEventListener('fetch', e => {{
  if (e.request.method !== 'GET' || e.request.url.includes('/apps/')) return; // the phone apps are big and change: never cached
  e.respondWith(caches.match(e.request, {{ ignoreSearch: true }}).then(r => r || fetch(e.request).then(n => {{ if (n.ok && new URL(e.request.url).origin === location.origin) {{ const k = n.clone(); caches.open(C).then(c => c.put(e.request, k)); }} return n; }})));
}});
""")
for n in (192,512):
    im=Image.new('RGB',(n,n),'#141012'); d=ImageDraw.Draw(im)
    d.polygon([(n*.62,0),(n*.74,0),(n*.74,n*.72),(n*.68,n*.64),(n*.62,n*.72)],fill='#11806a')  # the ribbon
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',int(n*.5))
    d.text((n*.40,n*.52),'X',font=f,fill='#ece6dc',anchor='mm')
    im.save(f'{R}/icon-{n}.png')
print('built',v,len(s))
