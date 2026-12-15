"""ILOSTAT source verification. Requires pandas and pyarrow."""
from pathlib import Path
import os,hashlib
import pandas as pd
D=Path(__file__).resolve().parents[1]
name='EMP_TEMP_AGE_OC2_NB_A-20261124T073433.parquet'
R=Path(os.environ.get('AI_RESEARCH_INPUTS',D.parent.parent if D.parent.name=='deliverables' else D.parent))
f=Path(os.environ.get('ILOSTAT_FILE',R/'deliverables/checks/ilostat_local'/name))
assert hashlib.sha256(f.read_bytes()).hexdigest()=='f94de330ff9ed6335461c47067f6ed36c52da5e7c44e0e58897e7bf2cce2b1e8'
x=pd.read_parquet(f)
print(len(x),hashlib.sha256(f.read_bytes()).hexdigest())
countries='USA CHN IND DEU JPN KOR BRA ZAF GBR FRA CAN AUS MEX IDN'.split()
x=x[x.best_source.eq(1)&x.ref_area.isin(countries)&x.time.astype(int).between(2020,2025)].copy()
print('Query',len(x))
ages={'AGE_YTHADULT_Y15-24':'youth','AGE_YTHADULT_YGE25':'adult'}
x=x[x.classif1.isin(ages)&x.classif2.str.fullmatch(r'OC2_ISCO08_\d{2}',na=False)&x.obs_value.notna()].copy()
x['year']=x.time.astype(int)
print('Clean',len(x))
k=['ref_area','year','classif2']
pairs=x.groupby(k).classif1.nunique()
pairs=pairs[pairs==2].reset_index()
cov=pairs.groupby(['ref_area','year']).size().unstack(fill_value=0)
old=pd.read_csv(R/'02_country_coverage.csv',index_col=0)
old.columns=old.columns.astype(int)
pd.testing.assert_frame_equal(cov.sort_index(),old.sort_index(),check_names=False,check_dtype=False)
six='USA GBR FRA AUS MEX BRA'.split()
a=pairs[pairs.ref_area.isin(six)].groupby(['classif2','ref_area']).size().unstack(fill_value=0)
shared=a.index[a.eq(6).all(axis=1)]
z=x[x.ref_area.isin(six)&x.classif2.isin(shared)]
print('Shared',len(shared),'Rows',len(z),'Status',z.obs_status.value_counts(dropna=False).to_dict())
print(z.groupby('ref_area').source.unique())
w=z.pivot(index=k,columns='classif1',values='obs_value').rename(columns=ages).sort_index()
saved=pd.read_csv(R/'outputs/03_merged_ai_employment_panel.csv').set_index(k).sort_index()
assert w.index.equals(saved.index) and len(w)==1296
diff=(w[['youth','adult']]-saved[['youth','adult']]).abs()
print('Largest difference',diff.max().to_dict())
assert diff.le(1e-9).all().all()
assert z.obs_status.eq('B').sum()==215 and z.obs_status.eq('U').sum()==7
flags=z.groupby(['ref_area','source','year','obs_status']).size().rename('records').reset_index()
(D/'results').mkdir(exist_ok=True)
flags.to_csv(D/'results/ilo_flags.csv',index=False)
print('PASS')
