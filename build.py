#!/usr/bin/env python3
"""Genera la web estática de Academia Piedralberche a partir de content/*.md.

Uso: python3 build.py  ->  crea la carpeta _site/

Formato de cada página (content/NN-nombre.md):
  Cabecera YAML entre líneas '---' con ruta, menu, titulo, orden, nivel, cabecera (imagen), epigrafe y lema (portada)
  y bloques: una lista donde cada elemento tiene 'tipo' (texto, aviso, boton, video, tarjetas, galeria o lado).
  Los textos usan Markdown sencillo: ## títulos, párrafos, listas con '- ', imágenes ![texto alternativo](/img/NNN.webp).
  Si una página no tiene 'bloques', se usa el cuerpo del archivo escrito con el formato antiguo de bloques ':::'.
"""
import os, re, html, json, shutil, glob

SITE = 'Academia Piedralberche'
DOMAIN = 'https://www.piedralberche.es'
OUT = '_site'
E = html.escape

try:
    import yaml
except ImportError:
    import subprocess, sys
    subprocess.run([sys.executable, '-m', 'pip', 'install', '--quiet', '--user', '--break-system-packages', 'pyyaml'], check=False)
    import yaml

def bloques_a_md(bloques):
    """Convierte la lista de bloques del editor visual al formato interno de ::: bloques."""
    out = []
    for b in bloques or []:
        t = b.get('tipo')
        if t == 'texto':
            out.append((b.get('contenido') or '').strip())
        elif t == 'aviso':
            out.append('::: aviso\n%s\n:::' % (b.get('contenido') or '').strip())
        elif t == 'boton':
            out.append('::: boton [%s](%s)' % (b.get('texto') or '', b.get('enlace') or ''))
        elif t == 'video':
            out.append('::: video %s' % (b.get('id') or '').strip())
        elif t == 'tarjetas':
            out.append('::: tarjetas\n%s\n:::' % '\n'.join('![](%s) | [%s](%s)' % (i.get('imagen') or '', i.get('titulo') or '', i.get('enlace') or '') for i in b.get('items') or []))
        elif t == 'galeria':
            out.append('::: galeria\n%s\n:::' % '\n'.join('![%s](%s) | %s' % (i.get('descripcion') or '', i.get('imagen') or '', i.get('pie') or '') for i in b.get('items') or []))
        elif t == 'lado':
            out.append('::: lado ![%s](%s)\n%s\n:::' % (b.get('descripcion') or '', b.get('imagen') or '', (b.get('contenido') or '').strip()))
    return '\n\n'.join(x for x in out if x)

def read_pages():
    pages = []
    for f in sorted(glob.glob('content/*.md')):
        raw = open(f, encoding='utf-8').read()
        m = re.match(r'---\n(.*?)\n---\n?(.*)', raw, re.S)
        meta = yaml.safe_load(m.group(1)) or {}
        meta = {k: ('' if v is None else v) for k, v in meta.items()}
        meta['orden'] = int(meta.get('orden', 0))
        meta['nivel'] = int(meta.get('nivel', 1))
        meta['body'] = bloques_a_md(meta['bloques']) if meta.get('bloques') else m.group(2)
        pages.append(meta)
    pages.sort(key=lambda p: p['orden'])
    return pages

SIZES = json.load(open('medidas.json')) if os.path.exists('medidas.json') else {}

def inline(t):
    t = re.sub(r'\\([\\`*_{}\[\]()#+.!|~<>-])', r'\1', t)
    t = E(t, quote=False)
    def link(m):
        txt, url = m.group(1), m.group(2)
        ext = url.startswith('http') and 'piedralberche.es' not in url
        return '<a href="%s"%s>%s</a>' % (E(url), ' rel="noopener"' if ext else '', txt)
    t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', t)
    return t.replace('\n', '<br>')

IMG = re.compile(r'!\[([^\]]*)\]\(([^)\s]+)\)')

def img_tag(alt, src, cls='', eager=False):
    w, h = SIZES.get(os.path.basename(src), (None, None))
    dims = ' width="%d" height="%d"' % (w, h) if w else ''
    return '<img src="%s" alt="%s"%s%s%s>' % (src, E(alt), dims, ' class="%s"' % cls if cls else '', '' if eager else ' loading="lazy" decoding="async"')

def blocks(md):
    lines = md.split('\n')
    out, i = [], 0
    para = []
    def flush():
        if para:
            out.append('<p>%s</p>' % inline('\n'.join(para)))
            para.clear()
    while i < len(lines):
        ln = lines[i].rstrip()
        s = ln.strip()
        if not s:
            flush(); i += 1; continue
        if s.startswith(':::'):
            flush()
            kind = s[3:].strip()
            if kind.startswith('boton'):
                m = re.search(r'\[(.+)\]\((\S+)\)', kind)
                out.append('<p class="boton"><a href="%s">%s</a></p>' % (E(m.group(2)), inline(m.group(1))))
                i += 1; continue
            if kind.startswith('video'):
                vid = kind.split()[1]
                out.append('<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/%s" title="Vídeo" loading="lazy" allow="encrypted-media; picture-in-picture" allowfullscreen></iframe></div>' % E(vid))
                i += 1; continue
            j = i + 1
            depth = 1
            while j < len(lines):
                t = lines[j].strip()
                if t == ':::':
                    depth -= 1
                    if depth == 0:
                        break
                elif t.startswith(':::') and not t[3:].strip().startswith(('boton', 'video')):
                    depth += 1
                j += 1
            inner = lines[i + 1:j]
            if kind.startswith('tarjetas'):
                cards = []
                for l in inner:
                    if '|' not in l: continue
                    im, cap = l.split('|', 1)
                    mi = IMG.search(im); ml = re.search(r'\[(.+?)\]\((\S+)\)', cap)
                    cards.append('<li><a href="%s">%s<span>%s</span></a></li>' % (E(ml.group(2)), img_tag('', mi.group(2)), inline(ml.group(1))))
                out.append('<ul class="tarjetas">%s</ul>' % ''.join(cards))
            elif kind.startswith('galeria'):
                figs = []
                for l in inner:
                    if '|' not in l: continue
                    im, cap = l.split('|', 1)
                    mi = IMG.search(im)
                    figs.append('<figure>%s<figcaption>%s</figcaption></figure>' % (img_tag(mi.group(1), mi.group(2)), inline(cap.strip())))
                out.append('<div class="galeria">%s</div>' % ''.join(figs))
            elif kind.startswith('lado'):
                mi = IMG.search(kind)
                out.append('<div class="lado"><figure>%s</figure><div>%s</div></div>' % (img_tag(mi.group(1), mi.group(2)), blocks('\n'.join(inner))))
            elif kind.startswith('aviso'):
                out.append('<aside class="aviso">%s</aside>' % blocks('\n'.join(inner)))
            i = j + 1; continue
        m = re.match(r'(#{2,4}) (.+)', s)
        if m:
            flush()
            lvl = len(m.group(1))
            text = m.group(2)
            ident = re.sub(r'[^\w]+', '-', text.lower()).strip('-')[:60]
            out.append('<h%d id="%s">%s</h%d>' % (lvl, E(ident), inline(text), lvl))
            i += 1; continue
        if re.match(r'([-*+] |\d+\. )', s):
            flush()
            tag = 'ul' if re.match(r'[-*+] ', s) else 'ol'
            items = []
            while i < len(lines) and re.match(r'([-*+] |\d+\. )', lines[i].strip()):
                items.append('<li>%s</li>' % inline(re.sub(r'^([-*+] |\d+\. )', '', lines[i].strip())))
                i += 1
            out.append('<%s>%s</%s>' % (tag, ''.join(items), tag)); continue
        if s in ('---', '***', '* * *', '___'):
            flush(); out.append('<hr>'); i += 1; continue
        mi = IMG.fullmatch(s)
        if mi:
            flush(); out.append('<figure class="lamina">%s</figure>' % img_tag(mi.group(1), mi.group(2))); i += 1; continue
        para.append(s); i += 1
    flush()
    return '\n'.join(out)

def plain(md):
    t = re.sub(r':::.*', '', md)
    t = IMG.sub('', t)
    t = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', t)
    t = re.sub(r'[#*>|]', '', t)
    paras = [p.strip() for p in t.split('\n\n') if len(p.strip()) > 60]
    s = re.sub(r'\s+', ' ', paras[0] if paras else '')
    return s if len(s) <= 158 else s[:155].rsplit(' ', 1)[0] + '…'

def tree(pages):
    for p in pages:
        cands = [q for q in pages if q is not p and q['ruta'] != '/' and p['ruta'].startswith(q['ruta'])]
        p['padre'] = max(cands, key=lambda q: len(q['ruta'])) if cands else None
    for p in pages:
        p['hijos'] = [q for q in pages if q.get('padre') is p]

def nav_html(pages, current):
    chain = set()
    c = current
    while c:
        chain.add(c['ruta']); c = c.get('padre')
    def li(p):
        cur = ' aria-current="page"' if p is current else ''
        sub = ''
        if p['hijos']:
            open_ = ' open' if p['ruta'] in chain else ''
            sub = '<details%s><summary><span class="vh">Abrir %s</span></summary><ul>%s</ul></details>' % (open_, E(p['menu']), ''.join(li(h) for h in p['hijos']))
        return '<li><a href="%s"%s>%s</a>%s</li>' % (p['ruta'], cur, E(p['menu']), sub)
    top = [p for p in pages if p['padre'] is None]
    return '<ul>%s</ul>' % ''.join(li(p) for p in top)

FONTS = 'https://fonts.googleapis.com/css2?family=Alegreya:ital,wght@0,400;0,500;0,700;1,400;1,500&family=IM+Fell+English:ital@0;1&family=IM+Fell+English+SC&display=swap'

def page_html(p, pages):
    is_home = p['ruta'] == '/'
    title = '%s: rol en vivo de Imago Larp' % SITE if is_home else '%s: %s' % (p['titulo'], SITE)
    desc = p.get('descripcion') or plain(p['body'])
    crumbs = []
    c = p.get('padre')
    while c:
        crumbs.insert(0, '<a href="%s">%s</a>' % (c['ruta'], E(c['menu']))); c = c.get('padre')
    body = blocks(p['body'])
    if is_home:
        head = '''<header class="portada">
 %s
 <div class="portada-texto">
  <h1>Academia<br>Piedralberche</h1>
  <p class="epigrafe">%s</p>
  <p class="lema">%s</p>
 </div>
</header>''' % (img_tag('', p['cabecera'], 'portada-img', eager=True), E(p.get('epigrafe', '')), E(p.get('lema', '')))
    else:
        ban = '<figure class="banda">%s</figure>' % img_tag('', p['cabecera'], eager=True) if p.get('cabecera') else ''
        head = '<header class="cab">%s<h1>%s</h1></header>%s' % ('<p class="miga">%s</p>' % ' / '.join(crumbs) if crumbs else '', E(p['titulo']), ban)
    return '''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{domain}{ruta}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{domain}{ruta}">
<meta property="og:type" content="website">
<meta property="og:locale" content="es_ES">
{ogimg}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="{fonts}" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
</head>
<body{bodycls}>
<a class="salto" href="#contenido">Saltar al contenido</a>
<div class="barra">
 <a class="marca" href="/">Academia Piedralberche</a>
 <button class="abrir-indice" aria-expanded="false" aria-controls="indice">Índice</button>
</div>
<div class="marco">
 <nav id="indice" class="indice" aria-label="Índice del sitio">
  {nav}
 </nav>
 <main id="contenido">
  {head}
  <div class="texto">
{body}
  </div>
 </main>
</div>
<footer class="pie">
 <p>Academia Piedralberche es un evento de <strong>Imago Larp</strong>.</p>
 <p><a href="mailto:imagolarp@gmail.com">imagolarp@gmail.com</a></p>
 <p><a href="/dinámicas/código-de-conducta/">Código de conducta</a></p>
</footer>
<script>
(function(){{var b=document.querySelector('.abrir-indice'),n=document.getElementById('indice');b.addEventListener('click',function(){{var o=n.classList.toggle('abierto');b.setAttribute('aria-expanded',o)}});}})();
</script>
</body>
</html>
'''.format(title=E(title), desc=E(desc), domain=DOMAIN, ruta=p['ruta'], fonts=FONTS,
           ogimg=('<meta property="og:image" content="%s%s">' % (DOMAIN, p['cabecera'])) if p.get('cabecera') else '',
           bodycls=' class="inicio"' if is_home else '', nav=nav_html(pages, p), head=head, body=body)

def main():
    pages = read_pages()
    tree(pages)
    shutil.rmtree(OUT, ignore_errors=True)
    for p in pages:
        d = os.path.join(OUT, p['ruta'].strip('/'))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(page_html(p, pages))
    # /inicio era la portada en Google Sites
    os.makedirs(os.path.join(OUT, 'inicio'), exist_ok=True)
    open(os.path.join(OUT, 'inicio', 'index.html'), 'w').write('<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><title>%s</title><link rel="canonical" href="%s/"><meta http-equiv="refresh" content="0; url=/"></head><body><p><a href="/">Ir a la portada</a></p></body></html>\n' % (SITE, DOMAIN))
    home = pages[0]
    nf = dict(home, ruta='/404.html', titulo='Página no encontrada', body='Esta dirección no lleva a ninguna página. Vuelve a la [portada](/) o busca en el índice.', cabecera=None, padre=None)
    html404 = page_html(dict(nf, ruta='/404.html'), pages).replace('<body class="inicio">', '<body>')
    open(os.path.join(OUT, '404.html'), 'w').write(html404)
    shutil.copytree('assets', os.path.join(OUT, 'assets'))
    shutil.copytree('img', os.path.join(OUT, 'img'), ignore=shutil.ignore_patterns('*.json'))
    open(os.path.join(OUT, 'CNAME'), 'w').write('www.piedralberche.es\n')
    open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nSitemap: %s/sitemap.xml\n' % DOMAIN)
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % ''.join('  <url><loc>%s%s</loc></url>\n' % (DOMAIN, p['ruta']) for p in pages))
    print('Generadas %d páginas en %s/' % (len(pages), OUT))

if __name__ == '__main__':
    main()
