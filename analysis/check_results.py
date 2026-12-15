"""Check published results without raw data. This does not test the original joins."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import spearmanr,kruskal
T=Path(__file__).resolve().parents[1]/'results'
u=pd.read_csv(T/'us.csv')
assert len(u)==147 and u.soc.is_unique
gap=100*(u.youth_2024/u.youth_2022-u.adult_2024/u.adult_2022)
np.testing.assert_allclose(gap,u.growth_gap,atol=1e-8)
rho,p=spearmanr(u.pctl_mid_genai,u.growth_gap)
assert (round(rho,3),round(p,4))==(-.089,.2837)
thirds=pd.qcut(u.pctl_mid_genai,3,labels=['Low AI','Medium AI','High AI'])
assert thirds.eq(u.ai_group).all()
H,pk=kruskal(*(g.growth_gap for _,g in u.groupby('ai_group')))
assert round(pk,4)==.2406
a=pd.read_csv(T/'outlook.csv',keep_default_na=False)
score=pd.to_numeric(a.pctl_mid_g2gen,errors='coerce')
keep=(score>=75)&(a.growth>3.5)&(a.experience=='None')&a.education.isin(["Bachelor's degree","Master's degree"])
assert (len(a),score.count(),keep.sum())==(831,772,55) and keep.equals(a.selected)
c=pd.read_csv(T/'countries.csv')
np.testing.assert_allclose(c.High-c.Low,c.High_minus_Low_pp)
assert set(c.loc[c.High<c.Low,'ref_area'])=={'GBR','AUS'}
print(f'PASS: rho={rho:.3f}, p={p:.4f}, H={H:.3f}, group p={pk:.4f}, selected={keep.sum()}')
