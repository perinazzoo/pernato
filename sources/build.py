"""Pernato: a customized SIL-OFL Libre Franklin derivative.
Build: pip install fonttools brotli skia-pathops; python build.py LibreFranklin-Italic.ttf ./output
"""
from pathlib import Path
import math, sys, unicodedata, copy
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.basePen import AbstractPen
import pathops

SOURCE=Path(sys.argv[1] if len(sys.argv)>1 else "LibreFranklin-Italic.ttf")
OUT=Path(sys.argv[2] if len(sys.argv)>2 else "output")
OUT.mkdir(parents=True,exist_ok=True)
NAME='Pernato'
weight_class = int(sys.argv[3]) if len(sys.argv)>3 else 900
if weight_class not in (500,600,700,800,900): raise ValueError('Supported weights: 500, 600, 700, 800 and 900')
family_weight = {500:'Medium',600:'SemiBold',700:'Bold',800:'ExtraBold',900:'Black'}[weight_class]
is_italic = TTFont(SOURCE)['post'].italicAngle != 0
font_style = family_weight + (' Italic' if is_italic else '')
style_key = font_style.replace(' ', '')
FONT_PS='Pernato-' + style_key
font=instantiateVariableFont(TTFont(SOURCE),{"wght":weight_class},inplace=True)
glyphset=font.getGlyphSet()
glyphorder=font.getGlyphOrder()
cmap=font.getBestCmap()
rev={}
for code,g in cmap.items():
    if code <= 0x10FFFF: rev.setdefault(g,chr(code))
shear=math.tan(math.radians(9.5))-math.tan(math.radians(8.0)) if is_italic else 0
xs={'P':.965,'r':.97,'o':1.004,'c':1.033,'e':1.015,'l':1.015,'p':1.00}
def category(n):
    c=rev.get(n,'')
    if c:
        d=unicodedata.normalize('NFD',c)
        return d[0],unicodedata.category(c)
    p=n.split('.')[0]
    if len(p)==1: return p,unicodedata.category(p)
    return '', ''
def ymap(y,lower):
    if not lower: return y
    if y<0: return y*1.10
    if y<=530: return y*1.0377
    if y<=742: return 550+(y-530)*(192/212)
    return y
class MapPen(AbstractPen):
    def __init__(self,pen,fn): self.pen,self.fn=pen,fn
    def moveTo(self,p): self.pen.moveTo(self.fn(p))
    def lineTo(self,p): self.pen.lineTo(self.fn(p))
    def qCurveTo(self,*p): self.pen.qCurveTo(*(self.fn(v) if v is not None else None for v in p))
    def curveTo(self,*p): self.pen.curveTo(*(self.fn(v) for v in p))
    def closePath(self): self.pen.closePath()
    def endPath(self): self.pen.endPath()
    def addComponent(self,*args): raise ValueError('Unexpected component')

new={}
metrics={}
fail=[]
for n in glyphorder:
    rec=DecomposingRecordingPen(glyphset)
    glyphset[n].draw(rec)
    oldpath=pathops.Path()
    base,cat=category(n)
    def optical_terminal(p):
        x,y=p
        # Make the lower e aperture more horizontal, for a more decisive terminal;
        # c's top aperture has a slightly firmer finish. Keep accents intact.
        if base=='e' and x>405 and 85<y<195:
            y+=22*min(1,(x-405)/125)*min(1,(y-85)/25,(195-y)/15)
        if base=='c' and x>392 and 323<y<385:
            y+=12*min(1,(x-392)/135)*min(1,(y-323)/18,(385-y)/18)
        return x,y
    rec.replay(MapPen(oldpath.getPen(),optical_terminal))
    advance,lsb=font['hmtx'][n]
    if not rec.value:
        new[n]=TTGlyphPen(None).glyph()
        metrics[n]=(advance,0)
        continue
    base,cat=category(n)
    lower=cat.startswith('L') and base.islower()
    # The design has a slightly higher lower-case, restrained forward slant,
    # more robust verticals, and a compact P/r with more open c/e widths.
    xscale=xs.get(base,1.0)
    weight=22 if cat.startswith(('L','N')) or n=='.notdef' else 12
    if cat=='Mn' or advance==0: weight=8
    try:
        original=pathops.simplify(oldpath,clockwise=True)
        bounds=original.bounds
        if original.area==0: raise ValueError('empty outline')
        swollen=pathops.Path(original)
        swollen.stroke(weight,pathops.LineCap.BUTT_CAP,pathops.LineJoin.MITER_JOIN,2.0)
        expanded=pathops.op(original,swollen,pathops.PathOp.UNION,clockwise=True)
        expanded.convertConicsToQuads(0.15)
        if expanded.area<0.99*original.area:
            raise ValueError('Unexpected area loss')
    except Exception as exc:
        expanded=oldpath
        bounds=oldpath.bounds
        fail.append((n,str(exc)))
    x0,y0,x1,y1=bounds
    ex0,ey0,ex1,ey1=expanded.bounds
    # Preserve the baseline/cap alignment after widening strokes; preserve
    # overshoots, and avoid adding extra height to accents or punctuation.
    sy=(y1-y0)/(ey1-ey0) if ey1>ey0 else 1
    def point(p):
        x,y=p
        y=ymap(y0+(y-ey0)*sy,lower)
        return (x*xscale+shear*y,y)
    tpen=TTGlyphPen(None)
    mapped=MapPen(Cu2QuPen(tpen,max_err=.8,reverse_direction=False),point)
    expanded.draw(mapped)
    g=tpen.glyph()
    g.recalcBounds(None)
    new[n]=g
    # Add modest breathing room while keeping the character widths matched to
    # the optical width changes. Combining marks must stay zero advance.
    adv=round(advance*xscale+(15 if cat.startswith(('L','N')) and advance>0 else 0))
    if advance==0: adv=0
    metrics[n]=(adv, getattr(g,'xMin',0))
# Update after all glyphs have been decomposed from source.
font['glyf'].glyphs=new
font['hmtx'].metrics=metrics
for n in glyphorder:
    new[n].recalcBounds(font['glyf'])
# The glyf geometry is new; discard obsolete TrueType instructions and STAT.
for tag in ['prep','fpgm','cvt ','STAT','HVAR','VVAR','MVAR','DSIG']:
    if tag in font: del font[tag]
font['maxp'].maxSizeOfInstructions=0
font['post'].italicAngle=-9.5 if is_italic else 0
font['OS/2'].usWeightClass=weight_class
font['OS/2'].sxHeight=550
font['OS/2'].sCapHeight=742
font['OS/2'].fsType=0
font['OS/2'].achVendID='NONE'
font['OS/2'].fsSelection=((font['OS/2'].fsSelection|1)&~64) if is_italic else ((font['OS/2'].fsSelection|64)&~(1|32|512))
font['head'].macStyle = (font['head'].macStyle|2) if is_italic else (font['head'].macStyle&~3)
if weight_class==700:
    font['OS/2'].fsSelection=(font['OS/2'].fsSelection|32)&~64
    font['head'].macStyle|=1
elif weight_class in (500,600):
    font['OS/2'].fsSelection&=~32
    font['head'].macStyle&=~1
# Keep the full upstream copyright/OFL; remove trademark names for derivative.
nt=font['name']; origcopy=nt.getDebugName(0)
for k in [0,1,2,3,4,5,6,7,8,9,10,11,12,16,17,18,20,21,22,25,256,260,274]:
    nt.removeNames(nameID=k)
names={0:origcopy+'\nCopyright 2026 The Pernato Project Authors.',1:NAME if weight_class==700 else NAME+' '+family_weight,2:font_style if weight_class==700 else ('Italic' if is_italic else 'Regular'),3:'Pernato;1.000;'+style_key,4:NAME+' '+font_style,5:'Version 1.000',6:FONT_PS,8:'Pernato project',9:'Based on Libre Franklin by Pablo Impallari, Rodrigo Fuenzalida, Nhung Nguyen',10:'Modified OFL typeface with adjusted stroke weight, x-height, slant, proportions and spacing; display use.',16:NAME,17:font_style}
for k,v in names.items():
    nt.setName(v,k,3,1,0x409)
    if all(ord(c)<128 for c in v): nt.setName(v,k,1,0,0)
# Recalculate metrics, and preserve line metrics from the full family.
font.recalcBBoxes=True
font.recalcTimestamp=False
ttf=OUT/(FONT_PS+'.ttf')
font.flavor=None; font.save(ttf)
w=TTFont(ttf); w.flavor='woff2'; w.save(OUT/(FONT_PS+'.woff2'))
print(f'Built {len(glyphorder)} glyphs, {len(cmap)} mapped characters. Outline fallbacks: {len(fail)}')
if fail: print(fail[:40])
