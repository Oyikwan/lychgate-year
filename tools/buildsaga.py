# One-file phone reader: Part One (90) + Part Two (90) + Corse Bible + glossary. Run: python3 -I buildsaga.py
import json,re,os
L='/mnt/project-files/lychgate'; R=f'{L}/out/rewrite2-build'; OUT=f'{L}/saga/The Lychgate Year - Saga.html'
def rd(p): return open(p,encoding='utf-8').read()
def jget(s,id_):
    tag=f'<script id="{id_}" type="application/json">'; a=s.index(tag)+len(tag); return json.loads(s[a:s.index('</script>',a)])
def sub1(s,o,n):
    assert s.count(o)==1,o; return s.replace(o,n)
files=[rd(f'{R}/The Lychgate Year {k} - Chapters {a}.html') for k,a in [(1,'01-30'),(2,'31-60'),(3,'61-90')]]
f3=files[2]
# Part One: chapters as already parsed by the Part One build
p1=sum((jget(s,'bookdata') for s in files),[])
# glossary: each file numbers chapters locally; take a term's first file that places it
gl=[]
for k,e in enumerate(jget(files[0],'glossdata')):
    g=dict(e)
    for n,s in enumerate(files):
        x=jget(s,'glossdata')[k]; assert x['t']==e['t']
        if x.get('f'):
            g['f']=x['f']+30*n; g['u']=(x['u']+30*n) if x.get('u') else x.get('u',0); break
    gl.append(g)
# Part Two: same parser as part2/tools/buildp2.py
def rec(raw):
    title='';items=[]
    for b in re.split(r'\n\s*\n',raw):
        b=b.strip()
        if not b: continue
        m=re.match(r'^##\s+(.*)$',b)
        if m and not title: title=m.group(1).strip(); continue
        if re.fullmatch(r'(---|\*\*\*|\* \* \*)',b): items.append(['b']); continue
        if b.startswith('>'): items.append(['q','\n'.join(re.sub(r'^>\s?','',l) for l in b.split('\n'))]); continue
        items.append(['p',b.replace('\n',' ').replace('\t',' ')])
    return {'t':title,'b':items}
p2=[rec(rd(f'{L}/part2/ch{i:02d}.md').replace('\r','')) for i in range(1,91)]
book=p1+p2; assert len(book)==180 and all(c['t'] and c['b'] for c in book)
# head: fonts + reader css from Part One file 3
a=f3.index('<style>'); fonts_end=f3.index('</style>',a)+8; FONTS=f3[a:fonts_end]; assert FONTS.count('@font-face')==10
c0=f3.index('<style>',fonts_end); CSS=f3[c0:f3.index('</style>',c0)+8]
JS=f3[f3.index('<script>\n{'):]; JS=JS[:JS.index('</script>')+9]
# bible: drop its own copy of the fonts; the app hands its fonts in when it opens the bible
bib=rd(f'{R}/The Corse Bible.html'); b0=bib.index('<style>'); b1=bib.index('</style>',b0)+8
assert bib[b0:b1].count('@font-face')==10; bib=bib[:b0]+'<style>/*FONTS*/</style>'+bib[b1:]
bib=bib.replace('</script','%%ENDSCRIPT%%')
# --- JS changes
JS=sub1(JS,"const KEY = 'lychgate-p1-3-mark', SIZE = 'lychgate-p1-size', REACH = 'lychgate-p1-3-reach';","const KEY = 'lychgate-saga-mark', SIZE = 'lychgate-saga-size', REACH = 'lychgate-saga-reach', BMARK = 'lychgate-saga-bible';\nconst P1 = 90, pn = i => i < P1 ? i + 1 : i + 1 - P1, pw = i => i < P1 ? 'One' : 'Two';")
JS=sub1(JS,"`<li><a href=","`${i === 0 || i === P1 ? `<li class=\"ph\">Part ${pw(i)}: ${i ? 'X: The Unbloomed' : 'X: The Dross'}</li>` : ''}<li><a href=")
JS=sub1(JS,"<span>${i + 1 + 60}</span>","<span>${pn(i)}</span>")
JS=sub1(JS,"You stopped in chapter ${numWord(mark.c + 1 + 60).toLowerCase()}","You stopped in Part ${pw(mark.c)}, chapter ${numWord(pn(mark.c)).toLowerCase()}")
JS=sub1(JS,"Chapter ${numWord(i + 1 + 60)}</p>","Part ${pw(i)} · Chapter ${numWord(pn(i))}</p>")
JS=sub1(JS,"${i === book.length - 1 ? '<p class=\"end\">End of Part One</p>' : ''}","${i === P1 - 1 ? '<p class=\"end\">End of Part One. Part Two, X: The Unbloomed, follows.</p>' : i === book.length - 1 ? '<p class=\"end\">End of Part Two</p>' : ''}")
assert '+ 60' not in JS
EXTRA=r"""
// Bible: kept as text, opened in a full-screen frame with the app's fonts
const bib = $('#bible'), bf = $('#bf');
function openBible() {
  if (!bf.srcdoc) {
    bf.srcdoc = document.getElementById('bibledata').textContent.replace(/%%ENDSCRIPT%%/g, '</scr' + 'ipt').replace('/*FONTS*/', document.getElementById('fonts').textContent);
    bf.onload = () => { const y = +store.get(BMARK) || 0, w = bf.contentWindow; w.scrollTo(0, y); let t; w.addEventListener('scroll', () => { clearTimeout(t); t = setTimeout(() => store.set(BMARK, Math.round(w.scrollY)), 300); }, { passive: true }); };
  }
  bib.hidden = false; document.body.classList.add('inbible'); $('#bx').focus();
}
function closeBible() { bib.hidden = true; document.body.classList.remove('inbible'); $('#bbtn').focus(); }
$('#bbtn').onclick = openBible; $('#cbbtn').onclick = openBible; $('#bx').onclick = closeBible;
addEventListener('keydown', e => { if (e.key === 'Escape' && !bib.hidden) closeBible(); });
// Save file: copy of everything this app keeps in the phone's storage, for backup or another device
$('#exp').onclick = () => {
  const d = {}; for (let k = 0; k < localStorage.length; k++) { const n = localStorage.key(k); if (n.startsWith('lychgate-saga-')) d[n] = localStorage.getItem(n); }
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([JSON.stringify({ app: 'lychgate-saga', saved: Date.now(), data: d })], { type: 'application/json' }));
  a.download = 'lychgate-save-' + new Date().toLocaleDateString('en-CA') + '.json'; document.body.append(a); a.click(); a.remove();
  $('#smsg').textContent = 'Save file downloaded.';
};
$('#imp').onchange = async e => {
  const f = e.target.files[0]; if (!f) return;
  try {
    const j = JSON.parse(await f.text());
    if (j.app !== 'lychgate-saga' || typeof j.data !== 'object') throw 0;
    for (const [k, v] of Object.entries(j.data)) if (k.startsWith('lychgate-saga-') && typeof v === 'string') localStorage.setItem(k, v);
    $('#smsg').textContent = 'Save loaded. Reopening your place…'; setTimeout(() => location.reload(), 600);
  } catch (x) { $('#smsg').textContent = 'That file isn\'t a Lychgate save.'; }
  e.target.value = '';
};
if (!(() => { try { localStorage.setItem('lychgate-saga-t', '1'); localStorage.removeItem('lychgate-saga-t'); return true; } catch (e) { return false; } })())
  $('#smsg').textContent = 'This browser won\'t let the page keep your place. Open the file in Chrome or Safari instead.';
"""
JS=sub1(JS,"try { history.scrollRestoration",EXTRA+"try { history.scrollRestoration")
JS=sub1(JS,"const inl = document.getElementById('glossdata');","const inl = document.getElementById('glossdata'); document.getElementById('nojs')?.remove();")
MORECSS="""<style>
nav li.ph{font:700 15px/1.2 "Cormorant Garamond",Georgia,serif;color:var(--blood);padding:14px 8px 4px;letter-spacing:.01em}
.tools{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}.tools button,.tools label{font:inherit;font-size:14px;min-height:44px;padding:8px 12px;border:1px solid var(--rule);border-radius:8px;background:var(--panel);color:var(--ink);cursor:pointer;display:inline-flex;align-items:center}
.tools input{position:absolute;opacity:0;width:1px;height:1px}.tools label:focus-within{outline:2px solid var(--glow)}
#smsg{font-size:13px;color:var(--soft);margin:0 0 8px;min-height:1em}
#bible{position:fixed;inset:0;z-index:50;background:var(--bg);display:flex;flex-direction:column}#bible[hidden]{display:none}
#bible header{background:var(--band);color:var(--chalk);display:flex;align-items:center;gap:12px;padding:6px max(12px,env(safe-area-inset-left)) 6px}
#bible header button{font:inherit;min-height:44px;padding:8px 14px;border:1px solid #ffffff40;border-radius:8px;background:none;color:var(--chalk);cursor:pointer}
#bible header b{font:700 20px/1 "Cormorant Garamond",Georgia,serif}
#bf{flex:1;border:0;width:100%;background:#fff}body.inbible{overflow:hidden}
#nojs{padding:24px;font:18px/1.5 Georgia,serif}
</style>"""
BODY=f"""<body>
<div id="nojs">This file needs a web browser to run. Open it in Chrome (Android) or Safari (iPhone), not in a mail preview or file viewer.</div>
<header class="cover">
  <div>
    <h1>The Lychgate Year</h1>
    <p class="sub">Part One, X: The Dross · Part Two, X: The Unbloomed</p>
    <p class="note">One hundred and eighty chapters and the Corse Bible, all in this one file, no internet needed. Your place, text size and glossary are saved on this device as you read. Small green numbers open a note on an unfamiliar word.</p>
  </div>
  <div class="card" id="card" aria-live="polite">
    <h2>Opening the register</h2>
    <p>Fetching the chapters.</p>
  </div>
</header>
<div class="bar" aria-hidden="true"><i id="prog"></i></div>
<div class="wrap">
  <nav aria-label="Chapters">
    <details id="toc" open>
      <summary>Chapters</summary>
      <div class="size"><span>Text size</span><button id="sm" aria-label="Smaller text">A−</button><button id="lg" aria-label="Larger text">A+</button></div>
      <button class="glb" id="glb" type="button">Glossary</button>
      <div class="tools"><button id="bbtn" type="button">The Corse Bible</button><button id="exp" type="button">Download save file</button><label>Load save file<input id="imp" type="file" accept=".json,application/json"></label></div>
      <p id="smsg" aria-live="polite"></p>
      <ol id="list"></ol>
    </details>
  </nav>
  <main>
    <article id="page"><p class="load" id="load">Loading the book…</p></article>
  </main>
</div>
<div id="gtip" role="dialog" aria-label="Glossary note" hidden></div>
<dialog id="gloss" aria-labelledby="gh">
  <header><h2 id="gh">Glossary</h2><button class="x" id="gx" type="button" aria-label="Close glossary">✕</button><input id="gq" type="search" placeholder="Find a word" aria-label="Find a word in the glossary"></header>
  <div id="glist"></div>
</dialog>
<div id="bible" role="dialog" aria-label="The Corse Bible" hidden><header><button id="bx" type="button">← Back to the book</button><b>The Corse Bible</b></header><iframe id="bf" title="The Corse Bible"></iframe></div>
"""
def jdump(x): return json.dumps(x,ensure_ascii=False).replace('</','<\\/')
DATA=(f'<script id="glossdata" type="application/json">{jdump(gl)}</script>\n'
      f'<script id="bookdata" type="application/json">{jdump(book)}</script>\n'
      f'<script id="bibledata" type="text/plain">{bib}</script>\n'
      f'<script id="fonts" type="text/plain">{FONTS[7:-8]}</script>\n')
HEAD=('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
      '<meta name="theme-color" content="#141012">\n<meta name="mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-capable" content="yes">\n<meta name="apple-mobile-web-app-title" content="Lychgate">\n'
      '<title>The Lychgate Year</title>\n')
# the card's "Corse Bible" shortcut is drawn by drawCard; add a second button there
JS=sub1(JS,'<button class="btn ghost" id="restart">Back to chapter one</button></div>`;','<button class="btn ghost" id="restart">Back to chapter one</button><button class="btn ghost" id="cbbtn">The Corse Bible</button></div>`;')
JS=sub1(JS,"$('#restart').onclick = () => open(0, null, true);\n}","$('#restart').onclick = () => open(0, null, true);\n  $('#cbbtn').onclick = openBible;\n}")
JS=sub1(JS,"<div class=\"row\"><button class=\"btn go\" id=\"resume\">Begin chapter one</button></div>`;","<div class=\"row\"><button class=\"btn go\" id=\"resume\">Begin chapter one</button><button class=\"btn ghost\" id=\"cbbtn\">The Corse Bible</button></div>`;")
JS=sub1(JS,"$('#resume').onclick = () => open(0, null, true);\n    return;","$('#resume').onclick = () => open(0, null, true);\n    $('#cbbtn').onclick = openBible;\n    return;")
JS=sub1(JS,"$('#bbtn').onclick = openBible; $('#cbbtn').onclick = openBible;","$('#bbtn').onclick = openBible;")
out=HEAD+FONTS+'\n'+CSS+'\n'+MORECSS+'\n</head>\n'+BODY+DATA+JS+'\n</body>\n</html>\n'
open(OUT,'w',encoding='utf-8').write(out)
print(OUT,round(len(out.encode())/1e6,2),'MB',len(book),'chapters',len(gl),'gloss',sum(len(' '.join(x[1] for x in c['b'] if len(x)>1).split()) for c in book),'words')
