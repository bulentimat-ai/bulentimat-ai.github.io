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
