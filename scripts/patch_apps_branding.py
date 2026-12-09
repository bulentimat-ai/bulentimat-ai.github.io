from pathlib import Path
import base64, re, sys
root=Path(sys.argv[1])
for name in ("enzian","vialta"):
    raw=base64.b64decode(Path(f"assets/images/{name}-icon.png.b64").read_text().strip(),validate=True)
    assert raw.startswith(b"\x89PNG\r\n\x1a\n")
    (root/f"assets/images/{name}-icon.png").write_bytes(raw)
# Update only the Apps promotional cover; retain the original artwork for other pages.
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
    vialta,n=re.subn(r'<a class="app-list-poster showcase-cover"[^>]*>.*?</a>',lambda _:gallery,vialta,count=1,flags=re.S)
    assert n==1 and "swiss-alpine-cover.webp" not in vialta,page
    section=section.replace(gentian,new,1).replace(old,vialta,1)
    css='<style id="vialta-app-previews">.app-list-card .vialta-preview{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x mandatory;margin:0 24px;width:calc(100% - 48px);aspect-ratio:2.18/1;border-radius:14px;min-width:0;align-items:stretch;background:transparent;scrollbar-width:thin}.app-list-card .vialta-preview a{flex:0 0 auto;height:100%;aspect-ratio:1320/2868;scroll-snap-align:start;display:block}.app-list-card .vialta-preview img{display:block;height:100%;width:100%;object-fit:contain;border-radius:8px}@media(max-width:760px){.app-list-card .vialta-preview{margin:0 15px;width:calc(100% - 30px);border-radius:10px}}</style>'
    doc=(doc[:start]+section+doc[end:]).replace("</head>",css+"</head>",1)
    assert "enzian-icon.png" in doc and "vialta-icon.png" in doc and doc.count("https://vialta.ch/assets/screens-vialta/")==20
    page.write_text(doc,encoding="utf-8")
    print("PASS:",page)
