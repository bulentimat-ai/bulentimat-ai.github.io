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
