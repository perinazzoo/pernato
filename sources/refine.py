"""Optical refinement v1.1; modifies Pernato v1.0 only.
Dependencies: fonttools, brotli. Keep bundled original OFL and notices.
"""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.basePen import decomposeQuadraticSegment
import math, sys, unicodedata
src=Path(sys.argv[1] if len(sys.argv)>1 else 'v1/Pernato-BlackItalic.ttf')
out=Path(sys.argv[2] if len(sys.argv)>2 else 'v2')
out.mkdir(parents=True,exist_ok=True)
f=TTFont(src)
style_key={500:'Medium',600:'SemiBold',700:'Bold',800:'ExtraBold',900:'Black'}[f['OS/2'].usWeightClass] + ('Italic' if f['post'].italicAngle != 0 else '')
version='1.100' if style_key=='BlackItalic' else '1.200'
gs=f.getGlyphSet(); cmap=f.getBestCmap(); rev={}
for c,n in cmap.items(): rev.setdefault(n,chr(c))
def dist(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def sub(a,b):return (a[0]-b[0],a[1]-b[1])
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def dot(a,b):return a[0]*b[0]+a[1]*b[1]
def contours(recs):
    cs=[];cur=None
    for k,pts in recs:
        if k=='moveTo':
            start=last=pts[0];cur=[]
        elif k=='lineTo':
            if dist(last,pts[0])>0.01:cur.append(('lineTo',last,pts))
            last=pts[0]
        elif k=='qCurveTo':
            if pts[-1] is None: return None
            for control,end in decomposeQuadraticSegment(pts):
                if dist(last,control)+dist(control,end)>.01:
                    cur.append(('qCurveTo',last,(control,end)))
                last=end
        elif k=='curveTo':
            cur.append((k,last,pts));last=pts[-1]
        elif k in ('closePath','endPath'):
            if cur:
                if k=='closePath' and dist(last,start)>.01: cur.append(('lineTo',last,(start,)))
                cs.append((cur,k))
            cur=None
        else:return None
    return cs
def intersect(a,b,c,d):
    ab=sub(b,a);cd=sub(d,c)
    den=cross(ab,cd)
    if abs(den)<.0001:return None
    t=cross(sub(c,b),cd)/den
    u=cross(sub(c,b),ab)/den
    q=(b[0]+ab[0]*t,b[1]+ab[1]*t)
    # A genuine corner extends the first edge and meets the backward extension of the next edge.
    if t<-.035 or u>.035:return None
    return q
def isline(s):return s[0]=='lineTo' and dist(s[1],s[2][-1])>=8
def isanchor(s):
    return isline(s) or (s[0] != 'lineTo' and dist(s[1],s[2][-1])>=45)
def tangent_end(s):
    if s[0]=='lineTo':return s[1],s[2][-1]
    return s[2][-2],s[2][-1]
def tangent_start(s):
    return s[1],s[2][0]
def corner_runs(c):
    N=len(c); lines=[i for i,s in enumerate(c) if isanchor(s)]
    repl={};delset=set()
    if len(lines)<2:return c,0
    for j,a in enumerate(lines):
        b=lines[(j+1)%len(lines)]
        arc=[];i=(a+1)%N
        while i!=b and len(arc)<N-1:arc.append(i);i=(i+1)%N
        if not arc or not any(c[i][0]!='lineTo' for i in arc) or len(arc)>9:continue
        if not(isline(c[a]) or isline(c[b])):continue
        x0=c[a][2][-1];x1=c[b][1]
        span=dist(x0,x1)
        if span>75:continue
        arclength=0
        for i in arc:
            ps=[c[i][1],*c[i][2]]
            arclength+=sum(dist(q,r) for q,r in zip(ps,ps[1:]))
        if arclength>110:continue
        aa,ab=tangent_end(c[a]);bc,bd=tangent_start(c[b]);u=sub(ab,aa);v=sub(bd,bc)
        if dist((0,0),u)<1 or dist((0,0),v)<1:continue
        cos=dot(u,v)/(dist((0,0),u)*dist((0,0),v))
        if not -.82<cos<.84:continue
        q=intersect(aa,ab,bc,bd)
        if q is None or max(dist(q,x0),dist(q,x1))>65:continue
        # Ensure new intersection cannot materially expand glyph bounds.
        points=[c[i][1] for i in arc]+[p for i in arc for p in c[i][2]]
        bx=[p[0] for p in points];by=[p[1] for p in points]
        if not min(bx)-17<=q[0]<=max(bx)+17 or not min(by)-17<=q[1]<=max(by)+17:continue
        repl[arc[0]]=[('lineTo',x0,(q,)),('lineTo',q,(x1,))]
        delset.update(arc)
    # Preserve cyclic ordering, beginning with an unmodified line.
    k=lines[0];ret=[]
    for i in [*range(k,N),*range(k)]:
        if i in repl:ret.extend(repl[i])
        elif i not in delset:ret.append(c[i])
    return ret,len(repl)
def opt_scale(n):
    c=rev.get(n,'')
    base=unicodedata.normalize('NFD',c)[0] if c else n.split('.')[0]
    # Keep lowercase body and overall line widths near V1.0; make
    # letters a little more compact with correspondingly wider sidebearings.
    # Condense uppercase advance more, for an optically compact capital rhythm.
    if base.isupper():
        return (.943,.97,0) if base=='P' else (.92,.94,0)
    if base.islower():
        local={'r':.935,'p':.966,'l':.942,'i':.96,'j':.96,'o':.96,'c':.95,'e':.95}
        return (local.get(base,.955),1,4 if base not in 'il' else 12)
    if base.isdigit():
        return (.99,.97,0) if base=='1' else (.93,.94,0)
    return (1,1,0)
new={};new_m={};changed=0;corners=0;key={}
for n in f.getGlyphOrder():
    p=RecordingPen();gs[n].draw(p)
    cc=contours(p.value)
    if cc is None or len(cc)==0:
        continue
    scale,advance_scale,add_space=opt_scale(n)
    metrics=f['hmtx'][n]
    old=f['glyf'][n]
    center=(old.xMin+old.xMax)*.5 if hasattr(old,'xMin') else 0
    shift=((metrics[0]*advance_scale+add_space)-metrics[0])/2 if metrics[0]>0 else 0
    def pt(p):return ((p[0]-center)*scale+center+shift,p[1])
    t=TTGlyphPen(None)
    count=0
    for c,closed in cc:
        c,k=corner_runs(c);count+=k
        t.moveTo(pt(c[0][1]))
        for op,_,pts in c:
            getattr(t,op)(*(pt(p) for p in pts))
        getattr(t,closed)()
    if count or scale!=1:
        g=t.glyph();g.recalcBounds(None)
        # Prevent accidental contour loss or major extrema shift.
        if g.numberOfContours!=old.numberOfContours:continue
        new[n]=g;new_m[n]=(round(metrics[0]*advance_scale+add_space) if metrics[0]>0 else 0,g.xMin)
        corners+=count;changed+=1
        if n in ['l','P','r','p','o','c','e','E','T','I']:key[n]=count
for n,g in new.items():f['glyf'][n]=g;f['hmtx'][n]=new_m[n]
print('refined glyphs',changed,'corners',corners,'samples',key)
nt=f['name']
for rec in nt.names:
    if rec.nameID==5:rec.string=('Version '+version).encode(rec.getEncoding())
    elif rec.nameID==3:rec.string=('Pernato;'+version+';'+style_key).encode(rec.getEncoding())
    elif rec.nameID==10:rec.string='Modified OFL typeface with adjusted stroke weight, x-height, slant, proportions tightened terminal corners and optically refined sidebearings; display use.'.encode(rec.getEncoding())
f['head'].fontRevision=float(version)
f.recalcTimestamp=False
f.save(out/('Pernato-'+style_key+'.ttf'))
w=TTFont(out/('Pernato-'+style_key+'.ttf'));w.flavor='woff2';w.save(out/('Pernato-'+style_key+'.woff2'))
