"""Reconstruct the selections in notebooks 01 (cell 4), 02 (11,24) and 03 (6)."""
import pandas as pd
import numpy as np

def derive(R,D):
    T=D/'results'
    def save(a,name):
        a.to_csv(T/(name+'.csv'),index=False,float_format='%.12g')
    raw=pd.read_csv(R/'data/daioe_isco08_all_years.csv',dtype={'code':str})
    order=raw.query('year==2025').sort_values('genai_pctl',ascending=False)
    save(pd.concat([order.head(3),order.tail(3)])[['code','title','genai_pctl']],'extremes')
    traj=raw[raw.code.isin(order.code.head(5))]
    assert len(traj)==70 and traj.genai.notna().all()
    save(traj[['code','title','year','genai']],'trajectories')
    panel=pd.read_csv(R/'outputs/03_merged_ai_employment_panel.csv')
    g=panel.groupby(['ref_area','year'],as_index=False)[['youth','adult']].sum()
    g['share']=100*g.youth/(g.youth+g.adult)
    assert len(g)==36
    save(g[['ref_area','year','share']],'shares')
    a=pd.read_csv(R/'04_us_occupation_age_2022_2024.csv')
    jobs=['Software developers','Computer programmers','Information security analysts',
          'Management analysts','Market research analysts and marketing specialists',
          'Graphic designers','Customer service representatives']
    t=a.pivot(index='occupation',columns='year',values=['age_20_24','age_25_34']).loc[jobs]
    b=pd.DataFrame(index=t.index)
    for key,age in [('youth','age_20_24'),('adult','age_25_34')]:
        for y in (2022,2024):
            b[f'{key}_{y}']=t[(age,y)]
        b[key+'_growth']=100*(t[(age,2024)]/t[(age,2022)]-1)
    b['gap_pp']=b.youth_growth-b.adult_growth
    main=pd.read_csv(T/'us.csv').set_index('occupation')
    b['in_sample']=b.index.isin(main.index)
    assert b.index[~b.in_sample].tolist()==['Information security analysts']
    np.testing.assert_allclose(b[b.in_sample].gap_pp,main.loc[b[b.in_sample].index].growth_gap)
    save(b.reset_index(),'us_examples')
    uk=pd.read_csv(R/'outputs/03_uk_occupation_age_analysis.csv')
    assert len(uk)==12
    for age in ['youth','adult']:
        np.testing.assert_allclose(uk[age+'_growth'],100*(uk[age+'_2025']/uk[age+'_2022']-1))
    save(uk,'uk_detail')

if __name__=='__main__':
    from pathlib import Path
    import os
    D=Path(__file__).resolve().parents[1]
    derive(Path(os.environ.get('AI_RESEARCH_INPUTS',D.parent.parent)),D)
