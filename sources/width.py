"""Pernato 1.5: narrow the full family by 1/1.029 horizontally.
Preserves heights, character coverage, weight classes and layout features.
"""
import math,sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.ttLib.ttVisitor import TTVisitor
from fontTools.ttLib.tables import otTables
from fontTools.misc.fixedTools import otRound
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates

src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
factor=1/1.029
def scale(x):return otRound(x*factor)
class HorizontalScaleVisitor(TTVisitor):pass
@HorizontalScaleVisitor.register_attrs((
    (otTables.ValueRecord,('XAdvance','XPlacement')),
    (otTables.Anchor,('XCoordinate',)),
    (otTables.CaretValue,('Coordinate',)),
))
def visit(visitor,obj,attr,value):
    setattr(obj,attr,scale(value))

f=TTFont(src);glyf=f['glyf'];metrics=f['hmtx'].metrics
for n in f.getGlyphOrder():
    g=glyf[n]
    if g.isComposite():raise ValueError('Expected decomposed outlines')
    adv,lsb=metrics[n]
    if hasattr(g,'coordinates'):
        g.coordinates=GlyphCoordinates([(scale(x),y) for x,y in g.coordinates])
        g.recalcBounds(glyf)
    metrics[n]=(scale(adv),scale(lsb))
for table in ('GPOS','GDEF'):
    if table in f:HorizontalScaleVisitor().visit(f[table].table)
for name in ('xMin','xMax'):
    setattr(f['head'],name,scale(getattr(f['head'],name)))
for name in ('advanceWidthMax','minLeftSideBearing','minRightSideBearing','xMaxExtent','caretOffset'):
    setattr(f['hhea'],name,scale(getattr(f['hhea'],name)))
for name in ('xAvgCharWidth','ySubscriptXSize','ySubscriptXOffset','ySuperscriptXSize','ySuperscriptXOffset'):
    setattr(f['OS/2'],name,scale(getattr(f['OS/2'],name)))
angle=math.degrees(math.atan(math.tan(math.radians(f['post'].italicAngle))*factor))
f['post'].italicAngle=angle
f['hhea'].caretSlopeRun=otRound(math.tan(math.radians(-angle))*f['hhea'].caretSlopeRise)
for rec in f['name'].names:
    if rec.nameID==5:rec.string='Version 1.700'.encode(rec.getEncoding())
    elif rec.nameID==3:rec.string=rec.toUnicode().replace('1.400','1.700').encode(rec.getEncoding())
f['head'].fontRevision=1.7;f.recalcTimestamp=False;f.recalcBBoxes=True
f.save(out/src.name)
w=TTFont(out/src.name);w.flavor='woff2';w.save(out/src.with_suffix('.woff2').name)
print(src.name, 'horizontal multiplier', round(factor,8), 'italic angle',round(angle,3))
