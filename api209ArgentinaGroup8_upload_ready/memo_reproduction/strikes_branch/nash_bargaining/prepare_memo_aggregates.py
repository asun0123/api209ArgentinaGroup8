"""Rebuild the committed provincial snapshots from the original source files.

Place the fiscal workbook at strikes_branch/serie_aif-apnf-2025.xlsx and the
JW provincial .dta files under strikes_branch/data/jw2019/. See DATA_SOURCES.md.
"""
from pathlib import Path
import pandas as pd
from estimate_structural import build_panel

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
OUT=HERE/'data'
OUT.mkdir(exist_ok=True)
build_panel().to_csv(OUT/'volatility_province_year_inputs.csv',index=False,float_format='%.17g')
def long(filename,prefix,value):
    d=pd.read_stata(ROOT/'data/jw2019'/filename)
    d=d[~d.province.str.contains('National',case=False)].copy()
    v=d.melt(id_vars='province',value_vars=[c for c in d if c.startswith(prefix)],var_name='year',value_name=value)
    v.year=v.year.str[len(prefix):].astype(int)
    return v
counts=long('number_teacher_strikes_1983_2014_no_national_strikes.dta','n_strike_','episodes')
days=long('Day_lost_by_year_1983_2014_no_national_strikes.dta','days_lost_','days')
counts.merge(days,on=['province','year'],validate='one_to_one').to_csv(
    OUT/'strike_episode_province_year_inputs.csv',index=False,float_format='%.17g')
print('Rebuilt fiscal and strike-episode province-year snapshots.')
