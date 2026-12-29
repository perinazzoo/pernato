"""Pernato 1.4: balance too-tight numeral pairs without changing glyphs
or advances. Uses a scanline measurement of the final TrueType outlines.
"""
import math,sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.otlLib.builder import buildPairPosGlyphs,buildLookup,buildValue

src=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
f=TTFont(src);gs=f.getGlyphSet();cmap=f.getBestCmap()
class ScanPen(BasePen):
    def __init__(self,gs):super().__init__(gs);self.ranges={};self.start=None;self.last=None
    def _moveTo(self,p): self.start=self.last=p
    def _lineTo(self,p):
        x0,y0=self.last;x1,y1=p;self.last=p
        if y0==y1:return
        for k in range(math.ceil(min(y0,y1)-.5),math.ceil(max(y0,y1)-.5)):
            y=k+.5;x=x0+(x1-x0)*(y-y0)/(y1-y0)
            if k not in self.ranges:self.ranges[k]=[x,x]
            else:self.ranges[k][0]=min(x,self.ranges[k][0]);self.ranges[k][1]=max(x,self.ranges[k][1])
    def _qCurveToOne(self,p1,p2):
        x0,y0=self.last;x1,y1=p1;x2,y2=p2
        steps=max(6,math.ceil((math.hypot(x1-x0,y1-y0)+math.hypot(x2-x1,y2-y1))/3))
        for i in range(1,steps+1):
            t=i/steps;u=1-t;self._lineTo((u*u*x0+2*u*t*x1+t*t*x2,u*u*y0+2*u*t*y1+t*t*y2))
    def _closePath(self):self._lineTo(self.start)
    def _endPath(self):pass
chars='0123456789.,'
rows={}
for ch in chars:
    p=ScanPen(gs);gs[cmap[ord(ch)]].draw(p);rows[ch]=p.ranges
weight=f['OS/2'].usWeightClass
pairs={};changes=[]
for a in chars:
    for b in chars:
        if not(a.isdigit() or b.isdigit()):continue
        ga,gb=cmap[ord(a)],cmap[ord(b)]
        overlap=rows[a].keys()&rows[b].keys()
        if not overlap:continue
        adv=f['hmtx'][ga][0]
        gap=min(adv+rows[b][y][0]-rows[a][y][1] for y in overlap)
        target=65 if weight==900 else 72
        if a+b in ('19','79'):target+=7
        if not (a.isdigit() and b.isdigit()):target-=5
        # Modest positive adjustments for the closest pairs only. There is
        # no global tracking change and already comfortable pairs stay intact.
        amount=max(0,5*math.ceil((target-gap)/5))
        if amount>=5:
            pairs[ga,gb]=(buildValue({'XAdvance':amount}),None)
            changes.append((a+b,round(gap,1),amount))
if pairs:
    gpos=f['GPOS'].table
    lookup=buildLookup(buildPairPosGlyphs(pairs,f.getReverseGlyphMap()))
    index=len(gpos.LookupList.Lookup)
    gpos.LookupList.Lookup.append(lookup);gpos.LookupList.LookupCount=len(gpos.LookupList.Lookup)
    for feature in gpos.FeatureList.FeatureRecord:
        if feature.FeatureTag=='kern':
            feature.Feature.LookupListIndex.append(index)
            feature.Feature.LookupCount=len(feature.Feature.LookupListIndex)
for rec in f['name'].names:
    if rec.nameID==5:rec.string='Version 1.400'.encode(rec.getEncoding())
    elif rec.nameID==3:rec.string=rec.toUnicode().replace('1.300','1.400').encode(rec.getEncoding())
f['head'].fontRevision=1.4;f.recalcTimestamp=False
f.save(out/src.name)
w=TTFont(out/src.name);w.flavor='woff2';w.save(out/src.with_suffix('.woff2').name)
print(src.name,len(changes),'pairs', [c for c in changes if c[0] in ('19','97','79','1.','00')])
