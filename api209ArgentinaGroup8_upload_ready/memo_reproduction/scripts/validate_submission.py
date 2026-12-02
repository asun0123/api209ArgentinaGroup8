"""Check memo-facing invariants, archived summaries and source syntax.

Run after the quick reproduction commands. This checks data/estimation
consistency; it does not claim a new full score-model or PISA microdata rerun.
"""
from pathlib import Path
import ast,csv,json,math,re
ROOT=Path(__file__).resolve().parents[1]
def rows(path):
    with (ROOT/path).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
for p in ROOT.rglob('*.py'):
    if '.venv' not in p.parts:ast.parse(p.read_text(encoding='utf-8'),filename=str(p))
fit=json.loads((ROOT/'strikes_branch/nash_bargaining/output/memo_reproduction_summary.json').read_text())
assert abs(fit['volatility_beta']-.53)<.001 and abs(fit['volatility_HC1_p']-.006)<.001
assert abs(fit['mean_relative_growth_p']-.294)<.001
assert fit['calibrated_tau']==15 and fit['episode_count']==1322 and fit['episode_days_used']==4.25
sc=rows('strikes_branch/nash_bargaining/output/memo_episode_based_scenarios.csv')
assert [round(float(r['Pay']),1) for r in sc]==[8.3,0.0,5.9]
flow=rows('Training_Gap_Logit/outputs/00_sample_flow.csv');assert int(flow[-1]['n'])==16273
flow=rows('Training_Motivation_Logit/outputs/00_sample_flow.csv');assert int(flow[-1]['n'])==23787
mot=rows('Training_Motivation_Logit/outputs/07_adjusted_probabilities.csv')
prob={r['level']:float(r['adjusted_probability']) for r in mot if r['outcome']=='Career_points' and r['variable']=='status'}
assert all(abs(prob[k]-v)<.001 for k,v in [('Permanent',.3535),('Interim_provisional',.4447),('Substitute',.4671)])
gap=next(r for r in rows('Training_Gap_Logit/outputs/04_adjusted_probabilities.csv') if r['variable']=='experience' and r['level']=='No_seniority')
assert abs(float(gap['difference_pp'])-11.1104)<.001
pisa=rows('Teacher_Career_System_Diagnostics/outputs/pisa/06_common_sample_evaluation_consequences.csv')
pp={r['item']:r for r in pisa}
assert all(int(r['schools'])==295 for r in pisa)
for key,events,share in [('salary_link',30,.11339),('promotion_link',63,.251884),('public_recognition',132,.470089)]:
    assert int(pp[key]['events'])==events and abs(float(pp[key]['student_exposure_fraction'])-share)<1e-5
legal=rows('Teacher_Career_System_Diagnostics/data/legal_review_long.csv')
assert len(legal)==192 and len({r['jurisdiction_id'] for r in legal})==24
assert sum(r['indicator']=='annual_appraisal_clause' and r['evidence_status']=='Documented_in_reviewed_text' for r in legal)==22
assert all(r['documented_value'] in ('1','NA','') for r in legal)
text=(ROOT/'strikes_branch/analysis/results_math.txt').read_text()
assert '323,518 students, 10,506 schools' in text
for v in ['0.1750','0.1889','0.1894']:assert v in text
report=dict(status='passed',python_syntax='passed',teacher_sample_and_probability_checks='passed',
    province_scenarios='passed',PISA_and_legal_denominators='passed',
    score_reference_output='checked, not rerun',raw_PISA_rebuild='not rerun',raw_legal_rebuild='not rerun')
(ROOT/'outputs').mkdir(exist_ok=True)
(ROOT/'outputs/submission_checks.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
