"""Create the offline report and four vector exhibits from verified results."""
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
latest=pd.read_csv(R/'outputs/occupational_ai_exposure_2025.csv')
page=(D/'analysis/template.html').read_text('utf-8-sig')
ink,green,purple,grid='#203746','#08796f','#7264a5','#dfe8e6'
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
    dot(x,26,7,c)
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
        dot(scale(val),y,7.5,c,f'{val:+.2f} pp')
    label(775,y+6,f'{r.High_minus_Low_pp:+.2f}',17,ink,'end',700)
end('countries')
start(403,'147 US occupations. Exposure in 2022 and employment growth gap in percentage points')
label(24,32,'Growth gap, ages 20–24 minus 25–34 (pp)',16,ink,w=700)
for v in range(-150,151,50):
    y=202-v
    line(76,y,758,y,grid if v else '#7a9298',1.5)
    label(61,y+5,v,15,ink,'end')
for v in range(0,101,20):
    label(76+6.82*v,375,v,15,ink,'middle')
label(417,395,'2022 GenAI exposure percentile',15,ink,'middle')
for r in us.itertuples():
    dot(76+6.82*r.pctl_mid_genai,202-r.growth_gap,5.6,green,f'{r.occupation} · {r.growth_gap:+.2f} pp')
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
page=page.replace('@records@',career[cols].to_json(orient='values'))
(D/'index.html').write_text(page,encoding='utf8')

