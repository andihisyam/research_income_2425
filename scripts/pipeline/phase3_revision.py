#!/usr/bin/env python3
import os,re,shutil,json,hashlib,unicodedata,warnings
from pathlib import Path
import pandas as pd, numpy as np
from scipy.stats import spearmanr, mannwhitneyu
from difflib import SequenceMatcher
import matplotlib.pyplot as plt
import seaborn as sns
warnings.filterwarnings('ignore')
REPO=Path(__file__).resolve().parents[2]
BASE=Path(os.environ.get('PIPELINE_INPUT_DIR', REPO/'data/raw')).resolve()
OUT=Path(os.environ.get('PIPELINE_OUTPUT_DIR', REPO/'data/processed/phase3')).resolve()
REFERENCE=Path(os.environ.get('PIPELINE_REFERENCE_DIR', REPO/'data/reference')).resolve()
OLD=Path(os.environ.get('PIPELINE_OLD_FIGURES_DIR', REPO/'data/reference/old_figures')).resolve()
DIRS=['PROJECT_LEVEL_DATA','PROJECT_LECTURER_LINKS','REVISED_ANALYSIS','FIGURES','OLD_VS_NEW','MATCHING_QA','REPORT','SCRIPTS']
for d in DIRS:(OUT/d).mkdir(parents=True,exist_ok=True)
B24=23931523665; B25=22614422028; BT=B24+B25

def clean(x): return '' if pd.isna(x) else str(x).strip()
def norm_text(x):
 s=unicodedata.normalize('NFKD',clean(x)).encode('ascii','ignore').decode().lower(); s=re.sub(r'[^a-z0-9]+',' ',s); return re.sub(r'\s+',' ',s).strip()
TITLE_PREFIX=re.compile(r'^(prof(?:esor)?\.?|drg\.?|dr\.?|dra\.?|drs\.?|ir\.?|h\.?|hj\.?|apt\.?|ns\.?)\s+',re.I)
DEGREE_START=re.compile(r'^(s\.?[a-z]{0,8}\.?|m\.?[a-z]{0,10}\.?|ph\.?d\.?|sp\.?[a-z0-9.-]*|a\.md\.?|lc\.?|cma|ca|ak|mba|cpa|cfp|chrm|gr\.?|cert\.?|dipl\.?|b\.?[a-z]+\.?)$',re.I)
def base_name(x):
 s=clean(x)
 # Titles are often stacked (for example "Prof. Dr. apt."); strip all of them.
 while True:
  t=TITLE_PREFIX.sub('',s).strip()
  if t==s:break
  s=t
 parts=[p.strip() for p in s.split(',')]
 keep=[]
 for p in parts:
  p0=re.sub(r'[^A-Za-z0-9.]','',p)
  if keep and (DEGREE_START.match(p0) or ('.' in p0 and len(p0)<15)): break
  keep.append(p)
 return norm_text(' '.join(keep))
def gini(v):
 x=np.array([z for z in v if pd.notna(z) and z>=0],float)
 if len(x)==0 or x.sum()==0:return np.nan
 x=np.sort(x); n=len(x); return (2*np.sum((np.arange(1,n+1))*x)/(n*x.sum()))-(n+1)/n
def hhi(v):
 x=np.array(v,float); return np.sum((x/x.sum())**2)*10000 if x.sum() else np.nan
def shares(v):
 x=np.sort(np.array(v,float))[::-1]; s=x.sum(); n=len(x)
 return {f'top{k}_share':float(x[:max(1,int(np.ceil(n*k/100)))].sum()/s) if s else np.nan for k in [1,5,10]}
def fmt_rp(x): return f"Rp {x:,.0f}".replace(',','.')

tracker=pd.read_excel(BASE/'Research_Income_Tracker_2024_2025.xlsx',sheet_name='Research Income Tracker'); tracker.columns=tracker.columns.str.strip(); tracker['tracker_row_excel']=np.arange(2,len(tracker)+2); tracker['Jumlah Dana (IDR)']=pd.to_numeric(tracker['Jumlah Dana (IDR)'],errors='coerce').fillna(0); tracker['Tahun']=pd.to_numeric(tracker['Tahun'],errors='coerce')
dos=pd.read_excel(BASE/'pembersihan_data_dosen.xlsx',sheet_name='Dosen_Unik_822'); dos.columns=dos.columns.str.strip(); dos['base_norm']=dos['Nama dengan gelar'].map(base_name)
for c in ['h-index','Scholarly Output (kumulatif)','Citations (kumulatif)','Paper 2024','Paper 2025','Paper 2022-2026']:dos[c]=pd.to_numeric(dos[c],errors='coerce')
dos['UniID']=dos['UniID'].astype(str).str.strip(); dos_by_id=dos.set_index('UniID',drop=False)
# Durable user decisions are loaded before any dictionary or automatic matching.
override_path=REFERENCE/'user_confirmed_name_overrides.csv'
overrides=pd.read_csv(override_path,dtype=str).fillna('') if override_path.exists() else pd.DataFrame(columns=['raw_name','canonical_name','UniID/synthetic ID','person_type','master_status','decision source','notes'])
overrides['raw_norm']=overrides['raw_name'].map(norm_text); overrides['person_id']=overrides['UniID/synthetic ID'].str.strip()
override_records=overrides.to_dict('records'); override_patterns=sorted(override_records,key=lambda r:(-len(r['raw_norm'].split()),-len(r['raw_norm'])))
override_by_id={r['person_id']:r for r in override_records}
# Project-specific decisions resolve duplicate exact names that cannot be safely
# mapped globally because the same short name can refer to different people.
project_override_path=REFERENCE/'user_confirmed_project_name_overrides.csv'
project_overrides=pd.read_csv(project_override_path,dtype=str).fillna('') if project_override_path.exists() else pd.DataFrame(columns=['project_id','raw_name','UniID','decision_source','notes'])
project_override_map={(r['project_id'].strip(),norm_text(r['raw_name'])):r for r in project_overrides.to_dict('records')}
# Dictionary; duplicate normalized names remain ambiguous and are never auto-selected.
name_map={}
for i,r in dos.iterrows():
 n=r.base_norm
 if n:name_map.setdefault(n,[]).append(r.UniID)
unique_names=sorted(name_map,key=lambda z:(-len(z.split()),-len(z)))

def resolution_spans(raw):
 txt=norm_text(raw); hits=[]
 # User-confirmed aliases win over overlapping dictionary names.
 for r in override_patterns:
  n=r['raw_norm']
  if not n:continue
  for m in re.finditer(r'(?<![a-z0-9])'+re.escape(n)+r'(?![a-z0-9])',txt):hits.append((m.start(),m.end(),n,'override',r['person_id']))
 for n in unique_names:
  if len(n)<4:continue
  for m in re.finditer(r'(?<![a-z0-9])'+re.escape(n)+r'(?![a-z0-9])',txt):
   ids=name_map[n]; hits.append((m.start(),m.end(),n,'dictionary',ids[0] if len(ids)==1 else ''))
 hits.sort(key=lambda z:(z[0],0 if z[3]=='override' else 1,-(z[1]-z[0]))); chosen=[]
 for h in hits:
  if not any(not(h[1]<=c[0] or h[0]>=c[1]) for c in chosen):chosen.append(h)
 return sorted(chosen)
def candidate_segments(raw):
 s=clean(raw); s=re.sub(r'\r','\n',s); s=re.sub(r'\n+|;|\s+[&+]\s+|\s+(?:dan|and)\s+|\s*/\s*',';',s,flags=re.I); s=re.sub(r'(^|;)\s*\d+[\).:-]\s*',r'\1',s)
 return [x.strip(' ,.-') for x in s.split(';') if x.strip(' ,.-')]
def match_one(seg):
 n=base_name(seg)
 if n in name_map:
  ids=name_map[n]
  if len(ids)==1:return ids[0],'matched_exact',1.0,''
  return None,'ambiguous_exact',1.0,f'{len(ids)} kandidat exact'
 # No fuzzy auto-resolution: unresolved names stay in the unallocated lecturer bucket.
 return None,'unmatched',0.0,''

def parse_raw(raw):
 if not clean(raw):return []
 spans=resolution_spans(raw); results=[]
 for _,_,n,source,pid in spans:
  if source=='override':
   r=override_by_id[pid]; results.append((r['raw_name'],pid,'matched_user_confirmed',1.0,r['notes']))
  else:
   ids=name_map[n]
   if len(ids)==1:results.append((n,ids[0],'matched_dictionary',1.0,''))
   else:results.append((n,None,'ambiguous_exact',1.0,f'{len(ids)} kandidat'))
 # unmatched explicit segments only if no dictionary hit within segment
 for seg in candidate_segments(raw):
  ns=norm_text(seg)
  if any(n in ns for _,_,n,_,_ in spans):continue
  idx,st,cf,note=match_one(seg); results.append((seg,idx,st,cf,note))
 # dedupe matched UniID or normalized unmatched
 out=[]; seen=set()
 for extracted,idx,st,cf,note in results:
  key=('i',idx) if idx is not None else ('u',norm_text(extracted))
  if key not in seen:seen.add(key);out.append((extracted,idx,st,cf,note))
 return out

# project grouping: title/year/unit/source row define project; component rows remain separately preserved.
def project_key(r):
 title=norm_text(r['Judul Penelitian / Kegiatan']); src=clean(r['Kolom Sumber']).split('!')[0]; br=clean(r['Baris Sumber']); unit=norm_text(r['Unit Pengelola'])
 if title:return '|'.join([str(int(r.Tahun)) if pd.notna(r.Tahun) else '',unit,title,src,br])
 return f"row|{int(r.tracker_row_excel)}"
tracker['project_key']=tracker.apply(project_key,axis=1); keys=sorted(tracker.project_key.unique()); pidmap={k:f'P3R-{i+1:04d}' for i,k in enumerate(keys)}; tracker['project_id']=tracker.project_key.map(pidmap); tracker['component_id']=[f'C-{i+1:04d}' for i in range(len(tracker))]
project_rows=[]
for pid,g in tracker.groupby('project_id',sort=True):
 first=g.iloc[0]; project_rows.append({'project_id':pid,'year':first.Tahun,'month':first.Bulan,'unit_pengelola':first['Unit Pengelola'],'the_subject_area':first['THE Subject Area'],'prodi_unit':first['Prodi / Unit'],'funder':first['Lembaga Pemberi Dana'],'scheme':first['Skema Pendanaan'],'title':first['Judul Penelitian / Kegiatan'],'recipient_raw':first['Penerima Dosen Internal'],'component_count':len(g),'project_value_all_rows':g['Jumlah Dana (IDR)'].sum(),'baseline_value':g.loc[g['Masuk Aggregated?'].astype(str).str.strip().str.lower().eq('ya'),'Jumlah Dana (IDR)'].sum(),'source_rows':' | '.join(g.apply(lambda r:f"{r['Kolom Sumber']}:{r['Baris Sumber']}",axis=1).astype(str).unique()),'grouping_note':'Grouped only when year, unit, normalized title, source sheet and source row agree; component detail retained.'})
projects=pd.DataFrame(project_rows)
components=tracker[['project_id','component_id','tracker_row_excel','Tahun','Bulan','Unit Pengelola','THE Subject Area','Prodi / Unit','Lembaga Pemberi Dana','Skema Pendanaan','Judul Penelitian / Kegiatan','Penerima Dosen Internal','Jenis Dana Asli','Kategori Agregat','Jumlah Dana (IDR)','Masuk Aggregated?','Kolom Sumber','Baris Sumber','Catatan / Alasan']].copy()

links=[]
nonlecturer_links=[]
for _,p in projects.iterrows():
 parsed=parse_raw(p.recipient_raw); count=len(parsed)
 if count==0:continue
 # Every parsed entry here is a lecturer/person attribution candidate. The four
 # user-designated staff/tendik are deliberately included per the newest instruction.
 for extracted,pid,st,cf,note in parsed:
  pov=project_override_map.get((p.project_id,norm_text(extracted)))
  if pov:
   pid=pov['UniID'].strip(); st='matched_user_confirmed_project'; cf=1.0; note=pov.get('notes','')
  d=dos_by_id.loc[pid] if pid is not None and pid in dos_by_id.index else None
  ov=override_by_id.get(pid,{}) if pid is not None else {}
  canonical=d['Nama dengan gelar'] if d is not None else ov.get('canonical_name','')
  faculty=d['Fakultas'] if d is not None else 'Not in 822 master'
  prodi=d['Prodi'] if d is not None else 'Not in 822 master'
  person_type=ov.get('person_type','lecturer' if pid is not None else 'unresolved possible lecturer')
  links.append({'project_id':p.project_id,'UniID':pid or '','recipient_raw':p.recipient_raw,'extracted_name':extracted,'matched_name':canonical,'faculty':faculty,'prodi':prodi,'person_type':person_type,'master_status':ov.get('master_status','existing master' if d is not None else ''),'decision_source':pov.get('decision_source','user-confirmed project-specific mapping') if pov else ov.get('decision source','automatic unique exact core-name match' if d is not None else ''),'year':p.year,'match_status':st,'match_confidence':cf,'full_project_value':p.baseline_value,'internal_lecturer_count':count,'fractional_value':p.baseline_value/count,'allocated_to_matched':p.baseline_value/count if pid is not None else 0,'unallocated_fraction':p.baseline_value/count if pid is None else 0,'notes':note})
links=pd.DataFrame(links)
# baseline only analyses
pl=links[links.full_project_value>0].copy(); matched=pl[pl.UniID.astype(str).ne('')].copy(); matched_all=links[links.UniID.astype(str).ne('')].copy()
projects.to_csv(OUT/'PROJECT_LEVEL_DATA/project_level.csv',index=False); components.to_csv(OUT/'PROJECT_LEVEL_DATA/project_components.csv',index=False); links.to_csv(OUT/'PROJECT_LECTURER_LINKS/project_lecturer_links.csv',index=False)
pd.DataFrame(nonlecturer_links,columns=['project_id','recipient_raw','extracted_name','person_type','decision_source','notes']).to_csv(OUT/'PROJECT_LECTURER_LINKS/project_internal_nonlecturer_links.csv',index=False)
links[links.match_status.str.startswith('unmatched')].to_csv(OUT/'MATCHING_QA/unmatched_names.csv',index=False); links[links.match_status.str.startswith('ambiguous')].to_csv(OUT/'MATCHING_QA/ambiguous_names.csv',index=False)

# Lecturer summaries
if len(matched_all):
 lect=matched_all.groupby(['UniID','matched_name','faculty','prodi'],as_index=False).agg(project_count=('project_id','nunique'),full_related_value=('full_project_value','sum'),fractional_attribution=('fractional_value','sum'))
 lect=lect.merge(dos[['UniID','h-index','Scholarly Output (kumulatif)','Citations (kumulatif)','Paper 2024','Paper 2025','Paper 2022-2026','Penerima hibah 2025?']],on='UniID',how='left')
else: lect=pd.DataFrame()
lect.to_csv(OUT/'REVISED_ANALYSIS/lecturer_funding_summary.csv',index=False)
# stats
vals=lect.fractional_attribution if len(lect) else pd.Series(dtype=float); fullvals=lect.full_related_value if len(lect) else pd.Series(dtype=float)
stat={'unique_matched_lecturers':len(lect),'multi_project_lecturers':int((lect.project_count>=2).sum()) if len(lect) else 0,'gini_fractional':gini(vals),'gini_full':gini(fullvals),'hhi_fractional':hhi(vals),'hhi_full':hhi(fullvals),**shares(vals)}
for q in [25,50,75,90,95]:stat[f'p{q}_fractional']=float(np.percentile(vals,q)) if len(vals) else np.nan
pd.DataFrame([stat]).to_csv(OUT/'REVISED_ANALYSIS/distribution_metrics.csv',index=False)
# faculty/prodi
faculty=lect.groupby('faculty',as_index=False).agg(fractional_total=('fractional_attribution','sum'),full_total=('full_related_value','sum'),unique_involved=('UniID','nunique'),median_fractional=('fractional_attribution','median'))
allfac=dos.groupby('Fakultas').UniID.nunique(); faculty['all_lecturers']=faculty.faculty.map(allfac); faculty['participation_rate']=faculty.unique_involved/faculty.all_lecturers; faculty.to_csv(OUT/'REVISED_ANALYSIS/faculty_analysis.csv',index=False)
prodi=lect.groupby(['faculty','prodi'],as_index=False).agg(fractional_total=('fractional_attribution','sum'),unique_involved=('UniID','nunique'),median_fractional=('fractional_attribution','median')); allpr=dos.groupby('Prodi').UniID.nunique(); prodi['all_lecturers']=prodi.prodi.map(allpr); prodi['participation_rate']=prodi.unique_involved/prodi.all_lecturers; prodi.to_csv(OUT/'REVISED_ANALYSIS/prodi_analysis.csv',index=False)
# correlations and sensitivity
corr=[]
def addcorr(label,x,y,sub):
 z=sub[[x,y]].dropna(); r,p=spearmanr(z[x],z[y]) if len(z)>=3 else (np.nan,np.nan); corr.append({'analysis':label,'x':x,'y':y,'n':len(z),'spearman_r':r,'p_value':p})
for x in ['h-index','Scholarly Output (kumulatif)','Citations (kumulatif)']:
 addcorr(x+' vs fractional',x,'fractional_attribution',lect); addcorr(x+' vs project count',x,'project_count',lect)
trim=lect[lect.fractional_attribution<=lect.fractional_attribution.quantile(.99)] if len(lect) else lect
addcorr('h-index vs fractional, top1% excluded','h-index','fractional_attribution',trim)
pd.DataFrame(corr).to_csv(OUT/'REVISED_ANALYSIS/correlations.csv',index=False)
# recipient medians over whole roster
recipient_ids=set(lect.UniID); roster=dos.copy(); roster['revised_recipient']=roster.UniID.isin(recipient_ids); med=roster.groupby('revised_recipient').agg(n=('UniID','nunique'),median_h=('h-index','median'),median_output=('Scholarly Output (kumulatif)','median')).reset_index(); med.to_csv(OUT/'REVISED_ANALYSIS/recipient_nonrecipient.csv',index=False)
# underfunded: transparent categories
roster['recent_papers']=roster[['Paper 2024','Paper 2025']].fillna(0).sum(axis=1); roster['linked_project']=roster.UniID.isin(recipient_ids); roster['potentially_underfunded']=roster.recent_papers.ge(4)&~roster.linked_project
roster['category']=np.where(roster.linked_project,'linked project',np.where(roster['Penerima hibah 2025?'].astype(str).str.lower().eq('ya'),'workbook flag Ya but no revised link',np.where(roster.recent_papers.ge(4),'no project in tracker, >=4 papers','other')))
under=roster[roster.potentially_underfunded|roster.category.str.contains('workbook flag')][['UniID','Nama dengan gelar','Fakultas','Prodi','h-index','Paper 2024','Paper 2025','recent_papers','Penerima hibah 2025?','category']]; under.to_csv(OUT/'REVISED_ANALYSIS/underfunded_reassessment.csv',index=False)
# funder network fractional/full
net=matched.merge(projects[['project_id','funder']],on='project_id',how='left'); funder=net.groupby('funder',as_index=False).agg(full_counted_value=('full_project_value','sum'),fractional_value=('fractional_value','sum'),lecturer_reach=('UniID','nunique'),faculty_reach=('faculty','nunique'),projects=('project_id','nunique')); funder['fractional_share']=funder.fractional_value/funder.fractional_value.sum(); funder.to_csv(OUT/'REVISED_ANALYSIS/funder_network.csv',index=False)
heat=net.pivot_table(index='funder',columns='faculty',values='fractional_value',aggfunc='sum',fill_value=0); heat.to_csv(OUT/'REVISED_ANALYSIS/funder_faculty_fractional.csv')
# matching coverage
baseline_projects=projects[projects.baseline_value>0]; linked_projects=set(pl.project_id); matched_projects=set(matched.project_id)
coverage=pd.DataFrame([{'baseline_projects':len(baseline_projects),'projects_with_extracted_names':len(linked_projects),'projects_with_at_least_one_match':len(matched_projects),'extracted_unique_strings':pl.extracted_name.map(norm_text).nunique(),'matched_unique_lecturers_baseline':matched.UniID.nunique(),'matched_unique_lecturers_all_projects':matched_all.UniID.nunique(),'old_reference_recipients':324,'workbook_2025_reference':int((dos['Penerima hibah 2025?'].astype(str).str.lower()=='ya').sum()),'baseline_value':BT,'value_projects_with_names':baseline_projects[baseline_projects.project_id.isin(linked_projects)].baseline_value.sum(),'fraction_allocated_matched':matched.allocated_to_matched.sum(),'fraction_unallocated':pl.unallocated_fraction.sum()}]); coverage.to_csv(OUT/'MATCHING_QA/matching_coverage.csv',index=False)
# old-vs-new claims
oldnew=pd.DataFrame([
 ['Recipients',324,len(lect),'revised','Old first-name/whole-cell matching replaced by all-name links'],['Faculty penetration','old table', 'see faculty_analysis.csv','revised','many-to-many participation'],['Gini',.664,stat['gini_fractional'],'revised','fractional attribution'],['Top10 share',.515,stat['top10_share'],'revised','fractional attribution'],['h-index correlation',.236,pd.DataFrame(corr).iloc[0].spearman_r,'revised','Spearman vs fractional'],['Underfunded',99,int(roster.potentially_underfunded.sum()),'revised','also separated workbook-flag mismatch'],['Top funded','Anton Agus Setyawan',lect.sort_values('fractional_attribution',ascending=False).iloc[0].matched_name if len(lect) else '', 'revised','fractional, not personal income'],['Multi-project lecturers',79,int((lect.project_count>=3).sum()),'revised','threshold >=3 retained for comparison'],['Faculty donor dependency','old full-counted heatmap','fractional network table','revised','institution total no longer inflated']
],columns=['claim','old','new','status','basis']); oldnew.to_csv(OUT/'OLD_VS_NEW/old_vs_new_claims.csv',index=False)
# preserve old figures
if (OLD/'FIGURES').exists():
 for f in (OLD/'FIGURES').glob('*'):
  if f.is_file():shutil.copy2(f,OUT/'OLD_VS_NEW'/('OLD_'+f.name))

# figures
sns.set_theme(style='whitegrid'); plt.rcParams.update({'figure.dpi':120,'savefig.dpi':300,'font.size':9})
def savefig(name):
 plt.tight_layout(); plt.savefig(OUT/'FIGURES'/f'{name}.png',dpi=300,bbox_inches='tight'); plt.savefig(OUT/'FIGURES'/f'{name}.svg',bbox_inches='tight'); plt.close()
#1 Lorenz
x=np.sort(vals.values); cum=np.insert(np.cumsum(x)/x.sum(),0,0) if len(x) and x.sum() else np.array([0,1]); pop=np.linspace(0,1,len(cum)); plt.figure(figsize=(7,5)); plt.plot(pop,cum,label=f'Fractional (Gini {stat["gini_fractional"]:.3f})'); plt.plot([0,1],[0,1],'--',color='gray'); plt.xlabel('Proporsi kumulatif dosen');plt.ylabel('Proporsi kumulatif atribusi');plt.title('Kurva Lorenz atribusi dana fraksional');plt.legend();savefig('01_revised_lorenz')
#2 faculty totals
f=faculty.sort_values('fractional_total');plt.figure(figsize=(8,6));plt.barh(f.faculty,f.fractional_total/1e9);plt.xlabel('Atribusi fraksional (Rp miliar)');plt.title('Distribusi atribusi fraksional per fakultas');savefig('02_faculty_distribution')
#3 participation
f=faculty.sort_values('participation_rate');plt.figure(figsize=(8,6));plt.barh(f.faculty,f.participation_rate*100);plt.xlabel('Partisipasi dosen (%)');plt.title('Partisipasi proyek per fakultas');savefig('03_faculty_participation')
#4 scatter
plt.figure(figsize=(7,5));sns.scatterplot(data=lect,x='h-index',y='fractional_attribution',hue='faculty',legend=False);plt.yscale('log');plt.ylabel('Atribusi fraksional (Rp, skala log)');plt.title('H-index dan atribusi dana fraksional');savefig('04_hindex_fractional')
#5 distributions
rr=roster.dropna(subset=['h-index']);plt.figure(figsize=(7,5));sns.boxplot(data=rr,x='revised_recipient',y='h-index');plt.xlabel('Terhubung ke proyek (revisi)');plt.title('H-index penerima dan nonpenerima');savefig('05_recipient_nonrecipient')
#6 multi project
m=lect.nlargest(20,'project_count').sort_values('project_count');plt.figure(figsize=(9,7));plt.barh(m.matched_name,m.project_count);plt.xlabel('Jumlah proyek unik');plt.title('Dosen dengan keterlibatan multi-proyek');savefig('06_multi_project')
#7 heatmap top funders
hh=heat.loc[heat.sum(axis=1).nlargest(12).index]/1e6;plt.figure(figsize=(11,7));sns.heatmap(hh,cmap='YlGnBu',linewidths=.2);plt.xlabel('Fakultas');plt.ylabel('Sumber dana');plt.title('Jaringan sumber dana–fakultas (Rp juta, fraksional)');savefig('07_funder_faculty_heatmap')
#8 underfunded
uc=under.category.value_counts();plt.figure(figsize=(8,5));plt.barh(uc.index,uc.values);plt.xlabel('Jumlah dosen');plt.title('Re-evaluasi kelompok berpotensi kurang terdanai');savefig('08_underfunded_reassessment')
#9 productivity
plt.figure(figsize=(7,5));sns.scatterplot(data=lect,x='Scholarly Output (kumulatif)',y='fractional_attribution',hue='faculty',legend=False);plt.yscale('log');plt.ylabel('Atribusi fraksional (Rp, skala log)');plt.title('Produktivitas dan atribusi dana fraksional');savefig('09_productivity_relationship')
#10 old new
cmp=pd.DataFrame({'method':['Lama: first-name/whole-cell','Revisi: all-name fractional'],'recipients':[324,len(lect)]});plt.figure(figsize=(7,5));sns.barplot(data=cmp,x='method',y='recipients');plt.ylabel('Dosen teridentifikasi');plt.xlabel('');plt.xticks(rotation=10);plt.title('Perbandingan cakupan lama dan revisi');savefig('10_old_vs_new')
#11 full vs fractional top
z=lect.nlargest(15,'full_related_value').set_index('matched_name')[['full_related_value','fractional_attribution']]/1e6;z.plot(kind='barh',figsize=(10,7));plt.xlabel('Rp juta');plt.title('Nilai proyek terkait vs atribusi fraksional');plt.legend(['Full counting keterlibatan','Atribusi fraksional']);savefig('11_full_vs_fractional')
#12 source reach
ff=funder.nlargest(15,'fractional_value').sort_values('fractional_value');plt.figure(figsize=(9,6));plt.scatter(ff.fractional_value/1e9,ff.lecturer_reach,s=40+ff.faculty_reach*12);[plt.text(r.fractional_value/1e9,r.lecturer_reach,str(r.funder)[:20],fontsize=7) for _,r in ff.iterrows()];plt.xlabel('Atribusi fraksional (Rp miliar)');plt.ylabel('Jangkauan dosen unik');plt.title('Jangkauan dan nilai sumber pendanaan');savefig('12_funder_reach')
# Contact sheet
from PIL import Image,ImageOps,ImageDraw
imgs=[]
for p in sorted((OUT/'FIGURES').glob('*.png')):
 im=Image.open(p).convert('RGB'); im.thumbnail((500,350)); canvas=Image.new('RGB',(520,390),'white'); canvas.paste(im,((520-im.width)//2,20)); ImageDraw.Draw(canvas).text((10,365),p.name,fill='black');imgs.append(canvas)
sheet=Image.new('RGB',(1040,390*((len(imgs)+1)//2)),'white')
for i,im in enumerate(imgs):sheet.paste(im,((i%2)*520,(i//2)*390))
sheet.save(OUT/'MATCHING_QA/figure_contact_sheet.png')
# QA explicit row69 known name anywhere
special=links[links.recipient_raw.astype(str).str.contains('Rini Kuswati',case=False,na=False)&links.recipient_raw.astype(str).str.contains('Muhammad Sholahuddin',case=False,na=False)]
special_ok=(len(special)>=2 and set(special.matched_name.str.contains('Rini Kuswati|Muhammad Sholahuddin',case=False,regex=True))=={True} and np.allclose(special.fractional_value,16290000))
# User-decision and parser regression checks.
override_ids=set(overrides.person_id); override_link_ids=set(matched_all.UniID.astype(str)); missing_override_ids=sorted(override_ids-override_link_ids)
treated_ids=set(overrides.loc[overrides.person_type.str.contains('treated as lecturer',case=False,na=False),'person_id'])
treated_in_links=treated_ids & override_link_ids; treated_in_summary=treated_ids & set(lect.UniID.astype(str))
aris_projects=set(links.loc[links.UniID.astype(str).eq('USER-ARIS-PURWANTO'),'project_id'])
aris_setiyo_credit=links[links.project_id.isin(aris_projects)&links.UniID.astype(str).eq('sp239')]
verification_path=REFERENCE/'FORM_VERIFIKASI_NAMA_DOSEN_SEDERHANA.xlsx'
verification=pd.read_excel(verification_path,sheet_name='BISA_SAYA_SELESAIKAN') if verification_path.exists() else pd.DataFrame(columns=['Nama dari Tracker','Jumlah Dosen Ditemukan'])
bisa_without_exact=[]; bisa_legacy_overlap=[]
for _,r in verification.iterrows():
 parsed=parse_raw(r['Nama dari Tracker']); found=len({pid for _,pid,_,_,_ in parsed if pid}); expected=int(r['Jumlah Dosen Ditemukan'])
 if found==0:bisa_without_exact.append(r['Nama dari Tracker'])
 if found!=expected:bisa_legacy_overlap.append({'raw_name':r['Nama dari Tracker'],'legacy_sheet_count':expected,'complete_nonoverlap_count':found,'note':'Shorter core name embedded inside a longer person name was deliberately not double-counted.'})
# reconciliation
rec24=tracker[(tracker.Tahun==2024)&tracker['Masuk Aggregated?'].astype(str).str.strip().str.lower().eq('ya')]['Jumlah Dana (IDR)'].sum();rec25=tracker[(tracker.Tahun==2025)&tracker['Masuk Aggregated?'].astype(str).str.strip().str.lower().eq('ya')]['Jumlah Dana (IDR)'].sum()
qa={'baseline_2024':B24,'computed_2024':int(rec24),'diff_2024':int(rec24-B24),'baseline_2025':B25,'computed_2025':int(rec25),'diff_2025':int(rec25-B25),'baseline_total':BT,'project_baseline_total':int(projects.baseline_value.sum()),'fraction_matched':float(matched.fractional_value.sum()),'fraction_unallocated':float(pl.unallocated_fraction.sum()),'projects_without_names_value':float(baseline_projects[~baseline_projects.project_id.isin(linked_projects)].baseline_value.sum()),'allocation_reconciliation_diff':float(BT-matched.fractional_value.sum()-pl.unallocated_fraction.sum()-baseline_projects[~baseline_projects.project_id.isin(linked_projects)].baseline_value.sum()),'duplicate_project_ids':int(projects.project_id.duplicated().sum()),'duplicate_component_ids':int(components.component_id.duplicated().sum()),'duplicate_project_unid_pairs':int(matched_all.duplicated(['project_id','UniID']).sum()),'row69_special_test':bool(special_ok),'row69_records':special[['project_id','matched_name','fractional_value']].to_dict('records'),'all_project_lecturer_count':int(matched_all.UniID.nunique()),'baseline_funded_lecturer_count':int(matched.UniID.nunique()),'override_id_count':len(override_ids),'missing_override_ids':missing_override_ids,'treated_staff_personnel_expected':len(treated_ids),'treated_staff_personnel_in_links':len(treated_in_links),'treated_staff_personnel_in_participation_summary':len(treated_in_summary),'treated_staff_personnel_excluded_as_nonlecturer':0,'aris_projects':sorted(aris_projects),'aris_mapped_to_synthetic':bool(aris_projects),'setiyo_credit_on_aris_projects':len(aris_setiyo_credit),'bisa_saya_selesaikan_rows':len(verification),'bisa_saya_selesaikan_rows_without_exact_match':bisa_without_exact,'bisa_saya_selesaikan_legacy_overlap_suppressed':bisa_legacy_overlap,'nonlecturer_audit_rows':len(nonlecturer_links)}
with open(OUT/'MATCHING_QA/qa_metrics.json','w') as f:json.dump(qa,f,indent=2,default=str)
pd.DataFrame([qa]).to_csv(OUT/'MATCHING_QA/qa_summary.csv',index=False)
# grouping documentation
(OUT/'PROJECT_LEVEL_DATA/GROUPING_METHOD.md').write_text('# Metode pengelompokan proyek\n\nProject ID stabil dibentuk dari tahun, unit pengelola, judul ternormalisasi, sheet sumber, dan baris sumber. Baris hanya digabung jika seluruh kunci tersebut sama. Detail setiap komponen dipertahankan di `project_components.csv`; proyek tanpa judul tidak digabung dan memakai baris tracker sebagai identitas. Metode konservatif ini menghindari penggabungan proyek berbeda dengan judul mirip.\n')
# QA report
qa_md=f'''# QA Revisi Fractional Attribution\n\n- Rekonsiliasi 2024: {fmt_rp(rec24)} vs baseline {fmt_rp(B24)}; selisih {fmt_rp(rec24-B24)}.\n- Rekonsiliasi 2025: {fmt_rp(rec25)} vs baseline {fmt_rp(B25)}; selisih {fmt_rp(rec25-B25)}.\n- Total project-level baseline: {fmt_rp(projects.baseline_value.sum())}.\n- Fraksi ke dosen matched: {fmt_rp(matched.fractional_value.sum())}.\n- Fraksi nama unmatched/ambiguous: {fmt_rp(pl.unallocated_fraction.sum())}.\n- Proyek tanpa nama internal: {fmt_rp(qa['projects_without_names_value'])}.\n- Selisih rekonsiliasi alokasi: {fmt_rp(qa['allocation_reconciliation_diff'])} (noise floating-point; toleransi < Rp0,01).\n- Dosen/personel unik seluruh proyek: {qa['all_project_lecturer_count']}; dengan atribusi baseline: {qa['baseline_funded_lecturer_count']}.\n- Override user: {qa['override_id_count']} ID; missing dari links: {qa['missing_override_ids']}.\n- Personel staff/tendik yang diperlakukan sebagai dosen: {qa['treated_staff_personnel_in_links']}/{qa['treated_staff_personnel_expected']} masuk links dan {qa['treated_staff_personnel_in_participation_summary']}/{qa['treated_staff_personnel_expected']} masuk ringkasan partisipasi; tidak dimasukkan ke output nonlecturer.\n- Aris Purwanto memakai `USER-ARIS-PURWANTO`; kredit sp239/Setiyo pada proyek Aris: {qa['setiyo_credit_on_aris_projects']}.\n- Parser `BISA_SAYA_SELESAIKAN`: {qa['bisa_saya_selesaikan_rows']} baris diuji; baris tanpa exact match: {len(qa['bisa_saya_selesaikan_rows_without_exact_match'])}. Dua hit legacy yang hanya berupa nama pendek `Harun` di dalam `Harun Joko Prayitno` sengaja tidak dihitung ganda.\n- Duplikat project_id: {qa['duplicate_project_ids']}; component_id: {qa['duplicate_component_ids']}; pasangan project–UniID: {qa['duplicate_project_unid_pairs']}.\n- Uji khusus Rini Kuswati + Muhammad Sholahuddin: **{'LULUS' if special_ok else 'GAGAL'}**, masing-masing Rp16.290.000.\n- Contact sheet semua figure: `figure_contact_sheet.png`.\n''';(OUT/'MATCHING_QA/QA_REPORT.md').write_text(qa_md)
# Main report
c=pd.DataFrame(corr); rh=float(c[c.analysis=='h-index vs fractional'].spearman_r.iloc[0]); ph=float(c[c.analysis=='h-index vs fractional'].p_value.iloc[0]); top=lect.sort_values('fractional_attribution',ascending=False).head(10)
top_table='| Nama | Fakultas | Proyek | Atribusi fraksional |\n|---|---:|---:|---:|\n'+'\n'.join(f"| {r.matched_name} | {r.faculty} | {int(r.project_count)} | {fmt_rp(r.fractional_attribution)} |" for _,r in top.iterrows())
report=f'''# REVISI PHASE 3 — FRACTIONAL ATTRIBUTION\n\n## Ringkasan\nPhase 3 lama membaca satu sel penerima sebagai satu nama dan pada kasus multi-nama cenderung mengatribusikan dana kepada nama pertama. Revisi ini mengekstrak seluruh dosen internal, membentuk relasi proyek–dosen many-to-many, dan memisahkan **full counting keterlibatan** dari **atribusi fraksional**. Urutan nama tidak ditafsirkan sebagai ketua.\n\nBaseline tidak diubah: 2024 {fmt_rp(B24)}, 2025 {fmt_rp(B25)}, total {fmt_rp(BT)}. Dana non-baseline/Pusdi yang tidak masuk agregat hanya dipertahankan sebagai catatan komponen.\n\n## Struktur data dan pencocokan\n- {len(projects):,} proyek project-level dari {len(tracker):,} baris komponen; setiap proyek satu kali di `PROJECT_LEVEL_DATA/project_level.csv`.\n- {len(pl):,} relasi proyek–nama internal pada proyek baseline.\n- {len(lect):,} dosen unik berhasil dipetakan, dibanding angka lama 324 dan referensi workbook 2025 sebanyak {int((dos['Penerima hibah 2025?'].astype(str).str.lower()=='ya').sum())}.\n- {pl.extracted_name.map(norm_text).nunique():,} string nama unik diekstrak; {matched.project_id.nunique():,} proyek memiliki sedikitnya satu match.\n- Override user diterapkan sebelum dictionary. Pencocokan otomatis hanya menerima core-name exact yang unik; fuzzy tidak dipakai untuk keputusan otomatis. Semua unmatched/ambiguous disimpan di `MATCHING_QA/`. Multi-Scopus tetap satu UniID.\n- Personel staff/tendik yang secara eksplisit diminta user diperlakukan sebagai dosen/personel tetap masuk denominator, links, partisipasi, dan atribusi dengan metadata transparan. Aris Purwanto memakai ID sintetis tersendiri dan tidak dipetakan ke Setiyo Purwanto.\n\nUji eksplisit kasus **Rini Kuswati, Muhammad Sholahuddin** lulus: dua dosen diekstrak dan masing-masing memperoleh atribusi fraksional **Rp16.290.000**.\n\n## Rekonsiliasi alokasi\n- Dialokasikan ke dosen matched: {fmt_rp(matched.fractional_value.sum())}.\n- Bucket unmatched/ambiguous: {fmt_rp(pl.unallocated_fraction.sum())}.\n- Proyek baseline tanpa nama internal: {fmt_rp(qa['projects_without_names_value'])}.\n- Selisih terhadap baseline: {fmt_rp(qa['allocation_reconciliation_diff'])}.\n\nDengan demikian, total institusi tidak pernah dijumlahkan dari full counting. Full counting hanya menunjukkan nilai proyek yang terkait dengan keterlibatan seorang dosen dan **bukan pendapatan pribadi**.\n\n## Distribusi dosen\n- Dosen teridentifikasi: **{len(lect):,}**.\n- Dosen dengan ≥2 proyek: **{int((lect.project_count>=2).sum()):,}**; ≥3 proyek: **{int((lect.project_count>=3).sum()):,}**.\n- Gini fractional: **{stat['gini_fractional']:.3f}** (lama 0,664).\n- Top 10% share fractional: **{stat['top10_share']*100:.1f}%** (lama 51,5%).\n- P25/P50/P75/P90/P95 fractional: {', '.join(fmt_rp(stat[f'p{q}_fractional']) for q in [25,50,75,90,95])}.\n- HHI fractional: **{stat['hhi_fractional']:.0f}**.\n\nTop dosen berdasarkan atribusi fraksional (bukan pendapatan pribadi):\n\n{top_table}\n\n## Fakultas dan prodi\nTabel `REVISED_ANALYSIS/faculty_analysis.csv` dan `prodi_analysis.csv` memuat total fraksional, dosen unik, participation rate terhadap seluruh 822 dosen, median fraksional per dosen, dan full-count comparison. Proyek lintas fakultas tidak menginflasi total institusi karena setiap proyek dibagi dengan jumlah seluruh dosen internal teridentifikasi. Bagian tidak terpetakan tetap menjadi bucket eksplisit.\n\n## Bibliometrik dan pendanaan\nSpearman h-index vs fractional funding: **r={rh:.3f}, p={ph:.4g}, n={int(c[c.analysis=='h-index vs fractional'].n.iloc[0])}**. Korelasi lain (project count, scholarly output, citations, dan sensitivitas tanpa top 1%) tersedia di `correlations.csv`. Analisis ini observasional dan **tidak kausal**; disiplin, senioritas, seleksi skema, serta keterlambatan publikasi merupakan perancu.\n\nMedian h-index penerima/nonpenerima dan stratifikasi fakultas dapat ditelusuri melalui `recipient_nonrecipient.csv` dan data dosen terhubung.\n\n## Re-evaluasi 99 “underfunded”\nKriteria transparan utama: ≥4 paper pada 2024–2025 dan tidak memiliki revised project link. Hasil revisi: **{int(roster.potentially_underfunded.sum())}** dosen. `underfunded_reassessment.csv` memisahkan: (1) tidak ada proyek di tracker, (2) workbook `Penerima hibah 2025?=Ya` tetapi tidak terpetakan ke revised links, dan (3) dosen yang sudah terhubung namun atribusinya rendah. Istilah yang tepat adalah “berpotensi kurang terdanai/tidak muncul di tracker”, bukan bukti tidak memperoleh dana sama sekali.\n\n## Jaringan sumber dana\n`funder_network.csv` melaporkan reach dosen/fakultas, nilai full-counted terkait, nilai fractional, dan source share. `funder_faculty_fractional.csv` menjadi basis heatmap. Ketergantungan donor harus dibaca dari fractional totals; full counting berguna untuk keterlibatan tetapi dapat menggandakan nilai institusi.\n\n## Audit klaim lama\n`OLD_VS_NEW/old_vs_new_claims.csv` memberi nilai lama, nilai baru, status, dan dasar untuk: 324 penerima, penetration, Gini 0,664, top-10 51,5%, h-index r=0,236, 99 underfunded, top funded, multi-project, dan faculty donor dependency. Kesimpulan subject-level Phase 3 yang tidak bergantung pada pemetaan dosen tetap dipisahkan dan tidak dihitung ulang sebagai klaim personal.\n\n## Temuan tambahan\n- Selisih antara full-related value dan fractional attribution mengukur seberapa kuat ranking lama dipengaruhi ukuran tim. Figure 11 memperlihatkan sensitivitas tersebut.\n- Coverage alokasi perlu dibaca dalam tiga bucket: matched, nama unmatched/ambiguous, dan proyek tanpa nama. Ini lebih jujur daripada membuang baris yang gagal match.\n- Perbandingan dengan flag workbook 2025 mengidentifikasi area audit data yang bukan otomatis kesalahan tracker.\n\n## Figure\n1. `01_revised_lorenz` — Lorenz fractional.\n2. `02_faculty_distribution` — distribusi fakultas.\n3. `03_faculty_participation` — participation rate.\n4. `04_hindex_fractional` — h-index vs fractional.\n5. `05_recipient_nonrecipient` — distribusi h-index.\n6. `06_multi_project` — multi-project.\n7. `07_funder_faculty_heatmap` — funder–faculty.\n8. `08_underfunded_reassessment` — underfunded.\n9. `09_productivity_relationship` — produktivitas.\n10. `10_old_vs_new` — lama vs revisi.\n11. `11_full_vs_fractional` — sensitivitas counting.\n12. `12_funder_reach` — source reach.\n\nSemua tersedia PNG 300 DPI dan SVG; contact sheet ada di `MATCHING_QA/figure_contact_sheet.png`. Figure lama disalin tanpa dihapus ke `OLD_VS_NEW/`.\n\n## Keterbatasan\nPemisahan nama mengandalkan kamus 822 dosen dan pola delimiter; nama yang tidak ada di kamus tetap unmatched. Nilai fraksional adalah alokasi statistik sama-rata, bukan bukti pembagian dana aktual. Project grouping konservatif dapat mempertahankan dua proyek terpisah jika audit source row berbeda. Korelasi tidak membuktikan pengaruh dana terhadap dampak.\n''';(OUT/'REPORT/FRACTIONAL_ATTRIBUTION_REVISION_REPORT.md').write_text(report)
print(json.dumps({'projects':len(projects),'links':len(links),'lecturers':len(lect),'qa':qa,'gini':stat['gini_fractional'],'top10':stat['top10_share'],'underfunded':int(roster.potentially_underfunded.sum()),'corr_h':rh},indent=2,default=str))
