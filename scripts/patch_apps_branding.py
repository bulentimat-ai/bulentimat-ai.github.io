from pathlib import Path
import base64, re, sys
root=Path(sys.argv[1])
for name in ("enzian","vialta"):
    raw=base64.b64decode(Path(f"assets/images/{name}-icon.png.b64").read_text().strip(),validate=True)
    assert raw.startswith(b"\x89PNG\r\n\x1a\n")
    (root/f"assets/images/{name}-icon.png").write_bytes(raw)
# Create the updated Gentian promotional cover for all portfolio product cards.
from PIL import Image, ImageDraw
cover=Image.open(root/"assets/images/gentian-cover.webp").convert("RGB")
w,h=cover.size
assert abs(w/h-2)<0.02,cover.size
scale=w/1250
def px(v): return round(v*scale)
# The old logo is centered over an unobstructed blue sky; reconstruct that
# small area from adjacent sky pixels, then paste the exact approved icon.
left,right,top,bottom=map(px,(552,698,22,154))
source=cover.copy()
for y in range(top,bottom):
    a=source.getpixel((left-1,y))
    b=source.getpixel((right,y))
    for x in range(left,right):
        t=(x-left+1)/(right-left+1)
        blend=tuple(round(u*(1-t)+v*t) for u,v in zip(a,b))
        edge=min(x-left+1,right-x,y-top+1,bottom-y)
        weight=min(1,edge/max(1,px(7)))
        old=source.getpixel((x,y))
        cover.putpixel((x,y),tuple(round(o*(1-weight)+n*weight) for o,n in zip(old,blend)))
size=px(114)
icon=Image.open(root/"assets/images/enzian-icon.png").convert("RGB").resize((size,size),Image.Resampling.LANCZOS)
mask=Image.new("L",(size*4,size*4),0)
ImageDraw.Draw(mask).rounded_rectangle((0,0,size*4-1,size*4-1),radius=round(size*4*0.23),fill=255)
mask=mask.resize((size,size),Image.Resampling.LANCZOS)
cover.paste(icon,(px(568),px(33)),mask)
cover.save(root/"assets/images/gentian-cover-updated.webp",format="WEBP",lossless=True)
# Convert the approved Vialta artwork to an optimized web asset.
with Image.open("assets/images/vialta-cover-approved.png") as artwork:
    assert artwork.width == 1774 and artwork.height == 887, artwork.size
    artwork.convert("RGB").save(root/"assets/images/vialta-cover-approved.webp",format="WEBP",quality=90,method=6)

for tr in (False,True):
    page=root/("tr/apps/index.html" if tr else "apps/index.html")
    doc=page.read_text(encoding="utf-8")
    start=doc.index('<section class="app-list-grid">')
    end=doc.index("</section>",start)
    section=doc[start:end]
    cards=re.findall(r'<article class="app-list-card showcase-app-list-card">.*?</article>',section,re.S)
    assert len(cards)==2,page
    gentian,old=cards
    new=gentian.replace("Gentian – Swiss Alps","Gentian - Swiss Alps").replace("Enzian – Swiss Alps","Gentian - Swiss Alps")
    new,n=re.subn(r'<span class="showcase-logo showcase-logo-gentian"[^>]*></span>','<img class="showcase-logo" src="/assets/images/enzian-icon.png" alt="Gentian app icon" width="54" height="54">',new,count=1)
    assert n==1 and "gentian-cover.webp" in new,page
    new=new.replace("gentian-cover.webp","gentian-cover-updated.webp")
    assert "Gentian - Swiss Alps" in new and "Enzian" not in new,page
    vialta=old.replace("Swiss Alpine Routes original red app icon","Vialta app icon").replace("swiss-alpine-icon.png","vialta-icon.png").replace("Swiss Alpine Routes","Vialta").replace("https://isvicrerotam.com/","https://vialta.ch/")
    labels=("Adım adım navigasyon","Sesli yönlendirme","Rota planlayıcı","3D arazi","Resmî rotalar","İsviçre Top 100","Dağ güvenliği","Acil yardım","Çevrimdışı haritalar","Gizlilik") if tr else ("Turn-by-turn navigation","Voice guidance","Route planner","3D terrain","Official routes","Swiss Top 100","Mountain safety","Emergency help","Offline maps","Privacy")
    gallery='<div class="vialta-preview" role="region" tabindex="0" aria-label="'+("Vialta ekran görüntüleri" if tr else "Vialta screenshots")+'">'
    for i,label in enumerate(labels,1):
        url=f"https://vialta.ch/assets/screens-vialta/{i:02}.png"
        gallery+=f'<a href="{url}" target="_blank" rel="noopener noreferrer"><img src="{url}" width="1320" height="2868" loading="lazy" decoding="async" alt="{label}"></a>'
    gallery+='</div>'
    vialta,n=re.subn(r'(<a class="app-list-poster showcase-cover"[^>]*>).*?</a>',lambda m:m.group(1)+'<img src="/assets/images/vialta-cover-approved.webp" alt="Vialta promotional artwork" width="1774" height="887" loading="lazy" decoding="async"></a>',vialta,count=1,flags=re.S)
    assert n==1 and "swiss-alpine-cover.webp" not in vialta,page
    section=section.replace(gentian,new,1).replace(old,vialta,1)
    css='<style id="vialta-app-previews">.app-list-card .vialta-preview{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x mandatory;margin:0 24px;width:calc(100% - 48px);aspect-ratio:2.18/1;border-radius:14px;min-width:0;align-items:stretch;background:transparent;scrollbar-width:thin}.app-list-card .vialta-preview a{flex:0 0 auto;height:100%;aspect-ratio:1320/2868;scroll-snap-align:start;display:block}.app-list-card .vialta-preview img{display:block;height:100%;width:100%;object-fit:contain;border-radius:8px}@media(max-width:760px){.app-list-card .vialta-preview{margin:0 15px;width:calc(100% - 30px);border-radius:10px}}</style>'
    doc=doc[:start]+section+doc[end:]
    assert "enzian-icon.png" in doc and "vialta-icon.png" in doc and doc.count("/assets/images/vialta-cover-approved.webp")==1
    page.write_text(doc,encoding="utf-8")
    print("PASS:",page)

    # Synchronize the same two products on the homepage and Shop, in both languages.
    home=root/("tr/index.html" if tr else "index.html")
    doc=home.read_text(encoding="utf-8")
    start=doc.index('id="featured-apps"')
    end=doc.index("</section>",start)
    section=doc[start:end]
    cards=re.findall(r'<a class="home-app sar-promo-card"[^>]*>.*?</a>',section,re.S)
    assert len(cards)==2,home
    gentian,old=cards
    g=gentian.replace("Gentian – Swiss Alps","Gentian - Swiss Alps").replace("gentian-cover.webp","gentian-cover-updated.webp")
    g,n=re.subn(r'<span class="app-symbol gentian"[^>]*></span>','<img class="sar-app-icon" src="/assets/images/enzian-icon.png" alt="Gentian app icon" width="56" height="56">',g,count=1)
    assert n==1 and "gentian-cover-updated.webp" in g and "Gentian - Swiss Alps" in g,home
    v=old.replace("Swiss Alpine Routes original app icon with white mountain on red background","Vialta app icon").replace("swiss-alpine-icon.png","vialta-icon.png").replace("Swiss Alpine Routes","Vialta")
    # Use four genuine current screenshots in the compact homepage thumbnail.
    # The full ten-image gallery remains accessible through the existing app link.
    tiles='<div class="home-vialta-preview" aria-label="Vialta screenshots">'
    for i in (1,2,3,4):
        tiles+=f'<img src="https://vialta.ch/assets/screens-vialta/{i:02}.png" alt="{labels[i-1]}" width="1320" height="2868" loading="lazy" decoding="async">'
    tiles+='</div>'
    v,n=re.subn(r'(<img class="sar-promo-image"[^>]*?)src="[^"]+"([^>]*?)alt="[^"]+"',lambda m:m.group(1)+'src="/assets/images/vialta-cover-approved.webp"'+m.group(2)+'alt="Vialta promotional artwork"',v,count=1)
    assert n==1 and "swiss-alpine-cover.webp" not in v and "vialta-icon.png" in v and "/assets/images/vialta-cover-approved.webp" in v,home
    section=section.replace(gentian,g,1).replace(old,v,1)
    home_css='<style id="home-vialta-preview">.portfolio-shop-grid .home-vialta-preview{display:flex;justify-content:center;align-items:center;gap:3px;aspect-ratio:2.27/1;width:100%;overflow:hidden;border-radius:13px;border:1px solid rgba(17,43,61,.11);background:#10283e;box-sizing:border-box}.portfolio-shop-grid .home-vialta-preview img{display:block;width:calc((100% - 9px)/4);height:100%;object-fit:contain;min-width:0;margin:0;border-radius:3px}@media(max-width:650px){.portfolio-shop-grid .home-vialta-preview{aspect-ratio:2.18/1}}</style>'
    doc=doc[:start]+section+doc[end:]
    home.write_text(doc,encoding="utf-8")
    print("PASS:",home)

    shop=root/("tr/shop/index.html" if tr else "shop/index.html")
    doc=shop.read_text(encoding="utf-8")
    start=doc.index('<section class="shop-section" id="apps">')
    end=doc.index("</section>",start)
    section=doc[start:end]
    cards=re.findall(r'<article class="shop-product showcase-product">.*?</article>',section,re.S)
    assert len(cards)==2,shop
    gentian,old=cards
    g=gentian.replace("Gentian – Swiss Alps","Gentian - Swiss Alps").replace("gentian-cover.webp","gentian-cover-updated.webp")
    g,n=re.subn(r'<span class="showcase-logo showcase-logo-gentian"[^>]*></span>','<img class="showcase-logo" src="/assets/images/enzian-icon.png" alt="Gentian app icon" width="54" height="54">',g,count=1)
    assert n==1 and "gentian-cover-updated.webp" in g and "Gentian - Swiss Alps" in g,shop
    v=old.replace("Swiss Alpine Routes original red app icon","Vialta app icon").replace("swiss-alpine-icon.png","vialta-icon.png").replace("Swiss Alpine Routes","Vialta").replace("https://isvicrerotam.com/","https://vialta.ch/")
    v,n=re.subn(r'<div class="shop-app-cover-frame showcase-cover">.*?</div>',lambda _:gallery,v,count=1,flags=re.S)
    assert n==1 and "swiss-alpine-cover.webp" not in v and "vialta-icon.png" in v,shop
    section=section.replace(gentian,g,1).replace(old,v,1)
    shop_css='<style id="shop-vialta-previews">.shop-product .vialta-preview{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x mandatory;width:100%;aspect-ratio:2.18/1;border-radius:13px;margin:0 0 18px;min-width:0;align-items:stretch;scrollbar-width:thin}.shop-product .vialta-preview a{display:block;flex:0 0 auto;height:100%;aspect-ratio:1320/2868;scroll-snap-align:start}.shop-product .vialta-preview img{display:block;width:100%;height:100%;object-fit:contain;border-radius:8px;box-shadow:none}</style>'
    doc=(doc[:start]+section+doc[end:]).replace("</head>",shop_css+"</head>",1)
    shop.write_text(doc,encoding="utf-8")
    print("PASS:",shop)

# Refresh the Vialta product detail pages, without changing their existing URLs
# or any other portfolio content. Use the same approved cover and official
# screenshot assets already maintained on the Vialta website.
for tr in (False, True):
    page = root / ("tr/apps/swiss-alpine-routes/index.html" if tr else "apps/swiss-alpine-routes/index.html")
    doc = page.read_text(encoding="utf-8")
    labels = ("Adım adım navigasyon", "Sesli yönlendirme", "Rota planlayıcı", "3D arazi", "Resmî rotalar", "İsviçre Top 100", "Dağ güvenliği", "Acil yardım", "Çevrimdışı haritalar", "Gizlilik") if tr else ("Turn-by-turn navigation", "Voice guidance", "Route planner", "3D terrain", "Official routes", "Swiss Top 100", "Mountain safety", "Emergency help", "Offline maps", "Privacy")
    cover_url = "/assets/images/vialta-cover-approved.webp"
    alt = "Vialta tanıtım görseli" if tr else "Vialta promotional artwork"
    doc, hero_count = re.subn(r'<img class="sar-hero"[^>]*>', lambda _: f'<img class="sar-hero" src="{cover_url}" alt="{alt}" width="1774" height="887" decoding="async">', doc, count=1)
    assert hero_count == 1, page
    gallery = '<div class="sar-shots">'
    for i, label in enumerate(labels, 1):
        url = f"https://vialta.ch/assets/screens-vialta/{i:02}.png"
        gallery += f'<a href="{url}" target="_blank" rel="noopener noreferrer"><img src="{url}" alt="{label}" width="1320" height="2868" loading="lazy" decoding="async"></a>'
    gallery += "</div>"
    doc, gallery_count = re.subn(r'<div class="sar-shots">.*?</div>', lambda _: gallery, doc, count=1, flags=re.S)
    assert gallery_count == 1, page
    doc = re.sub(r'https?://(?:www\.)?isvicrerotam\.com/?(?=["\'])', "https://vialta.ch/", doc)
    # Keep sharing previews consistent with the visible approved artwork.
    doc = doc.replace("https://bulentimat.ch/assets/images/swiss-alpine-cover.webp", "https://bulentimat.ch/assets/images/vialta-cover-approved.webp")
    # Preserve the actual 2:1 cover dimensions at every viewport, overriding
    # legacy portrait hero sizing. Never crop or stretch the approved artwork.
    css = """<style id="vialta-detail-gallery">
.sar-product img.sar-hero, img.sar-hero[src="/assets/images/vialta-cover-approved.webp"] {
    display: block;
    box-sizing: border-box;
    width: 100% !important;
    max-width: 100% !important;
    height: auto !important;
    min-height: 0 !important;
    max-height: none !important;
    aspect-ratio: 1774 / 887 !important;
    object-fit: contain !important;
    object-position: center;
}
.sar-product .sar-shots {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 12px;
    width: 100%;
    min-width: 0;
}
.sar-product .sar-shots a { display: block; min-width: 0; }
.sar-product .sar-shots img {
    display: block;
    width: 100% !important;
    max-width: 100%;
    height: auto !important;
    min-height: 0 !important;
    max-height: none !important;
    aspect-ratio: 1320 / 2868;
    object-fit: contain !important;
}
@media (max-width: 1000px) {
    .sar-product .sar-shots { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 760px) {
    .sar-product .sar-shots { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
}
</style>"""
    doc = doc.replace("</head>", css + "</head>", 1)
    assert "https://vialta.ch/" in doc and "isvicrerotam.com" not in doc, page
    for i in range(1, 11):
        assert doc.count(f'src="https://vialta.ch/assets/screens-vialta/{i:02}.png"') == 1, (page, i)
    assert (root / "assets/images/vialta-cover-approved.webp").is_file(), page
    page.write_text(doc, encoding="utf-8")
    print("PASS: Vialta product detail, approved cover, ten ordered screenshots and official website:", page)
