"""Offline replication. Run from any directory with original files above deliverables."""
from pathlib import Path
import os, runpy, hashlib, json, sqlite3
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, kruskal

D = Path(__file__).resolve().parents[1]
R=Path(os.environ.get('AI_RESEARCH_INPUTS',D.parent.parent if D.parent.name=='deliverables' else D.parent))
O,T=R/'outputs',D/'results'
T.mkdir(exist_ok=True)
def check(a,b):
    np.testing.assert_allclose(a,b,atol=1e-8,rtol=1e-9)
def save(frame,name):
    frame.to_csv(T/(name+'.csv'),index=False,float_format='%.12g')
def inventory():
    files = sorted(p for folder in [R,R/'data',O] for p in folder.iterdir()
                   if p.is_file() and p.suffix in ['.ipynb','.xlsx','.png','.csv'])
    hashes = {}
    for p in files:
        hashes[p.relative_to(R).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
        if p.suffix=='.csv':
            assert not pd.read_csv(p).duplicated().any(),p
    print('Files / distinct hashes',len(files),len(set(hashes.values())))
    return hashes

def international():
    raw_ilo=runpy.run_path(str(D/'analysis/check_ilostat.py'))['w']
    raw=pd.read_csv(R/'data/daioe_isco08_all_years.csv',dtype={'code':str})
    assert not raw.duplicated(['code','year']).any()
    latest=raw.query('year==2025').sort_values('genai_pctl',ascending=False)
    saved=pd.read_csv(O/'occupational_ai_exposure_2025.csv',dtype={'code':str})
    pd.testing.assert_frame_equal(latest.reset_index(drop=True),saved)
    with sqlite3.connect(':memory:') as db:
        latest.to_sql('scores',db,index=False)
        top=pd.read_sql('SELECT title, genai_pctl FROM scores ORDER BY genai_pctl DESC LIMIT 15',db)
        sql=pd.read_csv(O/'exposure_top15_sql.csv')
        assert top.title.equals(sql.title)
        check(top.genai_pctl,sql.exposure_percentile)
    print('ISCO',len(latest),latest.iloc[[0,1,2,-3,-2,-1]][['title','genai_pctl']])
    panel=pd.read_csv(O/'03_merged_ai_employment_panel.csv',dtype={'isco2':str})
    keys=['ref_area','year','classif2']
    panel=panel.drop(columns=['youth','adult']).merge(raw_ilo[['youth','adult']].reset_index(),on=keys,validate='1:1')
    assert len(panel)==1296 and not panel.duplicated(['year','ref_area','isco2']).any()
    assert panel.groupby(['ref_area','year']).size().eq(36).all()
    assert set(panel.year)==set(range(2020,2026)) and panel.ref_area.nunique()==6
    assert panel[['youth','adult']].ge(0).all().all()
    assert panel.classif2.str[-2:].eq(panel.isco2).all()
    check(panel.total,panel.youth+panel.adult)
    scores=latest.groupby(latest.code.str.zfill(4).str[:2]).genai.agg(['mean','size'])
    scores=scores.loc[panel.isco2.unique()].sort_values('mean')
    assert len(scores)==36
    check(panel.exposure_score,panel.isco2.map(scores['mean']))
    check(panel.detailed_occupations,panel.isco2.map(scores['size']))
    scores['band']=np.repeat(['Low','Medium','High'],12)
    assert panel.exposure_group.eq(panel.isco2.map(scores.band)).all()
    totals=panel.groupby(['ref_area','exposure_group','year'])[['youth','adult']].sum()
    change=(totals.xs(2025,level='year')/totals.xs(2022,level='year')-1)*100
    gaps=(change.youth-change.adult).unstack()[['Low','Medium','High']]
    gaps['High_minus_Low_pp']=gaps.High-gaps.Low
    pd.testing.assert_frame_equal(gaps,pd.read_csv(O/'03_cross_country_age_gaps.csv',index_col=0),check_names=False)
    uk=totals.loc['GBR'].groupby(level=0).pct_change()*100
    u=(uk.youth-uk.adult).unstack(0)
    annual=pd.read_csv(O/'03_uk_annual_gap_check.csv')
    check(annual.iloc[:,1:],np.column_stack([u.High,u.Low,u.High-u.Low]))
    detail=pd.read_csv(O/'03_uk_occupation_age_analysis.csv',dtype={'isco2':str})
    for year in [2022,2025]:
        block=panel.query("ref_area=='GBR' and year==@year and exposure_group=='High'").set_index('isco2').loc[detail.isco2]
        for age in ['youth','adult']:
            check(block[age],detail[f'{age}_{year}'])
    check(detail.gap_pp,100*(detail.youth_2025/detail.youth_2022-detail.adult_2025/detail.adult_2022))
    save(gaps.reset_index(),'countries')

def cps(year):
    a=pd.read_excel(R/f'bls_{year}.xlsx',header=None)
    assert str(year) in str(a.iloc[3,1]) and 'thousands' in a.iloc[1,0]
    assert '20 to 24' in a.iloc[4,3] and '25 to 34' in a.iloc[4,4]
    x=a.iloc[a.index[a[0].str.strip()=='Total employed'][0]:,[0,1,3,4]].copy()
    x.columns=['occupation','total_16plus','age_20_24','age_25_34']
    x.occupation=x.occupation.str.replace(r'\s+',' ',regex=True).str.strip()
    for c in x.columns[1:]:
        x[c]=pd.to_numeric(x[c],errors='coerce')
    return x[x.total_16plus>0].assign(year=year)

def key(s):
    return s.str.lower().str.replace('[^a-z0-9]+',' ',regex=True).str.strip()

def historical(ai):
    x=pd.concat([cps(y) for y in [2022,2023,2024]])
    x=x[x.groupby('occupation').year.transform('nunique')==3].reset_index(drop=True)
    pd.testing.assert_frame_equal(x,pd.read_csv(R/'04_us_occupation_age_2022_2024.csv'),check_dtype=False)
    cw=pd.read_excel(R/'census_soc2018_crosswalk.xlsx',sheet_name='2018 Census Occ Code List',header=None,usecols='B:D',dtype=str)
    cw.columns=['title','census','soc']
    cw.census=cw.census.str.strip().str.replace(r'\.0$','',regex=True).str.zfill(4)
    cw=cw[cw.census.str.fullmatch(r'\d{4}',na=False)&cw.title.notna()].copy()
    cw.soc=cw.soc.str.strip().str.upper()
    cw['key']=key(cw.title)
    assert cw.census.is_unique
    cw=cw[~cw.key.duplicated(False)]
    jobs=x[['occupation']].drop_duplicates().assign(key=lambda z:key(z.occupation))
    matched=jobs.merge(cw,validate='1:1')
    direct=matched[matched.soc.str.fullmatch(r'\d{2}-\d{3}[1-9]',na=False)]
    bridge=direct.merge(ai.query('year==2022'),on='soc',validate='1:1')
    wide=x.pivot(index='occupation',columns='year',values=['age_20_24','age_25_34'])
    base=wide.loc[:,[(a,y) for a in ['age_20_24','age_25_34'] for y in [2022,2024]]].copy()
    base.columns=['youth_2022','youth_2024','adult_2022','adult_2024']
    base=base.join(bridge.set_index('occupation')[['census','soc','pctl_mid_genai']],how='inner').dropna()
    print('stable / titles / direct / linked / complete',len(jobs),len(matched),len(direct),len(bridge),len(base))
    tests=[]
    for t in [5,10,20]:
        s=base[(base.youth_2022>=t)&(base.adult_2022>=t)].copy()
        for age in ['youth','adult']:
            s[age+'_growth']=100*(s[age+'_2024']/s[age+'_2022']-1)
        s['growth_gap']=s.youth_growth-s.adult_growth
        rho,p=spearmanr(s.pctl_mid_genai,s.growth_gap)
        tests.append([t*1000,len(s),rho,p,s.growth_gap.median()])
        if t==10:
            main=s
    original=pd.read_csv(O/'05_robustness_results.csv')
    check(tests,original)
    print(tests)
    labels=['Low AI','Medium AI','High AI']
    main['ai_group']=pd.qcut(main.pctl_mid_genai.rank(method='first'),3,labels=labels).astype(str)
    old=pd.read_csv(O/'05_us_genai_employment_analysis.csv',index_col=0)
    pd.testing.assert_frame_equal(main[old.columns],old,check_dtype=False)
    g=main.groupby('ai_group',sort=False)
    summary=g[['youth_growth','adult_growth','growth_gap']].median().loc[labels]
    summary.insert(0,'n',g.size())
    check(summary,pd.read_csv(O/'05_ai_group_summary.csv',index_col=0).loc[labels])
    kw=kruskal(*(g.get_group(label).growth_gap for label in labels))
    print(kw,summary,main.pctl_mid_genai.nunique(),g.pctl_mid_genai.agg(['min','max']))
    assert round(kw.pvalue,4)==0.2406
    save(main.reset_index(),'us')
    save(pd.DataFrame(tests,columns=original.columns),'thresholds')
    (T/'tests.json').write_text(json.dumps(dict(H=kw.statistic,p=kw.pvalue),indent=2))

def future(ai):
    b=pd.read_excel(R/'occupation.xlsx',sheet_name='Table 1.2',header=1,keep_default_na=False)
    print(b.iloc[0,8])
    c=b.iloc[:,[0,1,2,8,10,11,12,13]].copy()
    c.columns=['occupation','soc','kind','growth','openings_k','wage','education','experience']
    c=c[c.kind=='Line item'].drop(columns='kind')
    c.occupation=c.occupation.str.strip()
    c.soc=c.soc.str.strip()
    a=c.merge(ai.query('year==2025'),on='soc',how='left',validate='1:1')
    print(a.count())
    a['openings']=a.pop('openings_k')*1000
    for col in ['growth','openings']:
        a[col]=pd.to_numeric(a[col])
    a['wage']=pd.to_numeric(a.wage,errors='coerce')
    flag=a.pctl_mid_g2gen>=75
    for condition in [a.growth>3.5,a.experience=='None',a.education.isin(["Bachelor's degree","Master's degree"])]:
        print(flag.sum())
        flag &= condition
    print('candidates',flag.sum())
    a['selected']=flag
    a=a.sort_values('openings',ascending=False)
    print(a[flag.loc[a.index]].head(10).to_string(index=False))
    print(a[a.occupation.str.contains('Data scientists|Customer service representatives|Management analysts')])
    assert (len(a),a.pctl_mid_genai.count(),a.pctl_mid_g2gen.count(),flag.sum())==(831,772,772,55)
    save(a,'outlook')

if __name__=='__main__':
    hashes=inventory()
    international()
    ai=pd.read_excel(R/'daioe_soc2018.xlsx',usecols=['occ_code_soc2018','year','pctl_mid_genai','pctl_mid_g2gen']).rename(columns={'occ_code_soc2018':'soc'})
    assert not ai.duplicated(['soc','year']).any()
    historical(ai)
    future(ai)
    (T/'sources.json').write_text(json.dumps(hashes,indent=2))



if __name__=='__main__':
    runpy.run_path(str(D/'analysis/exhibits.py'))['derive'](R,D)
