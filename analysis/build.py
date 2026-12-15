"""Create the offline report and ten vector exhibits from verified results."""
from pathlib import Path
from html import escape
import os, math, json
import pandas as pd
D=Path(__file__).resolve().parents[1]
F=D/'figures'
F.mkdir(exist_ok=True)
def data(name):
    return pd.read_csv(D/'results'/(name+'.csv'),keep_default_na=False)
us,country,career=data('us'),data('countries'),data('outlook')
career.occupation=career.occupation.str.strip()
R=Path(os.environ.get('AI_RESEARCH_INPUTS',D.parent.parent if D.parent.name=='deliverables' else D.parent))
latest=data('extremes')
page=(D/'analysis/template.html').read_text('utf-8-sig')
ink,green,purple,grid='#203746','#08796f','#7264a5','#dfe8e6'
blue,coral,gold='#236cac','#c05240','#996919'
bands={'Low AI':purple,'Medium AI':gold,'High AI':green}
def start(h,title):
    global parts
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 {h}" role="img" aria-label="{title}" font-family="Arial,sans-serif"><rect width="800" height="{h}" rx="16" fill="#fff"/>']
def label(x,y,s,size=16,c=ink,anchor='start',w=400):
    parts.append(f'<text x="{x}" y="{y}" fill="{c}" text-anchor="{anchor}" font-size="{size}" font-weight="{w}">{escape(str(s))}</text>')
def line(x,y,u,v,c=grid,width=1):
    parts.append(f'<path d="M{x} {y}L{u} {v}" stroke="{c}" stroke-width="{width}" stroke-linecap="round"/>')
def dot(x,y,r,c,title=''):
    parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}" opacity=".82" stroke="white" stroke-width="1"><title>{escape(title)}</title></circle>')
def end(name):
    global page
    svg=''.join(parts)+'</svg>'
    (F/(name+'.svg')).write_text(svg,encoding='utf8')
    page=page.replace('@'+name+'@',svg)
# Complementary figures. Continuous scores, percent growth and pp gaps stay separate.
import numpy as np
def rect(x,y,w,h,c,r=0):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
def trace(points,c,width=3):
    coords=' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
    parts.append(f'<polyline points="{coords}" stroke="{c}" stroke-width="{width}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
def marker(x,y,c,shape,title='',r=6):
    if shape==0:
        dot(x,y,r,c,title)
    else:
        path=(f'M{x-r} {y-r}h{2*r}v{2*r}h{-2*r}Z' if shape==1 else
              f'M{x} {y-r*1.32}l{r*1.12} {r*1.32}l{-r*1.12} {r*1.32}l{-r*1.12} {-r*1.32}Z')
        parts.append(f'<path d="{path}" stroke="white" stroke-width="1" fill="{c}" opacity=".88"><title>{escape(title)}</title></path>')
colors=[green,purple,coral,blue,gold,'#aa497c']
tr=data('trajectories')
start(365,'GenAI index levels for the five highest ranked occupations in 2025, 2012 to 2025')
label(24,30,'Occupation',16,ink,w=700)
label(371,30,'Index score  /  common scale 0–16',15,ink,w=700)
label(767,30,'2025',16,ink,'end',700)
for j in [0,4,8,12,13]:
    x=374+j*24
    line(x,46,x,326)
    if j!=12:label(x,350,2012+j,15,ink,'middle')
for i,(job,score) in enumerate(tr[tr.year==2025].sort_values('genai',ascending=False)[['title','genai']].values):
    y=96+i*57
    c=colors[i]
    label(24,y-13,job,15)
    line(374,y,686,y,grid)
    pts=[(374+(r.year-2012)*24,y-r.genai*2.9) for r in tr[tr.title==job].sort_values('year').itertuples()]
    trace(pts,c)
    for (x,v),r in zip(pts,tr[tr.title==job].sort_values('year').itertuples()):
        dot(x,v,4 if x==686 else 2.6,c,f'{r.year} · {r.genai:.4f}')
    label(767,y-13,f'{score:.2f}',17,c,'end',700)
end('trends')

start(348,'Share aged 15 to 24 within 36 occupational groups, six countries, 2020 to 2025')
shares=data('shares')
names=dict(AUS='Australia',BRA='Brazil',FRA='France',GBR='United Kingdom',MEX='Mexico',USA='United States')
for i,(code,job) in enumerate(names.items()):
    parts.append("<g>")
    x=14+260*(i%3)
    y=10+166*(i//3)
    c=colors[i]
    rect(x,y,250,157,'#f6f8f8',11)
    label(x+13,y+26,job,16,ink,w=700)
    vals=shares[shares.ref_area==code].sort_values('year').share.tolist()
    label(x+237,y+26,f'{vals[-1]:.2f}%',17,c,'end',700)
    for v in (8,12,16):
        yy=y+131-(v-6)*8
        line(x+38,yy,x+231,yy,'#dce5e5')
        label(x+28,yy+4,v,13,'#49606b','end')
    pts=[(x+41+37*j,y+131-(v-6)*8) for j,v in enumerate(vals)]
    trace(pts,c)
    for j,(xx,yy) in enumerate(pts):
        dot(xx,yy,4.8 if j==5 else 3.7,c,f'{job} · {2020+j} · {vals[j]:.2f}%')
    label(x+41,y+145,'2020',14,ink,'middle')
    label(x+226,y+145,'2025',14,ink,'middle')
    parts.append("</g>")
end('shares')

start(345,'Growth gap distribution by 2022 exposure third, 49 occupations per third')
label(22,30,'GenAI exposure',15,ink,w=700)
label(412,30,'Employment growth gap (pp)',16,ink,'middle',700)
label(774,30,'Median',15,ink,'end',700)
def gx(v):return 410+1.77*v
for v in range(-150,151,50):
    line(gx(v),50,gx(v),294,'#8397a0' if v==0 else grid,1.4)
    label(gx(v),322,v,15,ink,'middle')
for i,(group,c) in enumerate(bands.items()):
    s=us[us.ai_group==group].growth_gap
    q1,m,q3=np.percentile(s,[25,50,75])
    h=1.5*(q3-q1)
    lower=s[s>=q1-h].min()
    upper=s[s<=q3+h].max()
    y=91+i*81
    label(24,y+6,group.split()[0],17,c,w=700)
    line(gx(lower),y,gx(upper),y,c,2)
    for v in [lower,upper]:line(gx(v),y-8,gx(v),y+8,c,2)
    rect(gx(q1),y-19,gx(q3)-gx(q1),38,c,4)
    line(gx(m),y-15,gx(m),y+15,'white',3)
    for v in s[(s<lower)|(s>upper)]:dot(gx(v),y,5,c,f'{v:+.2f} pp')
    label(774,y+6,f'{m:+.2f}',18,c,'end',700)
end('distribution')

start(268,'Spearman correlation across three minimum employment thresholds')
label(22,31,'Minimum per age band',15,ink,w=700)
label(454,31,'Spearman ρ',16,ink,'middle',700)
label(758,31,'Estimate',15,ink,'end',700)
for v in [-.1,-.05,0,.05,.1]:
    x=454+1860*v
    line(x,48,x,219,'#859ca1' if not v else grid,1.5)
    label(x,246,f'{v:.2f}' if v else '0',15,ink,'middle')
for i,(minimum,n,rho,p,med) in enumerate(data('thresholds').values):
    c=[blue,green,coral][i]
    y=76+58*i
    label(22,y+5,f'{minimum:,.0f}',17,ink,w=700)
    label(118,y+5,f'n = {n:.0f}',16,ink)
    line(454,y,454+1860*rho,y,c,4)
    marker(454+1860*rho,y,c,i,f'p = {p:.4f}',8)
    label(758,y+5,f'{rho:+.3f}',18,c,'end',700)
end('sensitivity')

def compare_ages(uk=False):
    rows=data('uk_detail' if uk else 'us_examples').sort_values('gap_pp',ascending=uk)
    step=40 if uk else 52
    bottom=70+step*len(rows)
    start(bottom+46,'UK age group growth, 2022–25' if uk else 'US age group growth, 2022–24')
    label(22,31,'Occupational group' if uk else 'Occupation',16,ink,w=700)
    for j,(xx,t) in enumerate([(344,'15–24' if uk else '20–24'),(452,'25+' if uk else '25–34')]):
        marker(xx,25,[blue,coral][j],j)
        label(xx+13,31,t,16,ink,w=700)
    label(778,31,'Gap (pp)',16,ink,'end',700)
    ticks=[-50,-30,-10,0,20,40] if uk else [-40,0,40,80,120]
    def scale(v):return 326+348*(v-ticks[0])/(ticks[-1]-ticks[0])
    for v in ticks:
        x=scale(v)
        line(x,53,x,bottom,grid if v else '#8ca0a7',1.4)
        label(x,bottom+27,str(v)+'%',14,ink,'middle')
    short={41:'General and keyboard clerks',25:'ICT professionals',21:'Science & engineering professionals',24:'Business & admin. professionals',35:'ICT technicians',33:'Business & admin. associates',23:'Teaching professionals',12:'Admin. & commercial managers',44:'Other clerical support',43:'Numerical & material clerks',42:'Customer services clerks',26:'Legal, social & cultural professionals'}
    for i,r in enumerate(rows.itertuples()):
        y=61+step*(i+.5)
        title=(f'{r.isco2}   '+short[r.isco2]) if uk else r.occupation.replace(' and marketing specialists','¹').replace('Information security analysts','Information security analysts²')
        label(20,y+5,title,14.6 if uk else 16)
        a,b=scale(r.youth_growth),scale(r.adult_growth)
        line(a,y-4,b,y+4,'#b1c3c9',3)
        for j,v in enumerate([r.youth_growth,r.adult_growth]):
            marker(scale(v),y-4+j*8,[blue,coral][j],j,f'{r.occupation} · {v:+.2f}%',6.5)
        label(778,y+6,f'{r.gap_pp:+.2f}',16,ink,'end',700)
    end('uk' if uk else 'examples')
compare_ages()
compare_ages(True)

start(295,'2025 GenAI exposure percentiles across 424 ISCO occupations')
label(24,32,'2025  /  ISCO-08',15,green,w=700)
label(760,32,'Exposure percentile',15,green,'end',700)
for i,row in enumerate(pd.concat([latest.head(3),latest.tail(3)]).itertuples()):
    y=65+i*36+(15 if i>2 else 0)
    label(24,y+5,row.title)
    x=370+3.15*row.genai_pctl
    line(370,y,685,y,grid,5)
    c=green if i<3 else purple
    line(370,y,x,y,c,5)
    dot(x,y,6,c)
    label(760,y+5,f'{row.genai_pctl:.1f}',17,c,'end',700)
end('exposure')
start(337,'2022–25 youth minus adult growth, by exposure band, in percentage points')
label(22,32,'Age gap by exposure band (pp)',16,ink,w=700)
for x,c,t in [(355,purple,'Low'),(440,green,'High')]:
    marker(x,26,c,int(c==purple))
    label(x+13,32,t,15,c)
label(775,32,'High − low',15,ink,'end',700)
def scale(v):return 414+22*v
for v in range(-10,11,5):
    x=scale(v)
    line(x,54,x,289,grid if v else '#819894',1.5)
    label(x,316,v,15,ink,'middle')
for i,r in enumerate(country.sort_values('High_minus_Low_pp').itertuples()):
    y=71+40*i
    label(22,y+6,dict(AUS='Australia',BRA='Brazil',FRA='France',GBR='United Kingdom',MEX='Mexico',USA='United States')[r.ref_area])
    line(scale(r.Low),y,scale(r.High),y,'#c2cfd2',4)
    for val,c in [(r.Low,purple),(r.High,green)]:
        marker(scale(val),y,c,int(c==purple),f'{val:+.2f} pp',7)
    label(775,y+6,f'{r.High_minus_Low_pp:+.2f}',17,ink,'end',700)
end('countries')
start(403,'147 US occupations. Exposure in 2022 and employment growth gap in percentage points')
label(24,32,'Growth gap (pp)',16,ink,w=700)
for j,(group,c) in enumerate(bands.items()):
    marker(430+j*128,26,c,j)
    label(445+j*128,32,group.split()[0],16,c,w=700)
for v in range(-150,151,50):
    y=202-v
    line(76,y,758,y,grid if v else '#7a9298',1.5)
    label(61,y+5,v,15,ink,'end')
for v in range(0,101,20):
    label(76+6.82*v,375,v,15,ink,'middle')
label(417,395,'2022 GenAI exposure percentile',15,ink,'middle')
for r in us.itertuples():
    marker(76+6.82*r.pctl_mid_genai,202-r.growth_gap,bands[r.ai_group],list(bands).index(r.ai_group),f'{r.occupation} · {r.growth_gap:+.2f} pp',5.2)
end('scatter')
start(318,'Projected US employment growth and average annual openings for five occupations')
label(22,34,'US occupation',15,ink,w=700)
label(315,34,'Growth, 2025–35',15,green,w=700)
label(570,34,'Openings per year',15,purple,w=700)
for i,(soc,title) in enumerate([('13-1081','Logisticians'),('15-1252','Software developers'),('13-2051','Financial & investment analysts'),('13-1161','Market research analysts*'),('13-2011','Accountants and auditors')]):
    r=career[career.soc==soc].iloc[0]
    assert r.selected
    y=76+48*i
    label(22,y+5,title)
    for x,l,t,c in [(315,r.growth*7.4,f'{r.growth:.1f}%',green),(570,r.openings/910,f'{r.openings:,.0f}',purple)]:
        line(x,y,x+l,y,c,10)
        label(x+l+12,y+5,t,15,c,w=700)
label(22,305,'* BLS combines market research analysts and marketing specialists.',14)
end('careers')
wave=['<svg viewBox="0 0 420 350" aria-hidden="true">']
for i in range(29):
    c=[purple,green,'#bd7d68'][i//11]
    for j in range(50):
        x=10+8*j
        y=170+64*math.sin(j*.136+i*.088)+(i-14)*6.6+18*math.cos(j*.2)
        wave.append(f'<circle cx="{x}" cy="{y:.1f}" r="{1.25+1.05*math.sin(j*.073)**2:.1f}" fill="{c}" opacity=".73"/>')
page=page.replace('@wave@',''.join(wave)+'</svg>')
cols=['occupation','soc','pctl_mid_g2gen','growth','openings','wage','education','experience','selected']
career.wage=pd.to_numeric(career.wage,errors='coerce')
career.pctl_mid_g2gen=pd.to_numeric(career.pctl_mid_g2gen,errors='coerce')
page=page.replace('@history@',us[['occupation','pctl_mid_genai','youth_growth','adult_growth','growth_gap']].to_json(orient='values'))
page=page.replace('@records@',career[cols].to_json(orient='values'))
(D/'index.html').write_text(page,encoding='utf8')

