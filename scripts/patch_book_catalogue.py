#!/usr/bin/env python3
"""Normalize bilingual book catalogue titles and format labels."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
formats = {
    "SEVEN WENT UP — SIX CAME DOWN": "Kindle eBook",
    "AWOOO CHRONICLES": "Kindle eBook",
    "AWOOO: The Tale of a Husky": "Kindle eBook · Paperback",
}
for rel in ("books/index.html", "tr/books/index.html"):
    path = root / rel
    html = path.read_text(encoding="utf-8")
    for title, label in formats.items():
        pattern = re.compile(r'(<article class="book-list-card[^"]*"(?:(?!</article>).)*?</article>)', re.S)
        matches = list(pattern.finditer(html))
        found = False
        for match in matches:
            card = match.group(1)
            if title not in card:
                continue
            card2, n = re.subn(
                r'(<div class="book-list-content">\s*)<span class="small-tag">.*?</span>',
                lambda m: m.group(1) + f'<span class="book-format-label">{label}</span>',
                card, count=1, flags=re.S
            )
            assert n == 1, f"Could not normalize format label for {title} in {rel}"
            html = html[:match.start()] + card2 + html[match.end():]
            found = True
            break
        assert found, f"Book not found: {title} in {rel}"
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
@media(max-width:760px){
  .list-books .book-list-content h2{font-size:11px;letter-spacing:0}
  .list-books .book-format-label{font-size:11px}
}
"""
base = css.read_text(encoding="utf-8")
marker = "/* Book catalogue: consistent single-line titles and format-only metadata. */"
if marker not in base:
    css.write_text(base + "\n" + styles, encoding="utf-8")
print("PASS: bilingual book catalogue uses matching one-line title sizes and format-only labels.")
