from pathlib import Path
import base64, re, sys
root=Path(sys.argv[1])
for name in ("enzian","vialta"):
    raw=base64.b64decode(Path(f"assets/images/{name}-icon.png.b64").read_text().strip(),validate=True)
    assert raw.startswith(b"\x89PNG\r\n\x1a\n")
    (root/f"assets/images/{name}-icon.png").write_bytes(raw)
for tr in (False,True):
    page=root/("tr/apps/index.html" if tr else "apps/index.html")
    doc=page.read_text(encoding="utf-8")
    start=doc.index('<section class="app-list-grid">')
    end=doc.index("</section>",start)
    section=doc[start:end]
    cards=re.findall(r'<article class="app-list-card showcase-app-list-card">.*?</article>',section,re.S)
    assert len(cards)==2,page
    gentian,old=cards
    new=gentian.replace("Gentian – Swiss Alps","Enzian – Swiss Alps")
    new,n=re.subn(r'<span class="showcase-logo showcase-logo-gentian"[^>]*></span>','<img class="showcase-logo" src="/assets/images/enzian-icon.png" alt="Enzian app icon" width="54" height="54">',new,count=1)
    assert n==1 and "gentian-cover.webp" in new,page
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
