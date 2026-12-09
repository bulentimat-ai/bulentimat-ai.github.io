from pathlib import Path
from io import BytesIO
import hashlib
import re
import sys
from PIL import Image
import fitz

root = Path(sys.argv[1])
# Front-face corners in the original author-supplied 1080x1350 artwork.
books = {
    'husky': ('awooo-the-tale-of-a-husky', ((153,428),(508,458),(508,1075),(153,1114)), 6),
    'chronicles': ('awooo-chronicles', ((147,428),(508,458),(508,1075),(147,1114)), 4),
    'seven-went-up': ('seven-went-up', ((140,428),(508,458),(508,1075),(140,1114)), 12),
}
def perspective_coefficients(corners, width, height):
    points = ((0,0),(width,0),(width,height),(0,height))
    a = []
    for (x,y),(u,v) in zip(points,corners):
        a.append([x,y,1,0,0,0,-u*x,-u*y,u])
        a.append([0,0,0,x,y,1,-v*x,-v*y,v])
    for i in range(8):
        j=max(range(i,8),key=lambda j:abs(a[j][i])); a[i],a[j]=a[j],a[i]
        d=a[i][i]; a[i]=[v/d for v in a[i]]
        for j in range(8):
            if j != i:
                d=a[j][i]; a[j]=[v-d*w for v,w in zip(a[j],a[i])]
    return tuple(row[-1] for row in a)

def page_signature(page):
    return (tuple(page.rect),page.get_text(),hashlib.sha256(page.get_pixmap().samples).hexdigest())

for prefix,(slug,corners,expected) in books.items():
    pdf=root/'assets/previews'/f'{slug}-preview.pdf'
    artwork=root/'assets/images'/f'{prefix}-new-cover-20261209.jpg'
    with Image.open(artwork) as source:
        assert source.size==(1080,1350), artwork
        original=fitz.open(pdf)
        assert len(original)==expected and not original[0].get_text().strip() and original[0].get_images(),pdf
        rect=original[0].rect
        h=1200; w=round(h*rect.width/rect.height)
        cover=source.convert('RGB').transform((w,h),Image.Transform.PERSPECTIVE,perspective_coefficients(corners,w,h),resample=Image.Resampling.BICUBIC)
        jpeg=BytesIO(); cover.save(jpeg,format='JPEG',quality=94,subsampling=0,optimize=True)
        before=[page_signature(p) for p in original][1:]
        out=fitz.open(); first=out.new_page(width=rect.width,height=rect.height)
        first.insert_image(first.rect,stream=jpeg.getvalue())
        out.insert_pdf(original,from_page=1,to_page=len(original)-1,links=True,annots=True)
        out.set_metadata(original.metadata)
        toc=original.get_toc()
        if toc: out.set_toc(toc)
        temp=pdf.with_suffix('.tmp.pdf'); out.save(temp,garbage=4,deflate=True)
        out.close(); original.close()
    with fitz.open(temp) as result:
        assert len(result)==expected
        assert [page_signature(p) for p in result][1:]==before, ('Interior changed',pdf)
        assert result[0].get_images() and result[0].rect==rect
        assert result[0].get_pixmap().width>0
    temp.replace(pdf)
    print(f'PASS {pdf.name}: new front cover; {expected-1} interior pages pixel- and text-identical.')
    filename=pdf.name
    for page in root.rglob('*.html'):
        doc=page.read_text(encoding='utf-8')
        updated=re.sub(re.escape(filename)+r'(?:\?[^"\s<>#&]*)?',filename+'?v=20261209-cover',doc)
        if updated!=doc: page.write_text(updated,encoding='utf-8')
