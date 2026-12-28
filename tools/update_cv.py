"""Updates the CV PDF in place-style: latest TPAC figures, a clear portfolio button, footer link, clickable contacts.
Usage: python3 update_cv.py SRC.pdf OUT.pdf"""
import sys
import pymupdf as fitz
SRC, OUT = sys.argv[1], sys.argv[2]
REG='/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf';BOLD='/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf'
FR=fitz.Font(fontfile=REG);FB=fitz.Font(fontfile=BOLD)
NAVY=fitz.sRGB_to_pdf(0x18344b);GREY=fitz.sRGB_to_pdf(0x53616c);GOLD=fitz.sRGB_to_pdf(0xD4A64A)
URL='https://abdullahhabashy.me';RIGHT=545.0
d=fitz.open(SRC)
def find_line(pg, needle):
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            t=''.join(s['text'] for s in l['spans'])
            if needle in t: return l,t
    raise SystemExit('not found: '+needle)
edits=[(0,'Currently leading the TPAC roadshow','vendors and reporting through to close. Leading the TPAC roadshow at 149.5% of booked impressions and a'),
 (0,'CPM 36% below booked','CPM 34% below booked (interim). Leads a 13-person team, runs events and bilingual website projects, and builds'),
 (0,'120.1M impressions delivered','and YouTube; 168.1M impressions delivered with 97.8% of the budget spent (interim, 21 Dec 2026).')]
plan=[]
for pno,needle,new in edits:
    pg=d[pno];l,old=find_line(pg,needle);s=l['spans'][0];x0,y0,x1,y1=l['bbox']
    plan.append((pno,x0,s['origin'][1],s['size'],s['color'],new))
    pg.add_redact_annot(fitz.Rect(x0-.5,y0+1.2,max(x1,x0+FR.text_length(new,s['size']))+1,y1-1.2))
foot=[]
for pno,pg in enumerate(d):
    l,old=find_line(pg,'Marketing, Media & Communications Lead | Page');foot.append((pno,l['spans'][0]['origin'][1]))
    pg.add_redact_annot(fitz.Rect(300,805,548,822))
for p in d: p.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE,graphics=fitz.PDF_REDACT_LINE_ART_NONE)
for pno,x0,by,size,color,new in plan:
    d[pno].insert_text(fitz.Point(x0,by),new,fontsize=size,fontname='CarR',fontfile=REG,color=fitz.sRGB_to_pdf(color))
for pno,by in foot:
    pg=d[pno];a='Abdullah Habashy | Marketing, Media & Communications Lead | ';b='abdullahhabashy.me';c=f' | Page {pno+1}'
    wa,wb,wc=FR.text_length(a,8),FB.text_length(b,8),FR.text_length(c,8);x=RIGHT-(wa+wb+wc)
    pg.insert_text(fitz.Point(x,by),a,fontsize=8,fontname='CarR',fontfile=REG,color=GREY)
    pg.insert_text(fitz.Point(x+wa,by),b,fontsize=8,fontname='CarB',fontfile=BOLD,color=NAVY)
    pg.insert_text(fitz.Point(x+wa+wb,by),c,fontsize=8,fontname='CarR',fontfile=REG,color=GREY)
    pg.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(x+wa,by-8,x+wa+wb,by+2),'uri':URL})
pg=d[0];lab='PORTFOLIO';url='abdullahhabashy.me'
wl=FB.text_length(lab,8);wu=FB.text_length(url,12);padx=12;y0=40;h=32
w=max(wl,wu)+2*padx;r=fitz.Rect(RIGHT-w,y0,RIGHT,y0+h)
# the button is drawn as vector outlines, not text, so ATS parsers don't read "PORTFOLIO" between the name and the title.
# The URL stays readable as text in the Portfolio section and the footers.
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
tt=TTFont(BOLD);gs=tt.getGlyphSet();cm=tt.getBestCmap();upm=tt['head'].unitsPerEm
def outline(text,size,x,y):
    pen=SVGPathPen(gs);k=size/upm
    for ch in text:
        g=cm[ord(ch)];gs[g].draw(TransformPen(pen,(k,0,0,-k,x,y)));x+=gs[g].width*k
    return pen.getCommands()
svg=(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
     f'<rect width="{w}" height="{h}" rx="{.18*h}" fill="#18344b"/>'
     f'<path fill="#D4A64A" d="{outline(lab,8,padx,12)}"/>'
     f'<path fill="#ffffff" d="{outline(url,12,padx,25.5)}"/></svg>')
btn=fitz.open('pdf',fitz.open(stream=svg.encode(),filetype='svg').convert_to_pdf())
pg.show_pdf_page(r,btn,0)
pg.insert_link({'kind':fitz.LINK_URI,'from':r,'uri':URL})
l,t=find_line(pg,'abdullahhabashyy@gmail.com');s=l['spans'][0];x0,ya,x1,yb=l['bbox']
for txt,uri in [('abdullahhabashyy@gmail.com','mailto:abdullahhabashyy@gmail.com'),('linkedin.com/in/abdullah-ahmed90','https://www.linkedin.com/in/abdullah-ahmed90')]:
    i=t.index(txt);xa=x0+FR.text_length(t[:i],s['size']);pg.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(xa,ya,xa+FR.text_length(txt,s['size']),yb),'uri':uri})
# portfolio section on page 2, same spacing as the sections above it
pg2=d[1];l,t=find_line(pg2,'Availability:');base=l['spans'][0]['origin'][1]
hb=base+24.15;rule=hb+5.35;tb=hb+20.25
pg2.insert_text(fitz.Point(50.5,hb),'PORTFOLIO',fontsize=11,fontname='CarB',fontfile=BOLD,color=NAVY)
pg2.draw_line(fitz.Point(50.4,rule),fitz.Point(544.85,rule),color=NAVY,width=.75)
u='abdullahhabashy.me';rest=' | Campaign media, a results dashboard and case studies, in English and Arabic.'
pg2.insert_text(fitz.Point(50.5,tb),u,fontsize=10.5,fontname='CarB',fontfile=BOLD,color=NAVY)
wu2=FB.text_length(u,10.5)
pg2.insert_text(fitz.Point(50.5+wu2,tb),rest,fontsize=10.5,fontname='CarR',fontfile=REG,color=(0,0,0))
pg2.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(50.5,tb-10,50.5+wu2,tb+3),'uri':URL})
d.set_metadata({**d.metadata,'title':'Abdullah Habashy - Marketing, Media & Communications Lead CV','author':'Abdullah Habashy'})
d.save(OUT,garbage=3,deflate=True)
print('ok',OUT,'button',r)
