#!/usr/bin/env python3
"""Normalize bilingual book catalogues and homepage book cards."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
formats = {
    "SEVEN WENT UP — SIX CAME DOWN": "Kindle eBook · Paperback",
    "AWOOO CHRONICLES": "Kindle eBook · Paperback",
    "AWOOO: The Tale of a Husky": "Kindle eBook · Paperback",
}

# Full Books catalogue: format-only labels, matching one-line title treatment,
# and an accurate count in both languages.
for rel in ("books/index.html", "tr/books/index.html"):
    path = root / rel
    html = path.read_text(encoding="utf-8")
    tr = rel.startswith("tr/")
    html = html.replace(
        "Two original books, two different voices — both inspired by a special bond and a life in motion.",
        "Three original books, three different voices — inspired by a special bond, a life in motion and the mysteries of the Swiss Alps."
    )
    html = html.replace(
        "İki özgün kitap, iki farklı anlatıcı sesi. Her ikisi de özel bir bağdan ve hareket hâlindeki bir yaşamdan ilham alıyor.",
        "Üç özgün kitap, üç farklı anlatıcı sesi. Özel bir bağdan, hareket hâlindeki bir yaşamdan ve İsviçre Alpleri’nin gizemlerinden ilham alıyor."
    )
    html = re.sub(
        r'(<meta name="description" content=")[^"]*(")',
        lambda m: m.group(1) + (
            "Discover three original books by Bülent İmat, including SEVEN WENT UP — SIX CAME DOWN and two AWOOO novels."
            if not tr else
            "Bülent İmat’ın üç özgün kitabını keşfedin: SEVEN WENT UP — SIX CAME DOWN ve iki AWOOO romanı."
        ) + m.group(2),
        html, count=1
    )
    html = re.sub(
        r'(<meta property="og:description" content=")[^"]*(")',
        lambda m: m.group(1) + (
            "Discover three original books by Bülent İmat, including SEVEN WENT UP — SIX CAME DOWN and two AWOOO novels."
            if not tr else
            "Bülent İmat’ın üç özgün kitabını keşfedin: SEVEN WENT UP — SIX CAME DOWN ve iki AWOOO romanı."
        ) + m.group(2),
        html, count=1
    )
    for title, label in formats.items():
        pattern = re.compile(r'(<article class="book-list-card[^"]*"(?:(?!</article>).)*?</article>)', re.S)
        matches = list(pattern.finditer(html))
        found = False
        for match in matches:
            card = match.group(1)
            if title not in card:
                continue
            card2, n = re.subn(
                r'(<div class="book-list-content">\s*)<span class="(?:small-tag|book-format-label)[^"]*">.*?</span>',
                lambda m: m.group(1) + f'<span class="book-format-label">{label}</span>',
                card, count=1, flags=re.S
            )
            assert n == 1, f"Could not normalize format label for {title} in {rel}"
            # Remove an accidental duplicate format paragraph from earlier builds.
            card2 = re.sub(r'<p class="book-format-label">.*?</p>', "", card2, flags=re.S)
            html = html[:match.start()] + card2 + html[match.end():]
            found = True
            break
        assert found, f"Book not found: {title} in {rel}"
    path.write_text(html, encoding="utf-8")

# Homepage Books panel: all three titles use the same compact size, fit on one
# line, and show only their actual Kindle/Paperback formats below.
for rel in ("index.html", "tr/index.html"):
    path = root / rel
    html = path.read_text(encoding="utf-8")
    start = html.index('<div class="home-books">')
    end = html.index("</div>", start)
    # The first closing div is the container's closing tag only if no nested
    # divs are present; cards contain spans, strong and small only.
    panel = html[start:end + len("</div>")]
    cards = re.findall(r'<a class="home-book[^"]*"[^>]*>.*?</a>', panel, re.S)
    assert len(cards) == 3, f"Expected exactly 3 homepage book cards in {rel}, got {len(cards)}"
    normalized = []
    for card in cards:
        title_match = re.search(r'<strong>(.*?)</strong>', card, re.S)
        assert title_match, f"Missing homepage book title in {rel}"
        title = re.sub(r'\s+', ' ', title_match.group(1)).strip()
        label = formats.get(title)
        assert label, f"Unexpected homepage book title: {title} in {rel}"
        card = re.sub(r'<small>.*?</small>', f'<small>{label}</small>', card, count=1, flags=re.S)
        normalized.append(card)
    for old, new in zip(cards, normalized):
        panel = panel.replace(old, new, 1)
    html = html[:start] + panel + html[end + len("</div>"):]
    path.write_text(html, encoding="utf-8")

css = root / "assets/css/site.css"
styles = """
/* Book catalogue: consistent single-line titles and format-only metadata. */
.list-books .book-list-content h2{
  font-size:clamp(11px,1.7vw,13px);
  line-height:1.3;
  letter-spacing:.025em;
  white-space:nowrap;
  text-align:center;
}
.list-books .book-format-label{
  display:block;
  margin:8px 0 0;
  color:var(--muted);
  font-size:12px;
  line-height:1.4;
  text-align:center;
  font-weight:500;
}
/* Homepage: identical compact title sizing and one-line titles for all books. */
.home-book strong{
  display:block;
  width:100%;
  max-width:100%;
  font-size:11px;
  line-height:1.2;
  letter-spacing:-.025em;
  white-space:nowrap;
  overflow:visible;
}
.home-book small{
  display:block;
  min-height:1.4em;
  font-size:11px;
  line-height:1.3;
  color:var(--muted);
}
@media(max-width:760px){
  .list-books .book-list-content h2{font-size:11px;letter-spacing:0}
  .list-books .book-format-label{font-size:11px}
  .home-book strong{font-size:clamp(8px,2.15vw,9px);letter-spacing:-.035em}
  .home-book small{font-size:10px}
}
"""
base = css.read_text(encoding="utf-8")
marker = "/* Homepage: identical compact title sizing and one-line titles for all books. */"
if marker not in base:
    css.write_text(base + "\n" + styles, encoding="utf-8")

# Fail the deployment if either language has stale copy or descriptive labels.
for rel in ("books/index.html", "tr/books/index.html"):
    html = (root / rel).read_text(encoding="utf-8")
    assert "Three original books" in html or "Üç özgün kitap" in html, f"Stale book count in {rel}"
for rel in ("index.html", "tr/index.html"):
    html = (root / rel).read_text(encoding="utf-8")
    panel = html.split('<div class="home-books">', 1)[1].split("</div>", 1)[0]
    assert panel.count('<a class="home-book') == 3, f"Homepage book count mismatch in {rel}"
    for forbidden in ("LITERARY MYSTERY", "EDEBÎ GİZEM", "A NOVEL"):
        assert forbidden not in panel, f"Stale homepage book descriptor {forbidden} in {rel}"
    assert not re.search(r'<small>\s*The Tale of a Husky\s*</small>', panel), f"Stale Husky descriptor in {rel}"
    assert panel.count("<small>") == 3, f"Missing format labels in {rel}"
print("PASS: EN/TR Books catalogues show three books; homepage shows three one-line titles with format-only labels.")

# Shared book-detail and catalogue design, applied after all book generators.
slugs = ("seven-went-up-six-came-down", "awooo-chronicles", "awooo-the-tale-of-a-husky")
for lang in ("", "tr/"):
    tr = bool(lang)
    folder = root / lang / "books"
    template = (folder / slugs[2] / "index.html").read_text(encoding="utf-8")
    for slug in slugs:
        page = folder / slug / "index.html"
        doc = page.read_text(encoding="utf-8")
        seven = slug == slugs[0]
        asin = "B0HBJHR583" if seven else "B0HSP3CDBF"
        if seven:
            doc = doc.replace('book-hero seven-book-hero', 'book-hero')
            doc = re.sub(r'<p class="seven-book-kicker">.*?</p>', '', doc, flags=re.S)
            cover = re.search(r'<section class="section-space" id="book-cover">.*?</section>', doc, re.S).group()
            gallery = re.search(r'<section class="section-space" id="book-covers">.*?</section>', template, re.S).group()
            gallery = re.sub(r'<figure class="cover-card">(?:(?!</figure>).)*?husky-back\.webp(?:(?!</figure>).)*?</figure>', '', gallery, flags=re.S)
            gallery = gallery.replace('husky-front.webp','seven-went-up-front.jpg').replace('AWOOO: The Tale of a Husky','SEVEN WENT UP — SIX CAME DOWN').replace('book-tale','book-seven')
            gallery = re.sub(r'<h2>.*?</h2>', '<h2>'+('Ön kapak' if tr else 'Front cover')+'</h2>', gallery, count=1)
            gallery = re.sub(r'</h2></div><p>.*?</p>', '</h2></div><p>'+('Kapak görselini inceleyin.' if tr else 'Select the cover to examine it.')+'</p>', gallery, count=1, flags=re.S)
            doc = doc.replace(cover, gallery)
            preview = '<section class="section-space preview-section" id="read-preview"><div class="section-heading"><div><span class="section-kicker">'+('ÖNİZLEME' if tr else 'EXCLUSIVE PREVIEW')+'</span><h2>'+('Kitaba ilk bakış' if tr else 'A first look inside')+'</h2></div><p>'+('Amazon ürün sayfasında mevcutsa okuma örneğini açabilirsiniz.' if tr else 'Visit the Amazon product page to read a sample when available.')+'</p></div><div class="pdf-toolbar"><div><strong>SEVEN WENT UP — SIX CAME DOWN</strong><small>Amazon</small></div><a class="button button-primary compact" href="https://www.amazon.com/dp/B0HBJHR583" target="_blank" rel="noopener noreferrer">'+('Amazon’da incele' if tr else 'View on Amazon')+' ↗</a></div></section>'
            doc = doc.replace(gallery, gallery + preview)
            store = re.search(r'<section class="section-space"><div class="section-heading">(?:(?!</section>).)*?id="amazon-stores".*?</section>', template, re.S).group()
            store = re.sub(r'/dp/B0[A-Z0-9]+', '/dp/'+asin, store)
            doc = re.sub(r'<section class="section-space seven-buy-section".*?</section>', lambda m:store, doc, flags=re.S)
            lightbox = re.search(r'<div class="lightbox" id="lightbox".*?(?=<script)', template, re.S)
            if lightbox and 'id="lightbox"' not in doc:
                doc = doc.replace('</body>', lightbox.group().strip()+'</body>')
            for cssname in ('kindle-stores.css','book-actions.css'):
                if cssname not in doc:
                    doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/css/'+cssname+'"></head>')
        actions = '<div class="detail-actions standard-book-actions"><a class="button button-outline" href="#read-preview">'+('Örnek oku' if tr else 'Read a sample')+' ↓</a><a class="button button-outline" href="#book-covers">'+('Kapakları gör' if tr else 'View covers')+' ↓</a><a class="button button-primary book-buy-cta" href="#amazon-stores">'+('Satın al' if tr else 'Buy on Amazon')+' ↓</a></div>'
        doc = re.sub(r'<div class="detail-actions">.*?</div>', lambda m:actions, doc, count=1, flags=re.S)
        doc = re.sub(r'<p class="soft-meta">.*?</p>', '<p class="soft-meta">'+('Yazar: ' if tr else 'By ')+'Bülent İmat · Kindle eBook · Paperback</p>', doc, count=1, flags=re.S)
        doc = re.sub(r'(?:\.\./)+assets/', '/assets/', doc)
        for anchor in ('read-preview','book-covers','amazon-stores'):
            assert 'id="'+anchor+'"' in doc, (page,anchor)
        doc = doc.replace('</head>', '<link rel="stylesheet" href="/assets/css/book-standard.css?v=1"></head>')
        page.write_text(doc, encoding="utf-8")
    catalog = folder / "index.html"
    doc = catalog.read_text(encoding="utf-8")
    for slug in slugs:
        pattern = r'<article class="book-list-card[^"]*"(?:(?!</article>).)*?</article>'
        def update_card(m):
            card=m.group()
            if 'href="'+slug+'/"' not in card: return card
            actions='<div class="book-list-actions standard-catalog-actions"><a class="button button-outline" href="'+slug+'/">'+('Kitabı keşfet' if tr else 'Explore book')+' ↗</a><a class="button button-outline" href="'+slug+'/#read-preview">'+('Örnek oku' if tr else 'Read a sample')+' ↓</a><a class="button button-primary" href="'+slug+'/#amazon-stores">'+('Satın al' if tr else 'Buy on Amazon')+' ↓</a></div>'
            return re.sub(r'<div class="book-list-actions">.*?</div>',lambda x:actions,card,flags=re.S)
        doc=re.sub(pattern,update_card,doc,flags=re.S)
    doc=doc.replace('</head>','<link rel="stylesheet" href="/assets/css/book-standard.css?v=1"></head>')
    catalog.write_text(doc,encoding="utf-8")
(root/'assets/css/book-standard.css').write_text("""
.standard-book-actions,.standard-catalog-actions{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;width:100%}
.standard-book-actions>a,.standard-catalog-actions>a{margin:0!important;justify-content:center;text-align:center;white-space:normal;min-height:46px}
.standard-book-actions>a:last-child,.standard-catalog-actions>a:last-child{grid-column:1/-1}
#read-preview,#book-covers,#amazon-stores{scroll-margin-top:110px}
.book-list-content .standard-catalog-actions{margin-top:20px}
.book-hero .book-hero-art img{object-fit:contain}
@media(min-width:900px){.standard-book-actions,.standard-catalog-actions{grid-template-columns:repeat(3,minmax(0,1fr))}.standard-book-actions>a:last-child,.standard-catalog-actions>a:last-child{grid-column:auto}}
""",encoding="utf-8")
print("PASS: shared bilingual book detail and catalogue actions")


# Final shared book template: original cover artwork and a public 12-page excerpt.
# Only the two covers and excerpt are in this archive, never the full book.
import hashlib
import io
import urllib.request
import zipfile
asset_url = "https://d2ol7oe51mr4n9.cloudfront.net/user_3Lum1zJjO96eiqJljGZPc2qT8El/c3a21e09-fd9f-4e32-881d-8d1b5f33b79c.zip"
req = urllib.request.Request(asset_url, headers={"User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=60) as response:
    archive = response.read()
assert hashlib.sha256(archive).hexdigest() == "8c15aad6060a9b936712027fbbc73206887fa0004f9a963f5de9b6b33138bdaa"
with zipfile.ZipFile(io.BytesIO(archive)) as z:
    assert set(z.namelist()) == {"front.webp", "back.webp", "preview.pdf"}
    for src, dest in (
        ("front.webp", "assets/images/seven-went-up-front.webp"),
        ("back.webp", "assets/images/seven-went-up-back.webp"),
        ("preview.pdf", "assets/previews/seven-went-up-preview.pdf"),
    ):
        p = root / dest
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(z.read(src))

title = "SEVEN WENT UP — SIX CAME DOWN"
def get_section(doc, anchor):
    return re.search(r'<section\b[^>]*id="' + anchor + r'"[^>]*>.*?</section>', doc, re.S).group()
def store_section(doc):
    return re.search(r'<section class="section-space"><div class="section-heading">(?:(?!</section>).)*?id="amazon-stores".*?</section>', doc, re.S).group()

for lang in ("", "tr/"):
    tr = bool(lang)
    folder = root / lang / "books"
    template = (folder / slugs[2] / "index.html").read_text(encoding="utf-8")
    for slug in slugs:
        page = folder / slug / "index.html"
        doc = page.read_text(encoding="utf-8")
        if slug == slugs[0]:
            gallery = get_section(template, "book-covers")
            gallery = gallery.replace("husky-front.webp", "seven-went-up-front.webp").replace("husky-back.webp", "seven-went-up-back.webp").replace("AWOOO: The Tale of a Husky", title).replace("book-tale", "book-seven")
            doc = doc.replace(get_section(doc, "book-covers"), gallery)
            preview = get_section(template, "read-preview")
            preview = preview.replace("awooo-the-tale-of-a-husky-preview.pdf", "seven-went-up-preview.pdf").replace("AWOOO: The Tale of a Husky", title)
            preview = re.sub(r'<small>PDF.*?</small>', '<small>PDF · 12 '+('sayfa' if tr else 'pages')+'</small>', preview, count=1)
            desc = ("Bu önizleme, kapak dâhil PDF’nin ilk 12 sayfasını içerir. Kitabın tamamı burada yayımlanmamaktadır." if tr else "This preview contains the first 12 pages of the PDF, including the cover. The complete book is not hosted here.")
            preview = re.sub(r'</h2></div><p>.*?</p>', '</h2></div><p>'+desc+'</p>', preview, count=1, flags=re.S)
            doc = doc.replace(get_section(doc, "read-preview"), preview)
            # Adopt the exact existing site header, footer, language switch and gallery scripts.
            for tag in ("header", "footer"):
                pattern = r'<'+tag+r'\b[^>]*>.*?</'+tag+r'>'
                common = re.search(pattern, template, re.S).group().replace(slugs[2], slugs[0])
                doc, n = re.subn(pattern, lambda m: common, doc, count=1, flags=re.S)
                assert n == 1, (page, tag)
            # Match the existing stylesheet stack and retain only the new synopsis styling.
            links = re.findall(r'<link rel="stylesheet"[^>]*>', template)
            doc = re.sub(r'<link rel="stylesheet"[^>]*>', '', doc)
            doc = doc.replace('</head>', ''.join(links)+'<link rel="stylesheet" href="/assets/css/seven-book.css?v=2"></head>')
            doc = re.sub(r'<script defer src="[^"]*site\.js[^"]*"></script>', lambda m: re.search(r'<script defer src="[^"]*site\.js[^"]*"></script>', template).group(), doc, count=1)
            # Use identical gallery lightbox markup and its initialization order.
            lightbox = re.search(r'<div class="lightbox" id="lightbox".*?(?=<script)', template, re.S).group().strip()
            doc = re.sub(r'<div class="lightbox" id="lightbox".*?(?=</body>|<script)', '', doc, flags=re.S)
            doc = doc.replace('<script defer src="/assets/js/site.js', lightbox+'\n<script defer src="/assets/js/site.js', 1)
            doc = doc.replace('seven-went-up-front.jpg', 'seven-went-up-front.webp')
            doc = re.sub(r'(<meta property="og:image" content=")[^"]*(")', r'\1https://bulentimat.ch/assets/images/seven-went-up-front.webp\2', doc, count=1)
            assert doc.count('id="lightbox"') == 1
            assert doc.count('class="gallery-trigger"') == 2
            assert 'seven-went-up-preview.pdf#view=FitH' in doc
            assert 'PDF · 12 ' in doc
        # Standardize marketplace headings and copy, while keeping existing book-specific links.
        store = store_section(doc)
        common = store_section(template)
        links = re.findall(r'<a class="amazon-market-link"[^>]*href="([^"]+)"', store)
        common_links = re.findall(r'<a class="amazon-market-link"[^>]*href="([^"]+)"', common)
        assert len(links) == len(common_links) == 13, (page, len(links), len(common_links))
        index = iter(links)
        common = re.sub(r'(<a class="amazon-market-link"[^>]*href=")[^"]+(")', lambda m:m.group(1)+next(index)+m.group(2), common)
        doc = doc.replace(store, common)
        doc = doc.replace("book-standard.css?v=1", "book-standard.css?v=2")
        page.write_text(doc, encoding="utf-8")
    # Update all surfaces to use the supplied original artwork rather than the Amazon thumbnail.
    for rel in ("index.html", "books/index.html", "shop/index.html"):
        page = root / lang / rel
        doc = page.read_text(encoding="utf-8").replace("seven-went-up-front.jpg","seven-went-up-front.webp")
        page.write_text(doc,encoding="utf-8")
    print("PASS: shared full book page template, covers, preview and 13 marketplaces:", lang or "EN")

# Retain the same typography, card dimensions and responsive actions in all book pages.
css = root / "assets/css/book-standard.css"
css.write_text(css.read_text(encoding="utf-8") + """
.preview-section .pdf-toolbar{border-radius:20px 20px 0 0}
.book-hero .book-hero-art img{object-fit:contain}
.covers-grid .cover-card img{object-fit:contain}
[data-theme=dark] .amazon-market-link{background:var(--panel-soft,#1d303b);color:var(--ink,#e7eef1);border-color:var(--line)}
[data-theme=dark] .amazon-market-link .amazon-market-copy strong,[data-theme=dark] .amazon-market-link .amazon-market-arrow{color:var(--ink,#e7eef1)}
[data-theme=dark] .amazon-market-link .amazon-market-copy small{color:var(--muted,#b3c3ce)}
""",encoding="utf-8")


# 2026-11-29 portfolio audit: shared purchase routes, editorial feature and SEO.
from html import escape
from xml.etree.ElementTree import Element, SubElement, tostring
import os

site_url = "https://bulentimat.ch"
audit_css = """
.audit-feature{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.65fr);align-items:center;gap:clamp(18px,4vw,44px);margin:18px 0;padding:clamp(18px,4vw,34px);border:1px solid var(--line);border-radius:24px;background:var(--panel)}
.audit-feature img{display:block;max-width:100%;width:210px;max-height:340px;object-fit:contain;border-radius:5px;margin:auto;box-shadow:0 12px 26px #0003}
.audit-feature h2{font-size:clamp(22px,3.2vw,34px);line-height:1.15;margin:8px 0 12px}
.audit-feature p{line-height:1.65;margin:0 0 18px}
.audit-feature .button{white-space:normal;text-align:center}
.audit-market-actions{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:12px 0 6px;width:100%;align-items:center}
.audit-market-actions .button{justify-content:center;text-align:center;min-height:44px;padding:10px 12px;white-space:normal}
.audit-market-actions .audit-other{grid-column:1/-1;font-size:13px;text-align:center;color:var(--green);text-underline-offset:3px;padding:6px}
.audit-excerpt{max-width:770px;margin:20px auto 28px;background:var(--panel);border:1px solid var(--line);border-radius:20px;padding:clamp(18px,4vw,36px)}
.audit-excerpt p{font:clamp(16px,1.5vw,19px)/1.75 Georgia,serif;margin:0 0 14px}
.audit-excerpt .section-kicker{margin-bottom:15px;display:block}
.audit-excerpt .button{font-family:inherit}
.audit-film{margin:20px 0;padding:24px;border:1px solid var(--line);border-radius:20px;background:var(--panel)}
.audit-film h2{margin:8px 0 12px}
.audit-film p{margin:0 0 18px}
.audit-shop-links{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;align-items:center;margin:12px 0}
.audit-shop-links .button{font-size:12px;min-height:44px;padding:9px 10px}
.audit-shop-links .audit-other{font-size:12px}
.home-hero .home-hero-navigation{max-width:480px}
@media(max-width:500px){.audit-feature{grid-template-columns:minmax(0,1fr) minmax(0,1.6fr);gap:14px;padding:17px}.audit-feature h2{font-size:19px}.audit-feature p{font-size:13px}.audit-feature .button{font-size:12px;padding:10px}.audit-feature .section-kicker{font-size:10px}.audit-market-actions{gap:8px}}
@media(max-width:340px){.audit-feature{grid-template-columns:1fr}.audit-feature img{max-height:230px}}
"""
def put(page, doc):
    page.write_text(doc, encoding="utf-8")
def load(page):
    return page.read_text(encoding="utf-8")
def attach_audit_css(doc):
    if 'portfolio-audit.css' not in doc:
        doc = doc.replace('</head>','<link rel="stylesheet" href="/assets/css/portfolio-audit.css?v=20261129"></head>',1)
    return doc
def section_with_id(doc, anchor):
    return re.search(r'<section\b[^>]*id="'+anchor+r'"[^>]*>.*?</section>',doc,re.S).group()
def marketplace_links(doc):
    links = re.findall(r'<a class="amazon-market-link"[^>]*href="([^"]+)"',doc)
    assert len(links)==13, len(links)
    us = next(x for x in links if re.match(r'https://www\.amazon\.com/',x))
    uk = next(x for x in links if re.match(r'https://www\.amazon\.co\.uk/',x))
    return us,uk
def quick_stores(us,uk,other,tr,cls="audit-market-actions"):
    return ('<div class="'+cls+'"><a class="button button-primary" href="'+escape(us,quote=True)+'" target="_blank" rel="noopener noreferrer">Amazon US ↗</a>'
            '<a class="button button-outline" href="'+escape(uk,quote=True)+'" target="_blank" rel="noopener noreferrer">Amazon UK ↗</a>'
            '<a class="audit-other" href="'+other+'">'+('Diğer mağazalar' if tr else 'Other stores')+' ↓</a></div>')

for lang in ("","tr/"):
    tr = bool(lang)
    base = root / lang
    home = base / "index.html"
    doc = load(home)
    # Two discovery actions; the new novel has a prominent editorial feature.
    actions = '<div class="hero-cta home-hero-navigation"><a class="button button-primary" href="books/">'+('Kitapları keşfet' if tr else 'Explore books')+' ↗</a><a class="button button-ghost" href="apps/">'+('Uygulamaları keşfet' if tr else 'Explore apps')+' ↗</a></div>'
    doc,n = re.subn(r'<div class="hero-cta home-hero-navigation">.*?</div>',lambda _:actions,doc,count=1,flags=re.S)
    assert n==1,home
    intro = ('İsviçre’de yaşayan bir yazar ve uygulama geliştiricisiyim. Alp gizemleri ve Güney’den ilham alan hikâyeler yazıyor, İsviçre Alpleri’ni keşfetmek için iPhone uygulamaları geliştiriyorum.' if tr else 'I’m Bülent İmat, a writer and app developer based in Switzerland. I write Alpine mysteries and stories inspired by my husky, Güney, and build iPhone apps for exploring the Swiss Alps.')
    a = doc.index('<div class="hero-cta home-hero-navigation">')
    p = doc.rfind('<p',0,a)
    end = doc.find('</p>',p)
    if p>=0 and end<a:
        doc = doc[:p]+re.sub(r'>.*?</p>',lambda _: '>'+intro+'</p>',doc[p:end+4],count=1,flags=re.S)+doc[end+4:]
    detail = 'books/seven-went-up-six-came-down/'
    feature = ('<section class="audit-feature" aria-labelledby="featured-novel-title"><a href="'+detail+'"><img src="/assets/images/seven-went-up-front.webp" alt="SEVEN WENT UP — SIX CAME DOWN" loading="lazy"></a><div>'
               '<span class="section-kicker">'+('YENİ ROMAN' if tr else 'LATEST NOVEL')+'</span><h2 id="featured-novel-title"><a href="'+detail+'">SEVEN WENT UP — SIX CAME DOWN</a></h2><p>'+('Son teleferiğe yedi kişi biner; zirvede yalnızca altı kişi sayılır.' if tr else 'Seven board the last cable car. At the top, only six are counted.')+'</p><a class="button button-primary" href="'+detail+'">'+('Kitabı incele' if tr else 'Explore the book')+' ↗</a></div></section>')
    marker='<section class="author-profile-strip"'
    assert doc.count(marker)==1,home
    put(home,attach_audit_css(doc.replace(marker,feature+marker,1)))

    # Direct purchase links are derived from each book's existing regional links.
    destinations={}
    for slug in slugs:
        page=base/"books"/slug/"index.html"
        doc=load(page)
        us,uk=marketplace_links(doc)
        destinations[slug]=(us,uk)
        seven=slug==slugs[0]
        sample=('Örnek oku' if tr else 'Read a sample') if seven else ('Önsözü oku' if tr else 'Read the foreword')
        actions=('<div class="detail-actions standard-book-actions"><a class="button button-outline" href="#read-preview">'+sample+' ↓</a><a class="button button-outline" href="#book-covers">'+('Kapakları gör' if tr else 'View covers')+' ↓</a></div>'+quick_stores(us,uk,'#amazon-stores',tr))
        doc,n=re.subn(r'<div class="detail-actions standard-book-actions">.*?</div>',lambda _:actions,doc,count=1,flags=re.S)
        assert n==1,page
        if seven:
            preview=section_with_id(doc,'read-preview')
            excerpt=('<div class="audit-excerpt"><span class="section-kicker">'+('BÖLÜM 1 · FEET · İNGİLİZCE ÖRNEK' if tr else 'CHAPTER 1 · FEET')+'</span><p lang="en">Franziska Imstepf wanted the gusts read to her twice, so Elias read them twice. Since the summer, the operations manager had liked to hear most things from him a second time.</p><p lang="en">“Fifty-six at the tower. Sixty-one at the top.”</p><p lang="en">“Sixty-one.” He heard her pen, wherever she was running the storm from tonight. “Trend?”</p><p lang="en">“Up.”</p><a class="button button-primary" href="/assets/previews/seven-went-up-preview.pdf" target="_blank" rel="noopener noreferrer">'+('Örneği okumaya devam et' if tr else 'Continue the sample')+' ↗</a></div>')
            preview=preview.replace('<div class="pdf-toolbar">',excerpt+'<div class="pdf-toolbar">',1)
            doc=doc.replace(section_with_id(doc,'read-preview'),preview)
        # Keep format information consistent with the author's last confirmed label.
        doc=doc.replace('Store links will be activated when the book is available in the relevant store.','Choose your Amazon marketplace. Edition availability may vary.')
        doc=doc.replace('Available on Amazon Kindle','Kindle eBook · Paperback')
        put(page,attach_audit_css(doc))

    catalog=base/"books/index.html"
    doc=load(catalog)
    for slug in slugs:
        def card_edit(m):
            card=m.group()
            if 'href="'+slug+'/"' not in card:return card
            label=('Örnek oku' if tr else 'Read a sample') if slug==slugs[0] else ('Önsözü oku' if tr else 'Read the foreword')
            card=re.sub(r'(<a[^>]*href="'+re.escape(slug)+r'/#read-preview"[^>]*>).*?</a>',lambda x:x.group(1)+label+' ↓</a>',card,count=1,flags=re.S)
            if slug==slugs[1]:
                card=re.sub(r'(<h2>AWOOO CHRONICLES</h2><p>).*?</p>',lambda x:x.group(1)+('Bir Sibirya kurdunun alışılmadık anlatımıyla özgürlük, kar, inatçılık ve duyulma arzusu üzerine deneysel bir roman.' if tr else 'An unconventional novel of freedom, snow and stubbornness, told in the distinctive voice of a Siberian Husky.')+'</p>',card,count=1,flags=re.S)
            return card
        doc=re.sub(r'<article class="book-list-card[^"]*"(?:(?!</article>).)*?</article>',card_edit,doc,flags=re.S)
    put(catalog,attach_audit_css(doc))

    shop=base/"shop/index.html"
    doc=load(shop)
    books=section_with_id(doc,'books')
    def shop_card(m):
        card=m.group()
        slug=next((s for s in slugs if '/'+s+'/' in card or 'href="../books/'+s+'/' in card),None)
        if not slug:return card
        card=re.sub(r'(</h3>)<p>.*?</p>',r'\1<p>Kindle eBook · Paperback</p>',card,count=1,flags=re.S)
        us,uk=destinations[slug]
        other='../books/'+slug+'/#amazon-stores'
        actions=quick_stores(us,uk,other,tr,'audit-shop-links')+'<a class="button button-outline" href="../books/'+slug+'/">'+('Kitap sayfası' if tr else 'Book page')+' ↗</a>'
        card=re.sub(r'<div class="shop-book-actions">.*?</div>',lambda _: '<div class="shop-book-actions">'+actions+'</div>',card,count=1,flags=re.S)
        return card
    edited=re.sub(r'<article class="shop-product[^"]*"(?:(?!</article>).)*?</article>',shop_card,books,flags=re.S)
    edited=re.sub(r'<div class="shop-platform-note">.*?</div>','',edited,flags=re.S)
    assert edited.count('Kindle eBook · Paperback')==3,shop
    put(shop,attach_audit_css(doc.replace(books,edited)))

    privacy=base/"privacy/index.html"
    doc=load(privacy)
    if tr:
        doc=re.sub(r'<p>Yalnızca yazarın izin verdiği PDF bölümleri yayımlanır:.*?</p>','<p>Yalnızca yazarın yayımlanmasına izin verdiği kısa PDF örnekleri sunulur. Kitapların tam sürümleri sitede bulunmaz.</p>',doc,flags=re.S)
    else:
        doc=re.sub(r'<p>Only author-approved PDF excerpts are publicly hosted:.*?</p>','<p>Only short PDF excerpts approved by the author are publicly hosted. Complete books are not hosted on this website.</p>',doc,flags=re.S)
    put(privacy,doc)

    alpine=base/"apps/swiss-alpine-routes/index.html"
    doc=load(alpine)
    doc=doc.replace('Swiss Alpine Routes, Swiss Alpine Routes uygulamasının Türkçe dil seçeneğidir.','İsviçre Rotam, Swiss Alpine Routes’un Türkçe adıdır. Uygulama İngilizce ve Türkçe kullanılabilir.')
    doc=doc.replace('One app for Switzerland. Swiss Alpine Routes is the Turkish localization, not a separate product.','One app for Switzerland, available in English and Turkish. İsviçre Rotam is the Turkish name of Swiss Alpine Routes.')
    if tr:doc=doc.replace('Official app website','Resmî siteyi aç')
    put(alpine,doc)

    gentian=base/"apps/gentian/index.html"
    doc=load(gentian)
    # Use the existing unlettered Swiss Alpine landscape, retaining original artwork elsewhere.
    doc=re.sub(r'(<section class="app-hero"><img src=")[^"]+(" alt=")[^"]+(")',lambda m:m.group(1)+'/assets/images/hero-alps.webp'+m.group(2)+('İsviçre Alpleri' if tr else 'Swiss Alpine landscape')+m.group(3),doc,count=1)
    put(gentian,doc)

    stories=base/"visual-stories/index.html"
    doc=load(stories)
    # User-supplied direct film URL; do not label an unrelated image as a film still.
    film=('<section class="audit-film"><span class="section-kicker">'+('ÖNE ÇIKAN FİLM' if tr else 'FEATURED FILM')+'</span><h2>'+('Görsel bir hikâye' if tr else 'A visual story')+'</h2><p>'+('Instagram’da filmin tamamını izleyin.' if tr else 'Watch the film directly on Instagram.')+'</p><a class="button button-primary" href="https://www.instagram.com/reel/DgTgxzXI6fG/" target="_blank" rel="noopener noreferrer">'+('Filmi izle' if tr else 'Watch the film')+' ↗</a></section>')
    # Insert immediately after the first hero section.
    start=doc.index('<main')
    end=doc.index('</section>',start)+len('</section>')
    doc=doc[:end]+film+doc[end:]
    put(stories,attach_audit_css(doc))

# Absolute canonical, reciprocal language links, Open Graph image metadata and sitemap.
images={
    '':'hero-abstract.webp',
    'books/':'seven-went-up-front.webp',
    'books/seven-went-up-six-came-down/':'seven-went-up-front.webp',
    'books/awooo-chronicles/':'chronicles-front.webp',
    'books/awooo-the-tale-of-a-husky/':'husky-front.webp',
    'apps/':'gentian-cover.webp',
    'apps/gentian/':'gentian-cover.webp',
    'apps/swiss-alpine-routes/':'swiss-alpine-cover.webp',
    'shop/':'seven-went-up-front.webp',
    'visual-stories/':'hero-alps.webp',
    'about/':'avatar-bulent.webp',
    'contact/':'avatar-bulent.webp',
    'privacy/':'hero-abstract.webp',
}
sitemap=Element('urlset',{'xmlns':'http://www.sitemaps.org/schemas/sitemap/0.9','xmlns:xhtml':'http://www.w3.org/1999/xhtml'})
for route,img in images.items():
    assert (root/'assets/images'/img).is_file(),img
    for lang in ('','tr/'):
        page=root/lang/route/'index.html'
        assert page.is_file(),page
        doc=load(page)
        en=site_url+'/'+route
        tr_url=site_url+'/tr/'+route
        canonical=site_url+'/'+lang+route
        doc=re.sub(r'<link\b[^>]*\bhreflang=["\'][^"\']+["\'][^>]*>','',doc,flags=re.I)
        doc=re.sub(r'<link\b[^>]*rel=["\']canonical["\'][^>]*>','',doc,flags=re.I)
        doc=re.sub(r'<meta\b[^>]*property=["\']og:(?:image|url|locale)["\'][^>]*>','',doc,flags=re.I)
        doc=re.sub(r'<meta\b[^>]*name=["\']twitter:image["\'][^>]*>','',doc,flags=re.I)
        tags=(f'<link rel="canonical" href="{canonical}">\n<link rel="alternate" hreflang="en" href="{en}">\n<link rel="alternate" hreflang="tr" href="{tr_url}">\n'
              f'<link rel="alternate" hreflang="x-default" href="{en}">\n<meta property="og:url" content="{canonical}">\n'
              f'<meta property="og:locale" content="{"tr_TR" if lang else "en_US"}">\n<meta property="og:image" content="{site_url}/assets/images/{img}">\n<meta name="twitter:image" content="{site_url}/assets/images/{img}">\n')
        doc=doc.replace('</head>',tags+'</head>',1)
        if lang:
            doc=re.sub(r'<html\b[^>]*\blang="[^"]+"',lambda m: re.sub(r'lang="[^"]+"','lang="tr"',m.group()),doc,count=1)
        put(page,doc)
        node=SubElement(sitemap,'url')
        SubElement(node,'loc').text=canonical
        for code,url in [('en',en),('tr',tr_url),('x-default',en)]:
            SubElement(node,'xhtml:link',{'rel':'alternate','hreflang':code,'href':url})
(root/'sitemap.xml').write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n'+tostring(sitemap,encoding='utf-8'))
robots=root/'robots.txt'
old=load(robots) if robots.exists() else 'User-agent: *\nAllow: /\n'
old=re.sub(r'^Sitemap:.*\n?','',old,flags=re.M|re.I)
put(robots,old.rstrip()+'\n\nSitemap: '+site_url+'/sitemap.xml\n')
put(root/'assets/css/portfolio-audit.css',audit_css)
assert len(sitemap)==26
print("PASS: 26 canonical/hreflang/Open Graph pages; shared direct purchase links, featured novel and sitemap.")


# Accessible Gentian gallery labels derived from the seven original screenshots.
gentian_labels_en=("Discover the Swiss Alps","Explore Oeschinensee","Plan public transport connections","Check mountain conditions","Navigate with Swiss maps","Save your next adventure","Read mountain guidance")
gentian_labels_tr=("İsviçre Alpleri’ni keşfet","Oeschinensee’yi incele","Toplu taşıma bağlantılarını planla","Dağ koşullarını kontrol et","İsviçre haritalarıyla yönünü bul","Sonraki gezini kaydet","Dağ rehberini oku")
for lang in ("","tr/"):
    page=root/lang/"apps/gentian/index.html"
    doc=load(page)
    labels=gentian_labels_tr if lang else gentian_labels_en
    def gallery_label(m):
        card=m.group()
        ix=re.search(r'gentian-([1-7])\.webp',card)
        if not ix:return card
        label=escape(labels[int(ix.group(1))-1],quote=True)
        card=re.sub(r'data-caption="[^"]*"',lambda _: 'data-caption="'+label+'"',card,count=1)
        card=re.sub(r'aria-label="[^"]*"',lambda _: 'aria-label="'+('Büyüt: ' if lang else 'Enlarge: ')+label+'"',card,count=1)
        card=re.sub(r'alt="[^"]*"',lambda _: 'alt="'+label+'"',card,count=1)
        card=re.sub(r'<span>(?:Screen|Ekran)\s+0?[1-7]\s*',lambda _: '<span>'+label+' ',card,count=1)
        return card
    doc=re.sub(r'<button class="screen-card gallery-trigger"[^>]*>.*?</button>',gallery_label,doc,flags=re.S)
    assert all(escape(x,quote=True) in doc for x in labels),page
    put(page,doc)

# Ensure sharing platforms also receive a card type on all canonical pages.
for route in images:
    for lang in ("","tr/"):
        page=root/lang/route/"index.html"
        doc=load(page)
        if not re.search(r'<meta\b[^>]*name=["\']twitter:card["\']',doc,re.I):
            doc=doc.replace('</head>','<meta name="twitter:card" content="summary_large_image">\n</head>',1)
        put(page,doc)
print("PASS: localized descriptive Gentian gallery captions and social card types.")


# OPEN GROUND — author-supplied original film poster; preserve full 16:9 artwork.
poster_path = root / "assets/images/open-ground-poster.jpg"
poster_url = "https://d2ol7oe51mr4n9.cloudfront.net/user_3Lum1zJjO96eiqJljGZPc2qT8El/ab543971-d586-418b-ba3d-dd21fc7a34a4.jpg"
poster_sha256 = "6b854debf33b2bacffe9055b59a11597c044a1a72c52395c1aab58c8e1d7a865"
with urllib.request.urlopen(urllib.request.Request(poster_url, headers={"User-Agent":"Mozilla/5.0"}), timeout=60) as response:
    poster_bytes = response.read()
assert hashlib.sha256(poster_bytes).hexdigest() == poster_sha256, "Unexpected poster bytes"
poster_path.write_bytes(poster_bytes)
film_link = "https://www.instagram.com/reel/DgTgxzXI6fG/"
poster_web = "/assets/images/open-ground-poster.jpg"
film_css = """
/* Featured film: full artwork, no cropping or overlaid text. */
.audit-film.open-ground-film{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(0,1fr);align-items:center;gap:clamp(18px,3vw,36px);padding:clamp(16px,3vw,28px)}
.open-ground-film .film-poster{display:block;min-width:0;border-radius:12px;overflow:hidden;line-height:0;box-shadow:0 10px 25px #0002}
.open-ground-film .film-poster img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:contain}
.open-ground-film .film-copy{min-width:0}
.open-ground-film .film-copy h2{font-size:clamp(25px,3vw,38px);letter-spacing:.035em;line-height:1.15}
.open-ground-film .film-credit{font-size:14px;font-weight:600;color:var(--muted);margin:0 0 12px}
.open-ground-film .film-description{line-height:1.65;margin:0 0 18px}
.open-ground-film .button{min-height:44px;justify-content:center}
.open-ground-film .film-poster:focus-visible{outline:3px solid var(--green);outline-offset:4px}
@media(max-width:760px){.audit-film.open-ground-film{grid-template-columns:minmax(0,1fr);gap:20px}.open-ground-film .button{width:100%}}
"""
audit_style_path = root / "assets/css/portfolio-audit.css"
put(audit_style_path, load(audit_style_path) + "\n" + film_css)

for lang in ("", "tr/"):
    tr = bool(lang)
    page = root / lang / "visual-stories/index.html"
    doc = load(page)
    kicker = "ÖNE ÇIKAN FİLM" if tr else "FEATURED FILM"
    credit = "Bülent İmat imzalı kısa film" if tr else "A short film by Bülent İmat"
    description = ("Açık arazide yalnızlık, hareket ve dostluk duygusunu sinematik bir görsel hikâye olarak keşfeden kısa film." if tr else "A cinematic visual story exploring solitude, movement and companionship in open land.")
    alt = ("OPEN GROUND afişi: dramatik bulutların altında açık arazide duran bir adam ve bir Sibirya kurdu." if tr else "Poster for OPEN GROUND, showing a man and a husky standing in an open field under dramatic clouds.")
    button = "Filmi izle" if tr else "Watch the film"
    markup = (f'<section class="audit-film open-ground-film" aria-labelledby="open-ground-title">'
              f'<a class="film-poster" href="{film_link}" target="_blank" rel="noopener noreferrer" aria-label="{escape(button,quote=True)} — OPEN GROUND">'
              f'<img src="{poster_web}" alt="{escape(alt,quote=True)}" width="1536" height="864" loading="lazy" decoding="async"></a>'
              f'<div class="film-copy"><span class="section-kicker">{kicker}</span><h2 id="open-ground-title">OPEN GROUND</h2>'
              f'<p class="film-credit">{credit}</p><p class="film-description">{description}</p>'
              f'<a class="button button-primary" href="{film_link}" target="_blank" rel="noopener noreferrer">{button} <span aria-hidden="true">↗</span></a></div></section>')
    doc,n = re.subn(r'<section class="audit-film">.*?</section>',lambda _:markup,doc,count=1,flags=re.S)
    assert n==1,page
    # Set sharing cards specifically for this film while retaining the page's canonical URL.
    social_title = "OPEN GROUND — " + credit
    for kind,key,value in (
        ("property","og:title",social_title),
        ("property","og:description",description),
        ("property","og:image",site_url+poster_web),
        ("property","og:image:alt",alt),
        ("name","twitter:title",social_title),
        ("name","twitter:description",description),
        ("name","twitter:image",site_url+poster_web),
        ("name","twitter:image:alt",alt),
    ):
        doc=re.sub(r'<meta\b[^>]*\b'+kind+r'=["\']'+re.escape(key)+r'["\'][^>]*>','',doc,flags=re.I)
        doc=doc.replace('</head>',f'<meta {kind}="{key}" content="{escape(value,quote=True)}">\n</head>',1)
    doc=doc.replace("portfolio-audit.css?v=20261129","portfolio-audit.css?v=20261129-open-ground")
    assert doc.count('id="open-ground-title"')==1 and doc.count('href="'+film_link+'"')==2,page
    assert 'og:image" content="'+site_url+poster_web+'"' in doc,page
    put(page,doc)
print("PASS: OPEN GROUND poster, direct film links, bilingual text, responsive layout and sharing metadata.")


# 2026-11-29 Instagram profile refresh: repository-owned optimized avatars.
import base64
import json
avatar_source = Path("assets/images/instagram-avatars-20261129.json")
avatar_data = json.loads(avatar_source.read_text(encoding="utf-8"))
avatar_specs = {
    "bulentimat": ("personal", "00317af80da6ad3107e407ea4013b2065fded5741862cbca1c8ed4e8422ae1e9"),
    "bulentcreates": ("creator", "1f8c06faf52677abdef4fdd349d18362b1c26454244edba8880b7eff011ee01e"),
    "guneythehusky": ("guney", "0b617d0c81d5d6d00fd9eae92839c84aaa29bc9a632e3d4ffbffcc92e1a21ada"),
}
for handle,(kind,sha) in avatar_specs.items():
    data = base64.b64decode(avatar_data[kind],validate=True)
    assert hashlib.sha256(data).hexdigest()==sha,handle
    assert data.startswith(b"RIFF") and data[8:12]==b"WEBP",handle
    (root/"assets/images"/("instagram-"+handle+"-20261129.webp")).write_bytes(data)

# Scope to images inside actual Instagram profile links; retain existing
# portraits in About, film posters, story photographs, and all links/layout.
avatar_counts = {handle:0 for handle in avatar_specs}
for page in root.rglob("*.html"):
    doc=load(page)
    tr=page.relative_to(root).parts[0]=="tr"
    def refresh_profile(match):
        anchor=match.group()
        handle=next((h for h in avatar_specs if re.search(r'href="https://www\.instagram\.com/'+h+r'/?(?:\?[^"]*)?"',anchor)),None)
        if handle is None:return anchor
        alt_texts={
            "bulentimat": "Güney ile siyah beyaz yakın plan portre" if tr else "Black-and-white close-up portrait with Güney",
            "bulentcreates": "Güney ile açık arazide siyah beyaz portre" if tr else "Black-and-white outdoor portrait with Güney",
            "guneythehusky": "Açık arazide duran Güney" if tr else "Güney standing in an open field",
        }
        def replace_avatar(m):
            tag=m.group()
            if not re.search(r'src="[^"]*avatar-[^"]*"',tag):return tag
            tag=re.sub(r'src="[^"]+"',lambda _:'src="/assets/images/instagram-'+handle+'-20261129.webp"',tag,count=1)
            tag=re.sub(r'alt="[^"]*"',lambda _:'alt="'+alt_texts[handle]+'"',tag,count=1)
            avatar_counts[handle]+=1
            return tag
        return re.sub(r'<img\b[^>]*>',replace_avatar,anchor)
    new=re.sub(r'<a\b[^>]*href="https://www\.instagram\.com/[^"]+"[^>]*>.*?</a>',refresh_profile,doc,flags=re.S)
    if new!=doc:put(page,new)
for lang in ("","tr/"):
    home=load(root/lang/"index.html")
    for handle in avatar_specs:
        assert 'src="/assets/images/instagram-'+handle+'-20261129.webp"' in home,(lang,handle)
    visual=load(root/lang/"visual-stories/index.html")
    for handle in ("bulentimat","guneythehusky"):
        assert 'src="/assets/images/instagram-'+handle+'-20261129.webp"' in visual,(lang,handle)
assert all(n>=2 for n in avatar_counts.values()),avatar_counts
print("PASS: Instagram avatars refreshed on linked profile images:",avatar_counts)


# SEVEN WENT UP hardcover edition — author-confirmed Amazon US listing.
seven_slug = "seven-went-up-six-came-down"
hardcover_url = "https://www.amazon.com/dp/B0HT8BFCRL"
old_format = "Kindle eBook · Paperback"
seven_format = "Kindle eBook · Paperback · Hardcover"

for lang in ("", "tr/"):
    tr = bool(lang)
    base = root / lang
    hardcover_label = "Hardcover satın al" if tr else "Buy Hardcover"
    hardcover_button = (f'<a class="button button-outline seven-hardcover-cta" href="{hardcover_url}" '
                        f'target="_blank" rel="noopener noreferrer">{hardcover_label} <span aria-hidden="true">↗</span></a>')
    # Homepage book card and latest-novel feature.
    page = base / "index.html"
    doc = load(page)
    def update_home_card(m):
        return m.group().replace("<small>"+old_format+"</small>", "<small>"+seven_format+"</small>")
    doc,n = re.subn(r'<a class="home-book seven-home-book"[^>]*>.*?</a>',update_home_card,doc,count=1,flags=re.S)
    assert n == 1 and "<small>"+seven_format+"</small>" in doc,page
    doc,n = re.subn(r'(<section class="audit-feature"[^>]*>.*?</p>)(<a class="button button-primary")',
                    lambda m:m.group(1)+'<p class="seven-feature-format">'+seven_format+'</p>'+m.group(2),doc,count=1,flags=re.S)
    assert n == 1,page
    put(page,doc)

    # Catalog: change only the new novel's format label.
    page = base / "books/index.html"
    doc = load(page)
    doc,n = re.subn(r'<article class="book-list-card seven-book-list-card"[^>]*>.*?</article>',
                     lambda m:m.group().replace(old_format,seven_format),doc,count=1,flags=re.S)
    assert n == 1 and doc.count(seven_format)==1,page
    put(page,doc)

    # Shop: retain Kindle/marketplace destinations and add a distinct hardcover link.
    page = base / "shop/index.html"
    doc = load(page)
    def update_shop_card(m):
        card=m.group().replace(old_format,seven_format)
        return card.replace('<a class="audit-other"',hardcover_button+'<a class="audit-other"',1)
    doc,n = re.subn(r'<article class="shop-product seven-shop-card"[^>]*>.*?</article>',update_shop_card,doc,count=1,flags=re.S)
    assert n == 1 and doc.count(hardcover_url)==1 and doc.count(seven_format)==1,page
    put(page,doc)

    # Book detail: direct hardcover link near the existing Amazon US/UK actions,
    # plus the same dedicated link in the purchase section. Regional hardcover
    # listings other than the author-supplied US link are not assumed.
    page = base / "books" / seven_slug / "index.html"
    doc = load(page)
    doc = doc.replace(old_format,seven_format)
    doc,n = re.subn(r'(<div class="audit-market-actions">.*?)(<a class="audit-other")',
                    lambda m:m.group(1)+hardcover_button+m.group(2),doc,count=1,flags=re.S)
    assert n == 1,page
    store = store_section(doc)
    heading = "Amazon — "+seven_format
    store = re.sub(r'<h3>.*?</h3>',lambda _: '<h3>'+heading+'</h3>',store,count=1,flags=re.S)
    summary = ("Amazon’da Kindle eBook, paperback veya hardcover sürümünü inceleyin. Formatların erişilebilirliği mağazaya göre değişebilir."
               if tr else "Explore Kindle eBook, paperback and hardcover editions on Amazon. Availability may vary by marketplace.")
    intro = ("Ülkenizdeki Amazon mağazasını seçin. Hardcover için aşağıdaki doğrudan ABD bağlantısını kullanabilirsiniz."
             if tr else "Choose your Amazon marketplace. For hardcover, use the dedicated US Amazon link below.")
    store = re.sub(r'(</h2></div>)<p>.*?</p>',lambda m:m.group(1)+'<p>'+summary+'</p>',store,count=1,flags=re.S)
    store = re.sub(r'<p class="market-intro">.*?</p>',lambda _: '<p class="market-intro">'+intro+'</p><div class="seven-hardcover-store">'+hardcover_button+'</div>',store,count=1,flags=re.S)
    doc = doc.replace(store_section(doc),store,1)
    assert doc.count(hardcover_url)==2 and doc.count('class="amazon-market-link"')==13,page
    assert seven_format in doc,page
    put(page,doc)

    # Ensure the other two books' individual pages are untouched by this edition.
    for slug in ("awooo-chronicles","awooo-the-tale-of-a-husky"):
        other=load(base/"books"/slug/"index.html")
        assert hardcover_url not in other and seven_format not in other,slug

css_path=root/"assets/css/portfolio-audit.css"
put(css_path,load(css_path)+"""
.seven-feature-format{font-size:13px;color:var(--muted);font-weight:600}
.audit-market-actions .seven-hardcover-cta{grid-column:1/-1}
.audit-shop-links .seven-hardcover-cta{flex-basis:100%;justify-content:center}
.seven-hardcover-store{margin:0 0 18px}
.seven-hardcover-store .button{min-height:44px;justify-content:center}
@media(max-width:500px){.seven-hardcover-store .button{width:100%}}
""")
for lang in ("","tr/"):
    for rel in ("index.html","shop/index.html","books/"+seven_slug+"/index.html"):
        page=root/lang/rel
        doc=load(page).replace("portfolio-audit.css?v=20261129\"","portfolio-audit.css?v=20261129-hardcover\"")
        put(page,doc)
print("PASS: SEVEN WENT UP hardcover format on 8 bilingual pages, direct US hardcover link and preserved regional stores.")


# Edition-specific purchase controls for every published book.
# Paperback fallback uses the book's existing linked Amazon listing where
# a distinct print ASIN has not yet been supplied or independently verified.
edition_links = {
    "seven-went-up-six-came-down": {
        "Kindle": "https://www.amazon.com/dp/B0HBJHR583",
        "Paperback": "https://www.amazon.com/dp/B0HBJHR583",
        "Hardcover": "https://www.amazon.com/dp/B0HT8BFCRL",
    },
    "awooo-chronicles": {
        "Kindle": "https://www.amazon.com/dp/B0HSP3CDBF",
        "Paperback": "https://www.amazon.com/dp/B0HSP3CDBF",
        "Hardcover": "https://www.amazon.com/dp/B0HTC13X2L",
    },
    "awooo-the-tale-of-a-husky": {
        "Kindle": "https://www.amazon.com/dp/B0HSMDXKWG",
        "Paperback": "https://www.amazon.com/dp/B0HSSS6M5P",
    },
}

def edition_actions(slug, tr, position):
    editions = edition_links[slug]
    order = ("Hardcover", "Paperback", "Kindle") if "Hardcover" in editions else ("Kindle", "Paperback")
    group_label = "Amazon kitap formatları" if tr else "Amazon book editions"
    controls = []
    for kind in order:
        label = kind+" satın al" if tr else "Buy "+kind
        style = "button-primary" if kind==order[0] else "button-outline"
        controls.append(f'<a class="button {style} edition-buy" data-edition="{kind.lower()}" href="{editions[kind]}" target="_blank" rel="noopener noreferrer">{label} <span aria-hidden="true">↗</span></a>')
    note = ""
    if editions["Kindle"] == editions["Paperback"]:
        note = '<p class="edition-format-note">'+("Paperback için Amazon ürün sayfasında basılı kitap seçeneğini seçin." if tr else "For paperback, select the paperback edition on the Amazon product page.")+'</p>'
    return f'<div class="edition-purchase edition-{position}" aria-label="{group_label}"><div class="edition-buttons edition-count-{len(order)}">'+''.join(controls)+'</div>'+note+'</div>'

for lang in ("","tr/"):
    tr=bool(lang)
    base=root/lang
    for slug,editions in edition_links.items():
        page=base/"books"/slug/"index.html"
        doc=load(page)
        # Keep the original regional buttons and Other stores link, but remove
        # the previously standalone hardcover button to avoid duplication.
        doc=re.sub(r'<a class="button button-outline seven-hardcover-cta"[^>]*>.*?</a>','',doc,flags=re.S)
        doc=doc.replace('<div class="seven-hardcover-store"></div>','')
        # Insert dedicated edition controls after the regional US/UK row.
        match=re.search(r'<div class="audit-market-actions">.*?</div>',doc,re.S)
        assert match,page
        region=match.group()
        other=re.search(r'<a class="audit-other"[^>]*>.*?</a>',region,re.S)
        assert other,page
        new_region=region.replace(other.group(),"")
        replacement=new_region+edition_actions(slug,tr,"hero")+'<div class="edition-other-wrap">'+other.group()+'</div>'
        doc=doc[:match.start()]+replacement+doc[match.end():]
        # Also expose the same edition options in the full marketplace section.
        store=store_section(doc)
        insert='<div class="amazon-market-grid">'
        assert store.count(insert)==1,page
        revised=store.replace(insert,edition_actions(slug,tr,"store")+insert,1)
        doc=doc.replace(store,revised,1)
        if slug=="seven-went-up-six-came-down":
            doc=doc.replace("Hardcover için aşağıdaki doğrudan ABD bağlantısını kullanabilirsiniz.","Aşağıdaki düğmelerle istediğiniz baskıyı seçebilirsiniz.").replace("For hardcover, use the dedicated US Amazon link below.","Use the edition buttons below to choose your preferred format.")
        doc=re.sub(r'portfolio-audit\.css\?v=[^"]+', 'portfolio-audit.css?v=20261129-editions',doc)
        for kind,url in editions.items():
            assert doc.count('data-edition="'+kind.lower()+'"')==2,(page,kind)
        assert doc.count('class="amazon-market-link"')==13,page
        if "Hardcover" not in editions:
            assert 'data-edition="hardcover"' not in doc,page
        put(page,doc)

    # Match Shop purchase controls to each book's detail page.
    page=base/"shop/index.html"
    doc=load(page)
    def refresh_shop_editions(m):
        card=m.group()
        slug=next((s for s in edition_links if '/'+s+'/' in card),None)
        if not slug:return card
        card=re.sub(r'<a class="button button-outline seven-hardcover-cta"[^>]*>.*?</a>','',card,flags=re.S)
        marker=re.search(r'<div class="audit-shop-links">.*?</div>',card,re.S)
        assert marker,slug
        return card[:marker.end()]+edition_actions(slug,tr,"shop")+card[marker.end():]
    doc=re.sub(r'<article class="shop-product[^"]*"(?:(?!</article>).)*?</article>',refresh_shop_editions,doc,flags=re.S)
    assert doc.count('data-edition="kindle"')==3 and doc.count('data-edition="paperback"')==3 and doc.count('data-edition="hardcover"')==sum("Hardcover" in e for e in edition_links.values()),page
    doc=re.sub(r'portfolio-audit\.css\?v=[^"]+', 'portfolio-audit.css?v=20261129-editions',doc)
    put(page,doc)

css_path=root/"assets/css/portfolio-audit.css"
put(css_path,load(css_path)+"""
/* Consistent edition-specific purchase rows on all book pages. */
.book-hero .standard-book-actions{grid-template-columns:repeat(2,minmax(0,1fr))!important}
.book-hero .standard-book-actions>a:last-child{grid-column:auto!important}
.edition-purchase{width:100%;margin:10px 0}
.edition-buttons{display:grid;gap:8px;grid-template-columns:repeat(2,minmax(0,1fr));width:100%}
.edition-buttons.edition-count-3{grid-template-columns:repeat(3,minmax(0,1fr))}
.edition-buttons .button{min-width:0;min-height:44px;white-space:normal;justify-content:center;text-align:center;padding:10px 8px;line-height:1.3;margin:0;font-size:13px}
.edition-format-note{font-size:12px!important;line-height:1.4!important;color:var(--muted);margin:7px 0 0!important}
.edition-other-wrap{text-align:center;margin:10px 0}
.edition-other-wrap .audit-other{color:var(--green);font-size:13px}
.edition-store{margin:0 0 20px}
.edition-shop .edition-buttons.edition-count-3{grid-template-columns:repeat(2,minmax(0,1fr))}
.edition-shop .edition-buttons.edition-count-3>a:first-child{grid-column:1/-1}
@media(max-width:500px){.edition-buttons.edition-count-3{grid-template-columns:repeat(2,minmax(0,1fr))}.edition-buttons.edition-count-3>a:first-child{grid-column:1/-1}}
""")
print("PASS: all six bilingual book detail pages and both Shop pages have format-specific purchase controls; hardcover restricted to published editions.")


# AWOOO CHRONICLES hardcover release: use the existing shared edition template.
# Scope metadata updates to this title only, after all older format patches.
chronicles_slug = "awooo-chronicles"
chronicles_hardcover = edition_links[chronicles_slug]["Hardcover"]
for lang in ("", "tr/"):
    tr = bool(lang)
    base = root / lang
    for rel, pattern in (
        ("index.html", r'<a class="home-book[^"]*"[^>]*>.*?</a>'),
        ("books/index.html", r'<article class="book-list-card[^"]*"[^>]*>.*?</article>'),
        ("shop/index.html", r'<article class="shop-product[^"]*"[^>]*>.*?</article>'),
    ):
        page = base / rel
        doc = load(page)
        changed = [0]
        def update_chronicles_format(m):
            card = m.group()
            if not re.search(r'href="(?:\.\./|books/)*awooo-chronicles/',card):
                return card
            assert old_format in card and seven_format not in card,page
            changed[0]+=1
            return card.replace(old_format,seven_format)
        doc = re.sub(pattern,update_chronicles_format,doc,flags=re.S)
        assert changed[0]==1,(page,changed)
        assert doc.count(seven_format)>=2,page
        if rel=="shop/index.html":
            assert doc.count(chronicles_hardcover)==1,page
        put(page,doc)

    page = base/"books"/chronicles_slug/"index.html"
    doc = load(page)
    doc = doc.replace(old_format,seven_format)
    store = store_section(doc)
    revised = re.sub(r'<h3>.*?</h3>',lambda _: '<h3>Amazon — '+seven_format+'</h3>',store,count=1,flags=re.S)
    summary = ("Amazon’da Kindle eBook, paperback veya hardcover sürümünü inceleyin. Formatların erişilebilirliği mağazaya göre değişebilir." if tr else "Explore Kindle eBook, paperback and hardcover editions on Amazon. Availability may vary by marketplace.")
    intro = ("Ülkenizdeki Amazon mağazasını seçin. Aşağıdaki düğmelerle istediğiniz baskıyı seçebilirsiniz." if tr else "Choose your Amazon marketplace. Use the edition buttons below to choose your preferred format.")
    revised = re.sub(r'(</h2></div>)<p>.*?</p>',lambda m:m.group(1)+'<p>'+summary+'</p>',revised,count=1,flags=re.S)
    revised = re.sub(r'<p class="market-intro">.*?</p>',lambda _: '<p class="market-intro">'+intro+'</p>',revised,count=1,flags=re.S)
    doc = doc.replace(store,revised,1)
    assert doc.count(chronicles_hardcover)==2,page
    assert doc.count('class="edition-buttons edition-count-3"')==2,page
    assert doc.count('class="amazon-market-link"')==13,page
    assert doc.count('data-edition="hardcover"')==2,page
    assert '<p class="soft-meta">' in doc and seven_format in doc,page
    put(page,doc)
    other=load(base/"books/awooo-the-tale-of-a-husky/index.html")
    assert 'data-edition="hardcover"' not in other and chronicles_hardcover not in other
    seven=load(base/"books/seven-went-up-six-came-down/index.html")
    assert seven.count('data-edition="hardcover"')==2 and chronicles_hardcover not in seven
print("PASS: AWOOO CHRONICLES hardcover uses identical three-edition purchase template in both languages, with existing artwork, previews and regional links retained.")


# 2026-12-09: author-supplied new cover mockups, 1080 x 1350 (4:5).
# Publish the complete front/back artwork without cropping or changing purchase links.
from html import escape as escape_cover
new_covers = {
    "husky": ("awooo-the-tale-of-a-husky", "AWOOO: The Tale of a Husky", "https://d2ol7oe51mr4n9.cloudfront.net/user_3Lum1zJjO96eiqJljGZPc2qT8El/d471e945-5c64-469e-b493-aa022b439c85.jpg", "a0a9e081075ed2cc404fc1d96ec6f44637772ffeaa87ad1330254921cb14fee6"),
    "chronicles": ("awooo-chronicles", "AWOOO CHRONICLES", "https://d2ol7oe51mr4n9.cloudfront.net/user_3Lum1zJjO96eiqJljGZPc2qT8El/ee1f9386-1b2c-480f-ba03-f3ea87f5999d.jpg", "b802b1e751817664a0fdbe650de25478e8dc299c422508092a7bab658d234f56"),
    "seven-went-up": ("seven-went-up-six-came-down", "SEVEN WENT UP — SIX CAME DOWN", "https://d2ol7oe51mr4n9.cloudfront.net/user_3Lum1zJjO96eiqJljGZPc2qT8El/90f24cf0-0c62-42f7-8cc4-a7fb4ad2224b.jpg", "784706a6645bf6bcac1a2f1a36c651c03e9c047132239fbe9489f9edba722135"),
}
new_names = {}
for prefix, (slug, title, url, digest) in new_covers.items():
    name = prefix + ("-new-cover-20261210.jpg" if prefix == "husky" else "-new-cover-20261209.jpg")
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read()
    assert hashlib.sha256(data).hexdigest() == digest, ("Cover checksum mismatch", slug)
    assert data.startswith(b"\xff\xd8"), slug
    (root / "assets/images" / name).write_bytes(data)
    if prefix == "husky":
        # Retain the build-time alias consumed by the existing preview-cover generator.
        (root / "assets/images" / "husky-new-cover-20261209.jpg").write_bytes(data)
    new_names[prefix] = name

# One combined artwork replaces the former separate front/back cover gallery.
for lang in ("", "tr/"):
    for prefix, (slug, title, _, _) in new_covers.items():
        page = root / lang / "books" / slug / "index.html"
        doc = load(page)
        old_gallery = get_section(doc, "book-covers")
        heading = "Yeni kapak tasarımı" if lang else "New cover design"
        description = "Yeni ön ve arka kapak tasarımı. Görseli büyütmek için seçin." if lang else "The new front and back covers. Select the image to view it at full size."
        alt = escape_cover(title + (" — yeni ön ve arka kapak" if lang else " — new front and back covers"), quote=True)
        src = "/assets/images/" + new_names[prefix]
        gallery = (
            '<section class="section-space" id="book-covers"><div class="section-heading"><div>'
            '<span class="section-kicker">' + ("KAPAK TASARIMI" if lang else "COVER ARTWORK") +
            '</span><h2>' + heading + '</h2></div><p>' + description + '</p></div>'
            '<figure class="updated-cover-gallery"><a href="' + src + '" target="_blank" rel="noopener">'
            '<img class="updated-book-cover" src="' + src + '" alt="' + alt +
            '" width="1080" height="1350" loading="lazy"></a></figure></section>'
        )
        put(page, doc.replace(old_gallery, gallery, 1))

# Rewrite all previous cover references in the rendered bilingual site, including social metadata.
cover_pattern = re.compile(r'\b(husky|chronicles|seven-went-up)-(?:front|back)\.(?:webp|jpe?g|png)(?:\?[^"\s<>]*)?', re.I)
for page in root.rglob("*.html"):
    doc = load(page)
    revised = cover_pattern.sub(lambda m: new_names[m.group(1).lower()], doc)
    def update_cover_tag(m):
        tag = m.group()
        prefix = next((k for k, v in new_names.items() if v in tag), None)
        if prefix is None:
            return tag
        alt = escape_cover(new_covers[prefix][1] + (" — yeni ön ve arka kapak" if "tr" in page.relative_to(root).parts[:1] else " — new front and back covers"), quote=True)
        tag = re.sub(r'\s+(?:width|height|alt)="[^"]*"', '', tag)
        if re.search(r'\bclass="', tag):
            tag = re.sub(r'(\bclass=")([^"]*)"', lambda q: q.group(1) + q.group(2) + ("" if "updated-book-cover" in q.group(2).split() else " updated-book-cover") + '"', tag, count=1)
        else:
            tag = tag.replace("<img", '<img class="updated-book-cover"', 1)
        return re.sub(r'\s*/?>$', ' alt="' + alt + '" width="1080" height="1350">', tag)
    revised = re.sub(r'<img\b[^>]*>', update_cover_tag, revised, flags=re.I)
    if revised != doc:
        revised = re.sub(r'portfolio-audit\.css(?:\?v=[^"]+)?', 'portfolio-audit.css?v=20261209-covers', revised)
        put(page, revised)

# Keep 4:5 artwork intact inside existing card, shop and detail layouts.
css_path = root / "assets/css/portfolio-audit.css"
put(css_path, load(css_path) + """
/* New author-supplied book artwork: identical 4:5 format across both languages. */
img.updated-book-cover{object-fit:contain!important;object-position:center!important;aspect-ratio:4/5!important;height:auto!important;max-width:100%;display:block}
.book-cover-frame:has(.updated-book-cover),.book-list-image:has(.updated-book-cover){aspect-ratio:4/5!important;height:auto!important}
.book-cover-frame .updated-book-cover,.book-list-image .updated-book-cover{width:100%;max-height:none}
.updated-cover-gallery{margin:0 auto;max-width:720px;width:100%}
.updated-cover-gallery a{display:block}
.updated-cover-gallery img{width:100%;border-radius:8px;box-shadow:0 12px 26px #0002}
""")

for lang in ("", "tr/"):
    for rel in ("index.html", "books/index.html", "shop/index.html"):
        page = root / lang / rel
        doc = load(page)
        for name in new_names.values():
            assert name in doc, (page, name)
        assert not cover_pattern.search(doc), page
    for prefix, (slug, title, _, _) in new_covers.items():
        page = root / lang / "books" / slug / "index.html"
        doc = load(page)
        assert new_names[prefix] in get_section(doc, "book-covers"), page
        assert not cover_pattern.search(doc), page
        assert 'id="amazon-stores"' in doc and 'id="read-preview"' in doc, page
# Remove superseded artwork from the generated public release; source archive remains recoverable.
for p in (root / "assets/images").iterdir():
    if p.is_file() and cover_pattern.fullmatch(p.name):
        p.unlink()
print("PASS: all three new book artworks in EN/TR Home, Books, Shop, book detail and cover galleries; purchase links and reading previews retained.")
