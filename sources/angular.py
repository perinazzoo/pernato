"""Pernato 1.3: optical numeral and bowl refinement of the OFL family.

Build after refine.py. Redraw 7 with straight diagonals and 6/9 with a
firmer bowl/terminal; gently square selected rounded forms. Preserve
advances, posture, vertical metrics, coverage and OpenType features.
"""
import math, sys, re, unicodedata
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen
from fontTools.misc.transform import Transform
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

src=Path(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
f=TTFont(src); glyf=f['glyf']; order=f.getGlyphOrder()
slant=math.tan(math.radians(-f['post'].italicAngle))
weight=f['OS/2'].usWeightClass
old_metrics=dict(f['hmtx'].metrics)
cmap=f.getBestCmap(); reverse={}
for c,n in cmap.items(): reverse.setdefault(n,chr(c))
def unslant(x,y): return x-slant*y,y
def bounds(points): return min(x for x,y in points),min(y for x,y in points),max(x for x,y in points),max(y for x,y in points)
def numeric_kind(n):
    m=re.fullmatch(r'(seven|nine|six)(?:\.(?:dnom|numr|subs|sups|tnum|pnum|lf|osf))?',n)
    return m.group(1) if m else None
def draw7(p):
    # Straight diagonal; the flat top and firm angled foot retain the
    # existing width, stem weight, and characteristic cap.
    lighter=max(0,(800-weight)/100)
    top=.737+.038*lighter
    for i,pt in enumerate([(0.033,1),(1,1),(1,.78+.038*lighter),(.61,0),(.145+.077*lighter,0),(.56+.07*lighter,top),(0,top)]):
        (p.moveTo if i==0 else p.lineTo)(pt)
    p.closePath()
def draw9(p, light):
    # Flatten the upper bowl slightly, retain a rounded outer shoulder,
    # and use a clean, angled cut at the tail and a more angular junction.
    lighter=max(0,light-1)
    p.moveTo((.465,0))
    p.curveTo((.255,0),(.092,.102),(.049,.238))
    p.lineTo((.335-.012*light,.322))
    p.lineTo((.373-.018*lighter,.263-.026*lighter))
    p.curveTo((.405,.219-.026*lighter),(.444,.216-.026*lighter),(.48,.216-.026*lighter))
    p.curveTo((.585+.018*lighter,.216-.026*lighter),(.633+.035*lighter,.292),(.637+.04*lighter,.407))
    p.lineTo((.637+.04*lighter,.422))
    p.lineTo((.564,.39))
    p.curveTo((.524,.374),(.468,.368),(.409,.368))
    p.curveTo((.152,.368),(0,.49),(0,.672))
    p.curveTo((0,.879),(.161,1),(.48,1))
    p.curveTo((.835,1),(1,.809),(1,.513))
    p.curveTo((1,.205),(.82,0),(.465,0))
    p.closePath()
    # Counter: a slightly squared, restrained bowl; open it up for 800.
    left=.366-.032*light; right=.642+.024*light; bottom=.575-.02*light; top=.787+.02*light
    cx=(left+right)/2; cy=(bottom+top)/2
    p.moveTo((cx,bottom))
    p.curveTo((right-.018,bottom),(right,cy-.025),(right,cy))
    p.curveTo((right,cy+.058),(right-.043,top),(cx,top))
    p.curveTo((left+.044,top),(left,cy+.052),(left,cy))
    p.curveTo((left,cy-.065),(left+.042,bottom),(cx,bottom))
    p.closePath()
def redraw(n,kind):
    old=glyf[n]
    if old.numberOfContours<=0: return
    coordinates,_,_=old.getCoordinates(glyf)
    x0,y0,x1,y1=bounds([unslant(*pt) for pt in coordinates])
    # Apply the normalized drawing at the existing design bounds and slant.
    # Rotating the 9 provides the corresponding 6 with matching construction.
    w=x1-x0; h=y1-y0
    if kind=='six':
        transform=Transform(-w,0,-slant*h,-h,x1+slant*y1,y1)
    else: transform=Transform(w,0,slant*h,h,x0+slant*y0,y0)
    t=TTGlyphPen(None); p=TransformPen(Cu2QuPen(t,max_err=0.8,reverse_direction=False),transform)
    if kind=='seven':draw7(p)
    else:draw9(p,(900-weight)//100)
    g=t.glyph();g.recalcBounds(glyf)
    if g.numberOfContours!=old.numberOfContours:raise RuntimeError(n)
    # Center on original visual ink center to preserve perceived spacing.
    shift=round(((old.xMin+old.xMax)-(g.xMin+g.xMax))/2)
    if shift:
        g.coordinates.translate((shift,0));g.recalcBounds(glyf)
    glyf[n]=g;f['hmtx'][n]=(old_metrics[n][0],g.xMin)

# Gently flatten round bowls, preserving extremal dimensions. Apply only to
# standalone round outlines and their accented variants, not straight strokes.
round_letters=set('OoCcGQqbcdep')
round_digits={'zero','eight','two','three','five'}
def square_bowls(n):
    c=reverse.get(n,''); base=unicodedata.normalize('NFD',c)[0] if c else ''
    if base not in round_letters and n.split('.')[0] not in round_digits:return False
    g=glyf[n]
    if g.numberOfContours<=0:return False
    coords,ends,flags=g.getCoordinates(glyf)
    pts=list(coords); start=0; result=[]
    for end in ends:
        chunk=pts[start:end+1]; start=end+1
        uns=[unslant(*p) for p in chunk]
        x0,y0,x1,y1=bounds(uns); rx=(x1-x0)/2; ry=(y1-y0)/2
        if min(rx,ry)<40:
            result.extend(chunk); continue
        cx=x0+rx;cy=y0+ry
        # Small, smooth diagonal expansion (zero at the cardinal extrema)
        # makes circular outlines subtly more rectilinear without polygonizing.
        strength=.15 if n.split('.')[0] in round_digits else .085
        for x,y in uns:
            u=(x-cx)/rx;v=(y-cy)/ry
            xx=x+strength*rx*u*(1-abs(u))*abs(v)
            yy=y+strength*ry*v*(1-abs(v))*abs(u)
            result.append((round(xx+slant*yy),round(yy)))
    if len(result)!=len(pts):raise RuntimeError(n)
    g.coordinates=GlyphCoordinates(result);g.recalcBounds(glyf)
    f['hmtx'][n]=(old_metrics[n][0],g.xMin);return True

numbers=[]; bowls=[]
for n in order:
    kind=numeric_kind(n)
    if kind: redraw(n,kind);numbers.append(n)
    elif square_bowls(n):bowls.append(n)
assert all(f['hmtx'][n][0]==old_metrics[n][0] for n in order)
for rec in f['name'].names:
    if rec.nameID==5:rec.string='Version 1.300'.encode(rec.getEncoding())
    elif rec.nameID==3:rec.string=rec.toUnicode().replace('1.100','1.300').replace('1.200','1.300').encode(rec.getEncoding())
    elif rec.nameID==10:rec.string='OFL derivative with refined optical spacing, sharpened terminals, angular numerals and restrained bowl refinement; display use.'.encode(rec.getEncoding())
f['head'].fontRevision=1.3;f.recalcTimestamp=False
f.save(out/src.name)
w=TTFont(out/src.name);w.flavor='woff2';w.save(out/src.with_suffix('.woff2').name)
print(src.name, len(numbers),'redrawn numerals;',len(bowls),'optically refined bowls')
