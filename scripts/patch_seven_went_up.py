#!/usr/bin/env python3
"""Publish SEVEN WENT UP — SIX CAME DOWN across the bilingual portfolio."""
from pathlib import Path
import re
import urllib.request
import sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
ASSET = ROOT / "assets/images/seven-went-up-front.jpg"
ASSET.parent.mkdir(parents=True, exist_ok=True)
IMAGE_URL = "https://images-na.ssl-images-amazon.com/images/P/B0HBJHR583.01._SCLZZZZZZZ_.jpg"
if not ASSET.exists() or ASSET.stat().st_size < 5000:
    req = urllib.request.Request(IMAGE_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as response:
        data = response.read()
    assert len(data) > 5000, "Amazon cover image download was unexpectedly small"
    ASSET.write_bytes(data)

EN = {
"title": "SEVEN WENT UP",
"subtitle": "SIX CAME DOWN",
"tag": "Literary mystery · Novel",
"deck": "On the last cable car up to a remote Swiss Alpine village, seven people board. At the top, only six are counted. The cabin is empty — and by morning, so is the house where Mira was meant to sleep.",
"p1": "The night before her mother’s funeral, with a storm closing in and the evening runs canceled, Mira Andenmatten rides the last cable car up to Selmatt with six people from the village where she grew up. At the valley station, the operator counts seven pairs of feet. At the top, the station attendant counts six. The cabin is empty. By morning, so is the house where Mira was meant to sleep.",
"p2": "Detective Simone Zurwerra comes up from Brig to a village that has already buried one Andenmatten. Fifteen years ago, Mira’s brother, Luca, died on a winter night in the mountains above Selmatt, and the six passengers on that last car were the friends who spent his final evening with him. Now each of them describes the ride in the same three words.",
"p3": "With the snow still falling and the gullies closed by avalanche danger, Simone must learn what was said in a cabin stopped above the valley, and what has gone unsaid in Selmatt for fifteen years.",
"tagline": "Up here everybody lies kindly.",
"format": "Kindle eBook",
"buy": "Buy on Amazon",
"covers": "Book cover",
"back": "Back to books",
"crumb": "Books",
"meta": "A literary psychological mystery set in the Swiss Alps. SEVEN WENT UP — SIX CAME DOWN by Bülent İmat.",
}
TR = {
"title": "SEVEN WENT UP",
"subtitle": "SIX CAME DOWN",
"tag": "Edebî gizem · Roman",
"deck": "İsviçre Alpleri’ndeki ücra bir dağ köyüne çıkan son teleferiğe yedi kişi biner. Zirvede yalnızca altı kişi sayılır. Kabin boştur; sabah olduğunda Mira’nın geceyi geçirmesi gereken ev de boş kalacaktır.",
"p1": "Annesinin cenazesinden bir gece önce, yaklaşan fırtına ve iptal edilen akşam seferleri arasında Mira Andenmatten, büyüdüğü köyden altı kişiyle birlikte Selmatt’a çıkan son teleferiğe biner. Vadi istasyonundaki görevli yedi çift ayak sayar. Zirvede istasyon görevlisi altı kişi sayar. Kabin boştur. Sabah olduğunda Mira’nın kalması gereken ev de boştur.",
"p2": "Dedektif Simone Zurwerra, daha önce bir Andenmatten’i toprağa vermiş olan köye Brig’den gelir. On beş yıl önce Mira’nın kardeşi Luca, Selmatt’ın yukarısındaki dağlarda kış gecesi hayatını kaybetmiştir. Son teleferikteki altı yolcu, onun son akşamını birlikte geçiren arkadaşlarıdır. Şimdi her biri o yolculuğu aynı üç kelimeyle anlatır.",
"p3": "Kar yağışı sürerken ve çığ tehlikesi nedeniyle dağ geçitleri kapalıyken Simone, vadinin üzerinde duran teleferik kabininde neler söylendiğini ve Selmatt’ta on beş yıldır nelerin söylenmeden kaldığını öğrenmek zorundadır.",
"tagline": "Yukarıda herkes nazikçe yalan söyler.",
"format": "Kindle e-kitap",
"buy": "Amazon’dan Satın Al",
"covers": "Kitap kapağı",
"back": "Kitaplara dön",
"crumb": "Kitaplar",
"meta": "İsviçre Alpleri’nde geçen edebî-psikolojik gizem romanı. Bülent İmat’ın SEVEN WENT UP — SIX CAME DOWN romanı.",
}

def read(path):
    return path.read_text(encoding="utf-8")
def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

def detail(lang):
    tr = lang == "tr"
    d = TR if tr else EN
    prefix = "../../" if tr else "../../"
    home = "../../"
    books = "../"
    image = "../../assets/images/seven-went-up-front.jpg"
    nav_apps = "../../apps/"
    nav_books = "../"
    nav_stories = "../../visual-stories/"
    nav_about = "../../about/"
    nav_contact = "../../contact/"
    nav_privacy = "../../privacy/"
    amazon = "https://www.amazon.com/dp/B0HBJHR583"
    label = "Ana Sayfa" if tr else "Home"
    skip = "Ana içeriğe geç" if tr else "Skip to main content"
    navaria = "Ana menü" if tr else "Main navigation"
    menu = "Menüyü aç" if tr else "Open navigation menu"
    theme = "Görünüm temasını değiştir" if tr else "Change colour theme"
    enurl = "../../books/seven-went-up-six-came-down/" if tr else "./"
    trurl = "./" if tr else "../../tr/books/seven-went-up-six-came-down/"
    enword, trword = ("EN","TR")
    footerline = "Uygulamalar. Kitaplar. Görsel Hikâyeler." if tr else "Apps. Books. Visual Stories."
    footer_nav = (f'<a href="{nav_apps}">Uygulamalar</a><a href="{nav_books}">Kitaplar</a><a href="{nav_stories}">Görsel Hikâyeler</a><a href="{nav_about}">Hakkımda</a><a href="{nav_contact}">İletişim</a><a href="{nav_privacy}">Gizlilik</a>' if tr else f'<a href="{nav_apps}">Apps</a><a href="{nav_books}">Books</a><a href="{nav_stories}">Visual Stories</a><a href="{nav_about}">About</a><a href="{nav_contact}">Contact</a><a href="{nav_privacy}">Privacy</a>')
    heading = "Yedi kişi çıktı. Altı kişi indi." if tr else "Seven boarded. Six were counted."
    eyebrow = "İSVİÇRE ALPLERİ’NDE GİZEM" if tr else "MYSTERY IN THE SWISS ALPS"
    intro = "Annesinin cenazesinden önceki gece başlayan, kayıp bir yolcu ve on beş yıllık bir sessizlik etrafında örülen psikolojik bir gizem." if tr else "A psychological mystery built around one missing passenger and fifteen years of silence, beginning on the night before a funeral."
    details = f"""
<section class="book-hero seven-book-hero">
  <div class="book-hero-copy">
    <span class="small-tag ink">{d['tag']}</span>
    <h1>{d['title']}</h1>
    <p class="book-subtitle">{d['subtitle']}</p>
    <p class="seven-book-kicker">{eyebrow}</p>
    <p class="book-deck">{d['deck']}</p>
    <div class="detail-actions"><a class="button button-primary" href="{amazon}" target="_blank" rel="noopener noreferrer">{d['buy']} <span aria-hidden="true">↗</span></a><a class="button button-outline" href="#book-cover">{d['covers']} <span aria-hidden="true">↓</span></a></div>
    <p class="soft-meta">Bülent İmat · {d['format']}</p>
  </div>
  <div class="book-hero-art"><img src="{image}" alt="SEVEN WENT UP — SIX CAME DOWN, book cover" fetchpriority="high"><span class="book-shadow" aria-hidden="true"></span></div>
</section>
<section class="section-space seven-book-synopsis">
  <div class="section-heading"><div><span class="section-kicker">{'KİTAP HAKKINDA' if tr else 'ABOUT THE NOVEL'}</span><h2>{heading}</h2></div><p>{intro}</p></div>
  <div class="seven-book-copy"><p>{d['p1']}</p><p>{d['p2']}</p><p>{d['p3']}</p><p class="seven-book-tagline">{d['tagline']}</p></div>
</section>
<section class="section-space" id="book-cover"><div class="section-heading"><div><span class="section-kicker">{'KAPAK TASARIMI' if tr else 'COVER ARTWORK'}</span><h2>{'Kitap kapağı' if tr else 'The book cover'}</h2></div><p>{'Yazar tarafından onaylanan kapak tasarımı.' if tr else 'The approved cover artwork for the novel.'}</p></div><div class="seven-cover-wrap"><img src="{image}" alt="SEVEN WENT UP — SIX CAME DOWN book cover" loading="lazy"></div></section>
<section class="section-space seven-buy-section" id="amazon-stores"><div><span class="section-kicker">{'YAYIN' if tr else 'PUBLISHED'}</span><h2>{'Kindle’da yayımlandı' if tr else 'Available on Kindle'}</h2><p>{'Kitabın Kindle sürümünü Amazon üzerinden inceleyebilir ve satın alabilirsin.' if tr else 'Discover and purchase the Kindle edition directly from Amazon.'}</p></div><a class="button button-primary" href="{amazon}" target="_blank" rel="noopener noreferrer">{d['buy']} <span aria-hidden="true">↗</span></a></section>
"""
    title = "SEVEN WENT UP — SIX CAME DOWN · Bülent İmat"
    page = f"""<!doctype html>
<html lang="{'tr' if tr else 'en'}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="color-scheme" content="light dark"><meta name="theme-color" content="#f5f7f8">
<title>{title}</title><meta name="description" content="{d['meta']}"><meta name="author" content="Bülent İmat"><meta property="og:type" content="book"><meta property="og:title" content="{title}"><meta property="og:description" content="{d['meta']}"><meta property="og:image" content="https://images-na.ssl-images-amazon.com/images/P/B0HBJHR583.01._SCLZZZZZZZ_.jpg"><meta property="og:site_name" content="Bülent İmat"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../../assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="../../assets/css/site.css"><link rel="stylesheet" href="../../assets/css/seven-book.css">
<link rel="alternate" hreflang="en" href="{enurl}"><link rel="alternate" hreflang="tr" href="{trurl}">
<script>try{{if(localStorage.getItem('bi-theme')==='dark'){{document.documentElement.dataset.theme='dark'}}}}catch(e){{}}</script>
</head><body>
<a class="skip-link" href="#main">{skip}</a>
<header class="site-header" id="top"><div class="header-inner container-wide">
<a class="brand" href="../../" aria-label="Bülent İmat — {label}"><span>BÜLENT İMAT</span><i aria-hidden="true"></i></a>
<nav class="main-nav" id="main-nav" aria-label="{navaria}"><a href="{nav_apps}">{'Uygulamalar' if tr else 'Apps'}</a><a href="{nav_books}" aria-current="page">{'Kitaplar' if tr else 'Books'}</a><a href="{nav_stories}">{'Görsel Hikâyeler' if tr else 'Visual Stories'}</a><a href="{nav_about}">{'Hakkımda' if tr else 'About'}</a><a href="{nav_contact}">{'İletişim' if tr else 'Contact'}</a></nav>
<div class="header-actions"><div class="lang-switch" aria-label="{'Dil seçimi' if tr else 'Language selector'}"><a href="{enurl}" lang="en" {'aria-current="true"' if not tr else ''}>EN</a><span aria-hidden="true">/</span><a href="{trurl}" lang="tr" {'aria-current="true"' if tr else ''}>TR</a></div><button class="icon-button theme-toggle" type="button" aria-label="{theme}" title="{theme}"><span class="theme-symbol" aria-hidden="true">◐</span></button><button class="icon-button menu-toggle" type="button" aria-controls="main-nav" aria-expanded="false" aria-label="{menu}"><span></span><span></span><span></span></button></div>
</div></header>
<main id="main" class="container-wide"><nav class="breadcrumbs" aria-label="Breadcrumb navigation"><a href="../../">{label}</a><span>/</span><a href="{nav_books}">{d['crumb']}</a><span>/</span><span aria-current="page">SEVEN WENT UP — SIX CAME DOWN</span></nav>
{details}
<p class="seven-back-link"><a href="{nav_books}">← {d['back']}</a></p>
</main>
<footer class="site-footer"><div class="container-wide footer-inner"><div class="footer-brand"><strong>BÜLENT İMAT</strong><p>{footerline}</p></div><nav aria-label="Footer navigation">{footer_nav}</nav><div class="footer-bottom"><span>© 2026 Bülent İmat. {'Tüm hakları saklıdır.' if tr else 'All rights reserved.'}</span><span>Switzerland · <a href="https://www.instagram.com/bulentimat/" target="_blank" rel="noopener noreferrer">Instagram ↗</a></span></div></div></footer>
<script defer src="../../assets/js/site.js"></script>
</body></html>"""
    dest = ROOT / ("tr/books/seven-went-up-six-came-down/index.html" if tr else "books/seven-went-up-six-came-down/index.html")
    write(dest, page)

def insert_after(text, marker, addition, label):
    assert marker in text, f"Missing marker for {label}"
    return text.replace(marker, marker + addition, 1)

# Detail pages first
detail("en")
detail("tr")

# Dedicated styles, preserving existing site theme and responsive layout.
css = r"""
.seven-book-hero{background:linear-gradient(125deg,#101e2b 0%,#1d3444 58%,#263c49 100%);color:#f2f4f4}
.seven-book-hero .book-subtitle{color:#d8a24c;font:clamp(22px,2.5vw,31px)/1.3 Georgia,serif;letter-spacing:.06em}
.seven-book-hero .small-tag.ink{color:#b8ddcf}
.seven-book-hero .book-deck,.seven-book-hero .soft-meta{color:#d0d9df}
.seven-book-kicker{margin-top:12px;color:#b8d0d8;font-size:11px;font-weight:800;letter-spacing:.2em}
.seven-book-hero .button-outline{border-color:rgba(255,255,255,.45);color:#f4f6f7}
.seven-book-hero .book-hero-art img{max-height:490px;max-width:min(100%,340px)}
.seven-book-copy{max-width:850px;margin:0 auto;padding:clamp(24px,4vw,48px);background:var(--panel);border:1px solid var(--line);border-radius:22px;box-shadow:var(--shadow)}
.seven-book-copy p{font:clamp(16px,1.5vw,19px)/1.85 Georgia,serif;color:var(--ink);margin:0 0 22px}
.seven-book-copy p:last-child{margin-bottom:0}
.seven-book-copy .seven-book-tagline{font-style:italic;text-align:center;color:var(--green);margin-top:34px}
.seven-cover-wrap{display:flex;justify-content:center;align-items:center;padding:32px;background:linear-gradient(145deg,var(--panel),var(--panel-soft));border:1px solid var(--line);border-radius:22px}
.seven-cover-wrap img{width:auto;max-width:min(100%,420px);max-height:650px;object-fit:contain;border-radius:3px;box-shadow:12px 18px 36px rgba(0,0,0,.22)}
.seven-buy-section{display:flex;justify-content:space-between;align-items:center;gap:24px;padding:32px 36px;border:1px solid var(--line);border-radius:22px;background:var(--panel)}
.seven-buy-section h2{font-size:clamp(25px,3vw,38px);margin:8px 0}
.seven-buy-section p{color:var(--muted);font-size:14px;margin:0}
.seven-back-link{margin:38px 0 12px;font-size:14px;font-weight:700}
.seven-back-link a{color:var(--green)}
.seven-book-list-card .book-list-image{background:linear-gradient(150deg,#101e2b,#293e4b)}
.seven-book-list-card .book-list-image img{max-height:310px}
.seven-book-list-card .small-tag{color:var(--green)}
.seven-book-list-card .button-primary{white-space:nowrap}
.seven-shop-card img{object-fit:contain;max-height:230px;background:#132431;padding:8px}
@media(max-width:760px){.seven-book-hero{background:linear-gradient(145deg,#101e2b,#263c49)}.seven-book-hero .book-hero-art img{max-height:365px}.seven-book-copy{padding:24px 21px}.seven-book-copy p{font-size:16px;line-height:1.75}.seven-buy-section{align-items:flex-start;flex-direction:column;padding:25px}.seven-cover-wrap{padding:18px}.seven-cover-wrap img{max-height:520px}}
"""
write(ROOT / "assets/css/seven-book.css", css)

# Add new first item to both Books catalogues.
for tr in (False, True):
    path = ROOT / ("tr/books/index.html" if tr else "books/index.html")
    doc = read(path)
    card = ('''<article class="book-list-card seven-book-list-card"><a href="seven-went-up-six-came-down/" class="book-list-image"><img src="../../assets/images/seven-went-up-front.jpg" alt="SEVEN WENT UP — SIX CAME DOWN, book cover" loading="lazy"></a><div class="book-list-content"><span class="small-tag">Edebî gizem · Kindle’da yayımlandı</span><h2>SEVEN WENT UP — SIX CAME DOWN</h2><p>İsviçre Alpleri’nde bir kış gecesi, son teleferiğe yedi kişi biner. Zirvede altı kişi sayılır. Kayıp bir yolcu, on beş yıllık bir sır ve fırtınanın kapattığı bir dağ köyü.</p><div class="book-list-actions"><a class="button button-primary" href="seven-went-up-six-came-down/">Kitabı incele <span aria-hidden="true">↗</span></a><a class="button button-outline" href="https://www.amazon.com/dp/B0HBJHR583" target="_blank" rel="noopener noreferrer">Amazon’dan Satın Al ↗</a></div></div></article>''' if tr else '''<article class="book-list-card seven-book-list-card"><a href="seven-went-up-six-came-down/" class="book-list-image"><img src="../assets/images/seven-went-up-front.jpg" alt="SEVEN WENT UP — SIX CAME DOWN, book cover" loading="lazy"></a><div class="book-list-content"><span class="small-tag">Literary mystery · Published on Kindle</span><h2>SEVEN WENT UP — SIX CAME DOWN</h2><p>On a winter night in the Swiss Alps, seven people board the last cable car. At the top, only six are counted. A missing passenger, a fifteen-year-old secret, and a mountain village sealed in by the storm.</p><div class="book-list-actions"><a class="button button-primary" href="seven-went-up-six-came-down/">Explore book <span aria-hidden="true">↗</span></a><a class="button button-outline" href="https://www.amazon.com/dp/B0HBJHR583" target="_blank" rel="noopener noreferrer">Buy on Amazon ↗</a></div></div></article>''')
    doc = insert_after(doc, '<section class="list-books">', "\n" + card + "\n", str(path))
    doc = doc.replace("AWOOO CHRONICLES and AWOOO: The Tale of a Husky", "SEVEN WENT UP — SIX CAME DOWN, AWOOO CHRONICLES and AWOOO: The Tale of a Husky")
    doc = doc.replace("AWOOO CHRONICLES ve AWOOO: The Tale of a Husky", "SEVEN WENT UP — SIX CAME DOWN, AWOOO CHRONICLES ve AWOOO: The Tale of a Husky")
    # Replace stale author-profile placeholders with verified author destinations.
    if tr:
        doc = doc.replace("Links to public author pages will appear here when the profiles and books are available.", "Amazon ve Goodreads yazar profillerime göz at.")
        doc = doc.replace("Amazon yazar sayfası, ilk Kindle kitabı herkese açıldığında bağlanacak.", "Amazon’daki tüm kitaplarımı ve yazar profilimi görüntüle.")
        doc = doc.replace("Apple Books availability is not confirmed. Distribution will depend on publishing rights and any current exclusivity terms.", "Goodreads’te kitaplarımı takip edebilir, yazar profilimi ziyaret edebilirsin.")
        doc = doc.replace('<span class="store-unavailable">Bağlantı yakında</span></div><div class="store-card"><span class="store-mark apple-book">▣</span><h3>Apple Books</h3>', '<a class="button button-outline" href="https://www.amazon.com/author/bulentimat" target="_blank" rel="noopener noreferrer">Amazon yazar sayfası ↗</a></div><div class="store-card"><span class="store-mark">goodreads</span><h3>Goodreads</h3>')
        doc = doc.replace('<span class="store-unavailable">Bağlantı yakında</span></div></div></section>', '<a class="button button-outline" href="https://www.goodreads.com/author/show/69755244.B_lent_mat" target="_blank" rel="noopener noreferrer">Goodreads yazar profili ↗</a></div></div></section>',1)
    else:
        doc = doc.replace("Links to public author pages will appear here when the profiles and books are available.", "Follow my books and author profiles on Amazon and Goodreads.")
        doc = doc.replace("The Amazon author page will be linked when the first public Kindle listing is available.", "Explore my books and author page on Amazon.")
        doc = doc.replace("An Apple Books author page will be added if the books become available there.", "Follow my author profile, books and reading updates on Goodreads.")
        doc = doc.replace('<span class="store-unavailable">Store link coming soon</span></div><div class="store-card"><span class="store-mark apple-book">▣</span><h3>Apple Books</h3>', '<a class="button button-outline" href="https://www.amazon.com/author/bulentimat" target="_blank" rel="noopener noreferrer">Amazon author page ↗</a></div><div class="store-card"><span class="store-mark">goodreads</span><h3>Goodreads</h3>')
        doc = doc.replace('<span class="store-unavailable">Store link coming soon</span></div></div></section>', '<a class="button button-outline" href="https://www.goodreads.com/author/show/69755244.B_lent_mat" target="_blank" rel="noopener noreferrer">Goodreads author profile ↗</a></div></div></section>',1)
    write(path, doc)

# Add the new book as the first book on both homepages.
for tr in (False, True):
    path = ROOT / ("tr/index.html" if tr else "index.html")
    doc = read(path)
    rel_img = "../assets/images/seven-went-up-front.jpg" if tr else "assets/images/seven-went-up-front.jpg"
    rel_detail = "books/seven-went-up-six-came-down/"
    title = "SEVEN WENT UP — SIX CAME DOWN"
    small = "EDEBÎ GİZEM · KINDLE" if tr else "LITERARY MYSTERY · KINDLE"
    card = f'''<a class="home-book seven-home-book" href="{rel_detail}"><span class="book-cover-frame"><img src="{rel_img}" alt="{title} — book cover" loading="lazy" width="380" height="586"></span><strong>{title}</strong><small>{small}</small></a>'''
    doc = insert_after(doc, '<div class="home-books">', "\n        " + card + "\n", str(path))
    write(path, doc)

# Add to Shop, first in the books row.
for tr in (False, True):
    path = ROOT / ("tr/shop/index.html" if tr else "shop/index.html")
    doc = read(path)
    img = "../../assets/images/seven-went-up-front.jpg" if tr else "../assets/images/seven-went-up-front.jpg"
    title = "SEVEN WENT UP — SIX CAME DOWN"
    card = (f'''<article class="shop-product seven-shop-card"><img src="{img}" alt="{title} — cover" loading="lazy\"><h3>{title}</h3><p>Kindle e-kitap</p><div class="shop-book-actions"><a class="button button-primary" href="https://www.amazon.com/dp/B0HBJHR583" target="_blank" rel="noopener noreferrer">Satın Al ↗</a><a class="button button-outline" href="../books/seven-went-up-six-came-down/">Kitap sayfası ↗</a></div></article>''' if tr else f'''<article class="shop-product seven-shop-card"><img src="{img}" alt="{title} — cover" loading="lazy\"><h3>{title}</h3><p>Kindle eBook</p><div class="shop-book-actions"><a class="button button-primary" href="https://www.amazon.com/dp/B0HBJHR583" target="_blank" rel="noopener noreferrer">Buy ↗</a><a class="button button-outline" href="../books/seven-went-up-six-came-down/">Book page ↗</a></div></article>''')
    marker = '<div class="shop-product-grid">'
    doc = insert_after(doc, marker, "\n      " + card + "\n", str(path))
    write(path, doc)

# Update home and catalogue page metadata/SEO.
for rel, desc in [
    ("index.html","Apps, books and visual stories by Bülent İmat, including the Alpine literary mystery SEVEN WENT UP — SIX CAME DOWN."),
    ("tr/index.html","Bülent İmat’ın uygulamaları, kitapları ve görsel hikâyeleri. SEVEN WENT UP — SIX CAME DOWN, İsviçre Alpleri’nde geçen bir gizem romanı."),
]:
    p=ROOT/rel; doc=read(p)
    doc=re.sub(r'<meta name="description" content="[^"]*">',f'<meta name="description" content="{desc}">',doc,count=1)
    write(p,doc)

# Replace stale author-profile placeholders with the two verified public profiles.
for tr in (False, True):
    path = ROOT / ("tr/books/index.html" if tr else "books/index.html")
    doc = read(path)
    start = doc.index('<section class="author-store-section section-space">')
    end = doc.index("</section>", start) + len("</section>")
    if tr:
        section = """<section class="author-store-section section-space"><div class="section-heading"><div><span class="section-kicker">YAYIN</span><h2>Yazar profilleri</h2></div><p>Kitaplarımı Amazon’da keşfet, Goodreads’te yazar profilimi takip et.</p></div><div class="store-grid"><div class="store-card"><span class="store-mark amazon-brand">amazon</span><h3>Amazon Author Central</h3><p>Amazon’daki kitaplarımı ve yazar sayfamı görüntüle.</p><a class="button button-outline" href="https://www.amazon.com/author/bulentimat" target="_blank" rel="noopener noreferrer">Amazon yazar sayfası ↗</a></div><div class="store-card"><span class="store-mark">goodreads</span><h3>Goodreads</h3><p>Goodreads’te kitaplarımı keşfet ve yazar profilimi takip et.</p><a class="button button-outline" href="https://www.goodreads.com/author/show/69755244.B_lent_mat" target="_blank" rel="noopener noreferrer">Goodreads yazar profili ↗</a></div></div></section>"""
    else:
        section = """<section class="author-store-section section-space"><div class="section-heading"><div><span class="section-kicker">PUBLISHING</span><h2>Author profiles</h2></div><p>Discover my books on Amazon and follow my author profile on Goodreads.</p></div><div class="store-grid"><div class="store-card"><span class="store-mark amazon-brand">amazon</span><h3>Amazon Author Central</h3><p>Explore my books and author page on Amazon.</p><a class="button button-outline" href="https://www.amazon.com/author/bulentimat" target="_blank" rel="noopener noreferrer">Amazon author page ↗</a></div><div class="store-card"><span class="store-mark">goodreads</span><h3>Goodreads</h3><p>Discover my books and follow my author profile on Goodreads.</p><a class="button button-outline" href="https://www.goodreads.com/author/show/69755244.B_lent_mat" target="_blank" rel="noopener noreferrer">Goodreads author profile ↗</a></div></div></section>"""
    doc = doc[:start] + section + doc[end:]
    write(path, doc)

# Assertions: both language versions and all key surfaces must contain the new title and ASIN.
for rel in ["index.html","tr/index.html","books/index.html","tr/books/index.html","shop/index.html","tr/shop/index.html","books/seven-went-up-six-came-down/index.html","tr/books/seven-went-up-six-came-down/index.html"]:
    doc=read(ROOT/rel)
    assert "SEVEN WENT UP" in doc and "B0HBJHR583" in doc or ("SEVEN WENT UP" in doc and "seven-went-up-six-came-down" in doc), f"Missing book from {rel}"
assert (ROOT/"assets/images/seven-went-up-front.jpg").stat().st_size > 5000
print("PASS: SEVEN WENT UP — SIX CAME DOWN added first on EN/TR home, Books and Shop; bilingual detail pages and Amazon purchase links created.")
