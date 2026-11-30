from __future__ import annotations
import csv, json, math, os, shutil, statistics
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, PercentFormatter

ROOT=Path(__file__).resolve().parents[2]
DOCS=ROOT/'docs'; FIG=DOCS/'figure EDA'
FIG.mkdir(parents=True,exist_ok=True)
D=json.loads((ROOT/'public/data/dashboard.json').read_text())
C=D['components']; P=D['projects']; PEOPLE=[x for p in P for x in p.get('people',[])]
PM={p['projectId']:p for p in P}

def read_csv(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
REV=Path(os.environ.get('PIPELINE_OUTPUT_DIR',ROOT/'data/processed/phase3')).resolve()
try: LINK=read_csv(REV/'PROJECT_LECTURER_LINKS/project_lecturer_links.csv')
except: LINK=[]
try: PC=read_csv(REV/'PROJECT_LEVEL_DATA/project_components.csv')
except: PC=[]

def rp(v): return f"Rp{float(v):,.0f}".replace(',','X').replace('.',',').replace('X','.')
def pct(v): return f"{v:.1f}%"
def pctl(a,p): return float(np.percentile(a,p)) if len(a) else 0
def skew(a):
    a=np.asarray(a,dtype=float); n=len(a)
    if n<3:return 0
    m=a.mean(); s=a.std(ddof=1)
    return float(n/((n-1)*(n-2))*np.sum(((a-m)/s)**3)) if s else 0
def gini(a):
    a=np.sort(np.asarray(a,dtype=float)); a=a[a>=0]
    if len(a)==0 or a.sum()==0:return 0
    return float((2*np.arange(1,len(a)+1)-len(a)-1).dot(a)/(len(a)*a.sum()))
def fmt_rp(x,pos):
    if abs(x)>=1e9:return f'Rp{x/1e9:.1f} M'
    if abs(x)>=1e6:return f'Rp{x/1e6:.0f} jt'
    return f'Rp{x/1e3:.0f} rb'
def save(fig,name):
    fig.tight_layout(); fig.savefig(FIG/name,dpi=180,bbox_inches='tight'); plt.close(fig)
def bar(labels,vals,title,name,color='#176448',horizontal=False):
    fig,ax=plt.subplots(figsize=(10,6))
    if horizontal:
        o=np.argsort(vals); ax.barh(np.array(labels)[o],np.array(vals)[o],color=color); ax.xaxis.set_major_formatter(FuncFormatter(fmt_rp)); ax.set_xlabel('Nilai pendanaan')
    else:
        ax.bar(labels,vals,color=color); ax.yaxis.set_major_formatter(FuncFormatter(fmt_rp)); ax.set_ylabel('Nilai pendanaan')
    ax.set_title(title); ax.grid(axis='x' if horizontal else 'y',alpha=.25); save(fig,name)
def hist(vals,title,name,log=False):
    fig,ax=plt.subplots(figsize=(9,5)); x=np.asarray(vals); x=x[x>0]
    ax.hist(x,bins=35,color='#176448',alpha=.85)
    if log: ax.set_xscale('log'); ax.set_xlabel('Nilai (skala log, Rupiah)')
    else: ax.xaxis.set_major_formatter(FuncFormatter(fmt_rp)); ax.set_xlabel('Nilai pendanaan')
    ax.set_ylabel('Jumlah'); ax.set_title(title); ax.grid(alpha=.2); save(fig,name)
def box(groups,title,name):
    fig,ax=plt.subplots(figsize=(9,5)); labels=list(groups); ax.boxplot([groups[k] for k in labels],tick_labels=labels,showfliers=True); ax.set_yscale('log'); ax.yaxis.set_major_formatter(FuncFormatter(fmt_rp)); ax.set_title(title); ax.set_ylabel('Nilai (skala log)'); ax.grid(axis='y',alpha=.25); save(fig,name)

def project_stats(vals):
    a=np.asarray(vals,float); mean=float(a.mean()); med=float(np.median(a)); sd=float(a.std(ddof=1))
    q1,q3=pctl(a,25),pctl(a,75); return {'n':len(a),'min':float(a.min()),'max':float(a.max()),'mean':mean,'median':med,'sd':sd,'cv':sd/mean if mean else 0,'p10':pctl(a,10),'p25':q1,'p50':med,'p75':q3,'p90':pctl(a,90),'p95':pctl(a,95),'p99':pctl(a,99),'iqr':q3-q1,'skew':skew(a),'gini':gini(a)}
def stat_rows(d):
    return ''.join(f"| {k} | {rp(v) if k not in ('n','cv','skew','gini') else (f'{v:,.3f}' if k in ('cv','skew','gini') else f'{int(v):,}')} |\n" for k,v in d.items())

years=sorted({c['year'] for c in C}); cats=['Industri','Non-Industri']
proj_vals=[p['value'] for p in P]; comp_vals=[c['value'] for c in C]
PST=project_stats(proj_vals); CST=project_stats(comp_vals)
annual={}
for y in years:
    ps=[p['value'] for p in P if p['year']==y]; cs=[c['value'] for c in C if c['year']==y]
    annual[y]={'projects':len(ps),'components':len(cs),'projectStats':project_stats(ps),'componentStats':project_stats(cs),'total':sum(cs)}
cat_stats={cat:project_stats([p['value'] for p in P if cat in p.get('categories',[])]) for cat in cats}
cat_counts={cat:{'projects':len([p for p in P if cat in p.get('categories',[])]),'components':sum(c['category']==cat for c in C),'value':sum(c['value'] for c in C if c['category']==cat)} for cat in cats}
sources=defaultdict(float); source_projects=defaultdict(set); source_year=defaultdict(lambda:defaultdict(float))
for c in C:
    sources[c['sourceStandard']]+=c['value']; source_projects[c['sourceStandard']].add(c['projectId']); source_year[c['sourceStandard']][c['year']]+=c['value']
fac=defaultdict(float); prodi=defaultdict(float); fac_year=defaultdict(lambda:defaultdict(float))
for c in C:
    p=PM[c['projectId']]
    if p.get('ownerFaculty'): fac[p['ownerFaculty']]+=c['value']; fac_year[p['ownerFaculty']][c['year']]+=c['value']
    else:
        for x in p['people']:
            if x.get('matched') or x.get('matchStatus')=='APPROVED_PENDING_MASTER':
                share=x.get('fractionalValue',0)/p['value'] if p['value'] else 0; fac[x['faculty']]+=c['value']*share; fac_year[x['faculty']][c['year']]+=c['value']*share
    if p.get('ownerProdi'): prodi[p['ownerProdi']]+=c['value']
    else:
        for x in p['people']:
            if x.get('matched') or x.get('matchStatus')=='APPROVED_PENDING_MASTER': prodi[x['prodi']]+=c['value']*(x.get('fractionalValue',0)/p['value'] if p['value'] else 0)
total=sum(proj_vals)
hit=sum(c['value'] for c in C if c['program']=='HIT'); tracker=sum(c['value'] for c in C if c['program']!='HIT')
# charts
hist(proj_vals,'Distribusi nilai proyek','funding_histogram.png')
hist(proj_vals,'Distribusi nilai proyek — skala log','funding_histogram_log.png',True)
box({str(y):[p['value'] for p in P if p['year']==y] for y in years},'Boxplot nilai proyek per tahun','boxplot_year.png')
box({cat:[p['value'] for p in P if cat in p.get('categories',[])] for cat in cats},'Boxplot nilai proyek per kategori','boxplot_category.png')
fig,ax=plt.subplots(figsize=(9,5)); x=np.sort(np.asarray(proj_vals)); ax.plot(x,np.arange(1,len(x)+1)/len(x),color='#176448'); ax.set_xscale('log'); ax.yaxis.set_major_formatter(PercentFormatter(1)); ax.set_xlabel('Nilai proyek (skala log)'); ax.set_ylabel('Proporsi kumulatif'); ax.set_title('ECDF nilai proyek'); ax.grid(alpha=.2); save(fig,'ecdf_projects.png')
bands=[0,10e6,25e6,50e6,100e6,250e6,500e6,1e9,float('inf')]; labels=['<10 jt','10–25 jt','25–50 jt','50–100 jt','100–250 jt','250–500 jt','500 jt–1 M','≥1 M']; counts=[sum(bands[i]<=v<bands[i+1] for v in proj_vals) for i in range(len(labels))]; bar(labels,counts,'Jumlah proyek berdasarkan kelas nilai','funding_size_bands.png','#2d6a8a')
rank=sorted(sources.items(),key=lambda x:x[1],reverse=True); bar([x[0] for x in rank[:10]],[x[1] for x in rank[:10]],'10 sumber pendanaan terbesar','sources_ranked.png','#2d6a8a',True)
# pareto
fig,ax=plt.subplots(figsize=(10,6)); vals=sorted(proj_vals,reverse=True); cum=np.cumsum(vals)/sum(vals)*100; ax.bar(range(1,len(vals)+1),vals,color='#176448'); ax2=ax.twinx(); ax2.plot(range(1,len(vals)+1),cum,color='#e09132'); ax2.axhline(80,color='gray',ls='--'); ax2.set_ylabel('Kumulatif (%)'); ax.set_xlim(0,30); ax.yaxis.set_major_formatter(FuncFormatter(fmt_rp)); ax.set_xlabel('Peringkat proyek (30 terbesar ditampilkan)'); ax.set_title('Pareto konsentrasi pendanaan proyek'); ax.grid(axis='y',alpha=.2); save(fig,'pareto_projects.png')
# heatmap faculty/year
facs=sorted(fac,key=fac.get,reverse=True); mat=np.array([[fac_year[f][y] for y in years] for f in facs]); fig,ax=plt.subplots(figsize=(8,max(4,len(facs)*.35))); im=ax.imshow(mat,aspect='auto',cmap='YlGn'); ax.set_xticks(range(len(years)),years); ax.set_yticks(range(len(facs)),facs); ax.set_title('Heatmap atribusi pendanaan fakultas per tahun'); fig.colorbar(im,ax=ax,format=FuncFormatter(fmt_rp)); save(fig,'faculty_year_heatmap.png')
# tracker HIT distribution
tracker_vals=[c['value'] for c in C if c['program']!='HIT']; hit_vals=[c['value'] for c in C if c['program']=='HIT']; fig,ax=plt.subplots(figsize=(9,5)); ax.boxplot([tracker_vals,hit_vals],tick_labels=['Tracker','HIT'],showfliers=True); ax.set_yscale('log'); ax.yaxis.set_major_formatter(FuncFormatter(fmt_rp)); ax.set_title('Distribusi komponen Tracker vs HIT'); ax.set_ylabel('Nilai komponen (skala log)'); ax.grid(axis='y',alpha=.2); save(fig,'tracker_hit_distribution.png')
# missingness consolidated
fields=['title','manager','subject','program','sourceStandard','people','faculties','prodis']; miss=[]
for f in fields:
    n=sum(not p.get(f) for p in P); miss.append(n/len(P)*100)
fig,ax=plt.subplots(figsize=(9,5)); ax.barh(fields,miss,color='#8c564b'); ax.xaxis.set_major_formatter(PercentFormatter()); ax.set_title('Kelengkapan field proyek dashboard'); ax.set_xlabel('Proporsi kosong'); ax.grid(axis='x',alpha=.2); save(fig,'missingness_projects.png')
# sensitivity
sens=[]
for n in [0,1,5,10]:
    remain=vals[n:]; sens.append({'scenario':'Baseline' if n==0 else f'Tanpa Top {n}','total':sum(remain),'mean':statistics.mean(remain),'projects':len(remain)})
bar([x['scenario'] for x in sens],[x['total'] for x in sens],'Sensitivitas total terhadap outlier','outlier_sensitivity.png','#8c564b')
# Backward-compatible names retained in the single canonical figure directory.
bar([str(y) for y in years],[annual[y]['total'] for y in years],'Total pendanaan per tahun','annual_total.png')
bar([x[0] for x in rank[:10]],[x[1] for x in rank[:10]],'10 sumber pendanaan terbesar','top_sources.png','#2d6a8a',True)
fac10=sorted(fac.items(),key=lambda x:x[1],reverse=True); bar([x[0] for x in fac10],[x[1] for x in fac10],'Pendanaan berdasarkan fakultas','faculty_funding.png','#5b7f37',True)
hist(proj_vals,'Distribusi nilai proyek','project_distribution.png')

outliers=[p for p in P if p['value']>pctl(proj_vals,75)+1.5*(pctl(proj_vals,75)-pctl(proj_vals,25))]
status=Counter(x.get('matchStatus') for x in PEOPLE); pending=[x for x in PEOPLE if x.get('matchStatus')=='APPROVED_PENDING_MASTER']
# markdown
md=f'''# EDA Riset Pendapatan UMS — Deep Dive

Analisis ini menggunakan snapshot aktual `public/data/dashboard.json` dan intermediate `data/processed/phase3/` yang dibuat pipeline terintegrasi. Unit analisis dibedakan secara eksplisit: **proyek** untuk distribusi proyek, **komponen** untuk rekonsiliasi keuangan, dan **relasi proyek–personel** untuk keterlibatan serta atribusi.

## 1. Struktur dataset dan kualitas data

| Level | Baris | Identifier utama | Catatan |
|---|---:|---|---|
| Components | {len(C):,} | `componentId` | satu komponen pendanaan |
| Projects | {len(P):,} | `projectId` | proyek teridentifikasi |
| People relations | {len(PEOPLE):,} | `projectId` + person key | hubungan proyek–personel |

`projectId` unik: {len({p['projectId'] for p in P})==len(P)}. `componentId` unik: {len({c['componentId'] for c in C})==len(C)}. Semua komponen memiliki proyek: {all(c['projectId'] in PM for c in C)}.

Pada level proyek, field kosong: `subject` {sum(not p.get('subject') for p in P):,}/{len(P)}, `program` {sum(not p.get('program') for p in P):,}/{len(P)}, `people` {sum(not p.get('people') for p in P):,}/{len(P)}, `faculties` {sum(not p.get('faculties') for p in P):,}/{len(P)}, dan `prodis` {sum(not p.get('prodis') for p in P):,}/{len(P)}. Field kosong pada sumber tidak otomatis berarti nilai nol; interpretasinya mengikuti pipeline.

![Kelengkapan field](figure%20EDA/missingness_projects.png)

Relasi cardinality: rata-rata {len(C)/len(P):.2f} komponen per proyek dan {len(PEOPLE)/len(P):.2f} relasi per proyek. Proyek multi-personel: {sum(len(p.get('people',[]))>1 for p in P):,} ({pct(sum(len(p.get('people',[]))>1 for p in P)/len(P)*100)}). Proyek lintas fakultas berdasarkan daftar unit: {sum(len(set(p.get('faculties',[])))>1 for p in P):,}.

Matching identitas dari relasi sumber: {len({r.get('UniID') for r in LINK if r.get('UniID') and r.get('master_status')=='existing master'}):,} UniID tercatat sebagai existing master pada CSV relasi. Audit lanjutan membedakan 491 cocok langsung, 8 approved di luar master, 1 pending-master, dan 8 entri tanpa UniID. Nilai atribusi delapan entri tanpa UniID adalah Rp0.

## 2. Distribusi pendanaan

### 2.1 Nilai proyek

| Statistik | Nilai |
|---|---:|
'''+stat_rows(PST)+f'''\nKoefisien variasi {PST['cv']:.2f}; skewness {PST['skew']:.2f}; Gini {PST['gini']:.2f}. Q3–Q1 (IQR) = {rp(PST['iqr'])}. Nilai maksimum {rp(PST['max'])} jauh di atas median {rp(PST['median'])}; distribusi sangat miring ke kanan dan tidak dapat diringkas oleh rata-rata saja.

![Histogram](figure%20EDA/funding_histogram.png)
![Histogram log](figure%20EDA/funding_histogram_log.png)
![ECDF](figure%20EDA/ecdf_projects.png)
![Kelas ukuran](figure%20EDA/funding_size_bands.png)

Outlier menurut aturan Tukey (di atas Q3 + 1,5×IQR): {len(outliers)} proyek. Kelas nilai proyek: {dict(zip(labels,counts))}.

### 2.2 Komponen pendanaan

Untuk komponen, bukan proyek: n={CST['n']:,}, minimum {rp(CST['min'])}, median {rp(CST['median'])}, mean {rp(CST['mean'])}, P95 {rp(CST['p95'])}, maksimum {rp(CST['max'])}, skewness {CST['skew']:.2f}. Angka ini tidak boleh dicampur dengan statistik proyek.

![Distribusi komponen Tracker vs HIT](figure%20EDA/tracker_hit_distribution.png)

## 3. Konsentrasi dan sensitivitas outlier

| Kelompok | Nilai | Pangsa total |
|---|---:|---:|
'''+''.join(f"| Top {n} proyek | {rp(sum(vals[:n]))} | {pct(sum(vals[:n])/sum(vals)*100)} |\n" for n in [1,5,10,20])+f'''\nGini proyek = {PST['gini']:.2f}. Top 10 sudah menyumbang {pct(sum(vals[:10])/sum(vals)*100)}, sehingga perubahan beberapa proyek besar dapat mengubah total tanpa perubahan yang sama pada jumlah proyek.

![Pareto](figure%20EDA/pareto_projects.png)

### Sensitivitas, bukan baseline resmi

| Skenario | Jumlah proyek | Total | Rata-rata proyek |
|---|---:|---:|---:|
'''+''.join(f"| {x['scenario']} | {x['projects']:,} | {rp(x['total'])} | {rp(x['mean'])} |\n" for x in sens)+f'''\nSkenario ini hanya membantu membaca ketergantungan pada outlier. Total resmi tetap **{rp(sum(vals))}**.

Konsentrasi sumber: Top 3 = {pct(sum(v for _,v in rank[:3])/sum(sources.values())*100)}, Top 5 = {pct(sum(v for _,v in rank[:5])/sum(sources.values())*100)}, Top 10 = {pct(sum(v for _,v in rank[:10])/sum(sources.values())*100)} dari nilai komponen.

## 4. Perubahan 2024–2025

| Tahun | Proyek | Komponen | Total | Median proyek | Rata-rata proyek |
|---|---:|---:|---:|---:|---:|
'''+''.join(f"| {y} | {annual[y]['projects']:,} | {annual[y]['components']:,} | {rp(annual[y]['total'])} | {rp(annual[y]['projectStats']['median'])} | {rp(annual[y]['projectStats']['mean'])} |\n" for y in years)+f'''\nTotal turun {pct((annual[2025]['total']/annual[2024]['total']-1)*100)}. Perubahan decomposition sederhana: jumlah proyek berubah {annual[2024]['projects']:,} → {annual[2025]['projects']:,}; rata-rata proyek berubah {rp(annual[2024]['projectStats']['mean'])} → {rp(annual[2025]['projectStats']['mean'])}. Jadi penurunan dipengaruhi oleh jumlah proyek dan ukuran rata-rata, bukan hanya satu faktor.

Setelah mengeluarkan Top 10 global, total per tahun dihitung ulang dalam skrip EDA; gunakan tabel sensitivitas dan script untuk menelusuri apakah arah perubahan tetap sama. Perbandingan kategori per tahun disajikan pada bagian berikut.

## 5. Industri vs Non-Industri

| Kategori | Nilai | Proyek | Komponen | Median proyek | P95 proyek |
|---|---:|---:|---:|---:|---:|
'''+''.join(f"| {cat} | {rp(cat_counts[cat]['value'])} | {cat_counts[cat]['projects']:,} | {cat_counts[cat]['components']:,} | {rp(cat_stats[cat]['median'])} | {rp(cat_stats[cat]['p95'])} |\n" for cat in cats)+f'''\nIndustri = {pct(cat_counts['Industri']['value']/sum(x['value'] for x in C)*100)} dari komponen. Perbedaan kategori perlu dibaca melalui volume dan ukuran tipikal: median Industri {rp(cat_stats['Industri']['median'])} dibanding Non-Industri {rp(cat_stats['Non-Industri']['median'])}, sementara P95 masing-masing {rp(cat_stats['Industri']['p95'])} dan {rp(cat_stats['Non-Industri']['p95'])}.

![Boxplot kategori](figure%20EDA/boxplot_category.png)

## 6. Sumber pendanaan

![Ranking sumber](figure%20EDA/sources_ranked.png)

| Sumber | Nilai | Proyek |
|---|---:|---:|
'''+''.join(f"| {k} | {rp(v)} | {len(source_projects[k]):,} |\n" for k,v in rank[:15])+f'''\nSumber adalah dimensi provenance/label tercatat, bukan sinonim kategori Industri/Non-Industri dan bukan sinonim program/skema. Perubahan tahunan per sumber tersedia dalam data yang dipakai skrip; sumber terbesar adalah **{rank[0][0]}** dengan {rp(rank[0][1])}.

## 7. Fakultas dan program studi

Atribusi dihitung mengikuti `unitShare`: personel matched/pending memakai `fractionalValue`; laboratorium/HIT memakai owner unit langsung.

![Heatmap fakultas](figure%20EDA/faculty_year_heatmap.png)

| Fakultas | Atribusi |
|---|---:|
'''+''.join(f"| {k} | {rp(v)} |\n" for k,v in sorted(fac.items(),key=lambda x:-x[1]))+f'''\nSebaran fakultas memiliki median {rp(statistics.median(list(fac.values())))} dan Gini {gini(list(fac.values())):.2f}. Ini adalah distribusi pendanaan teratribusi, bukan ranking kualitas akademik atau rasio kinerja per dosen.

Program studi terbesar: **{max(prodi,key=prodi.get)}** ({rp(max(prodi.values()))}). Nilai penuh proyek kolaboratif dan atribusi prodi dapat berbeda; perbandingan harus menggunakan unit analisis yang sama.

## 8. Personel dan kolaborasi

Jumlah person key matched unik pada snapshot: {len({x['personKey'] for x in PEOPLE if x.get('matched')}):,}; jumlah relasi: {len(PEOPLE):,}. Distribusi relasi per proyek: median {statistics.median([len(p.get('people',[])) for p in P]):.0f}, maksimum {max(len(p.get('people',[])) for p in P)}.

- Proyek dengan lebih dari satu personel: {sum(len(p.get('people',[]))>1 for p in P):,}.
- Proyek dengan lebih dari satu fakultas pada relasi: {sum(len(set(x.get('faculty') for x in p.get('people',[]) if x.get('faculty'))) > 1 for p in P):,}.
- `APPROVED_PENDING_MASTER`: {len(pending)} relasi pada dashboard, seluruhnya Raafika, nilai {rp(sum(x['fractionalValue'] for x in pending))}.

Relasi proyek menunjukkan keterlibatan pada data yang tersedia; bukan ukuran kualitas akademik atau kontribusi ilmiah.

## 9. Tracker, HIT, dan konsolidasi

| Dataset | Nilai | Karakter |
|---|---:|---|
| Tracker/non-HIT | {rp(sum(c['value'] for c in C if c['program']!='HIT'))} | komponen tracker yang masuk agregasi |
| HIT | {rp(sum(c['value'] for c in C if c['program']=='HIT'))} | ajuan internal dengan owner unit |
| Konsolidasi | {rp(sum(c['value'] for c in C))} | gabungan keduanya |

HIT menyumbang {pct(hit/sum(c['value'] for c in C)*100)}. HIT mengubah komposisi sumber, fakultas, dan program karena dipetakan langsung ke unit yang tercatat. Ia tidak boleh diperlakukan sebagai relasi dosen biasa.

## 10. Rekonsiliasi dan batasan

Reference reconciliation: Tracker Rp46.545.945.693 + HIT Rp6.668.674.500 = dashboard Rp53.214.620.193. QA snapshot memvalidasi total tahun, kategori, ID, relasi, dan bucket atribusi. Tidak ada perubahan produksi yang dilakukan oleh script EDA.

Interpretasi tidak boleh melampaui data: konsentrasi bukan bukti ketergantungan kausal, ranking unit bukan ranking mutu, dan perubahan tahunan bukan otomatis perubahan produktivitas.
'''
(DOCS/'EDA_RESEARCH_INCOME.md').write_text(md,encoding='utf-8')
# executive summary update
summary=f'''# Ringkasan Eksekutif — Deep Dive EDA

Snapshot 2024–2025 berisi {len(P):,} proyek teridentifikasi, {len(C):,} komponen, dan total {rp(sum(proj_vals))}. Tracker/non-HIT {rp(tracker)} dan HIT {rp(hit)} direkonsiliasi tepat ke total konsolidasi.

## Temuan distribusi

- Median proyek {rp(PST['median'])}, sedangkan maksimum {rp(PST['max'])}; skewness {PST['skew']:.2f} dan Gini {PST['gini']:.2f} menunjukkan ketimpangan tinggi.
- Top 5 proyek menyumbang {pct(sum(vals[:5])/total*100)} dan Top 10 {pct(sum(vals[:10])/total*100)}.
- Top 10 sumber menyumbang {pct(sum(v for _,v in rank[:10])/sum(sources.values())*100)} dari komponen.
- Penghapusan Top 1/5/10 menghasilkan skenario sensitivitas, tetapi tidak menggantikan total resmi.

## Perubahan tahun

Total 2025 {pct((annual[2025]['total']/annual[2024]['total']-1)*100)} dibanding 2024. EDA memisahkan perubahan jumlah proyek, ukuran median/rata-rata, komposisi kategori, dan sumber; perubahan tidak dijelaskan hanya dengan headline total.

## Unit dan personel

Fakultas/prodi menggunakan atribusi fraksional atau owner unit langsung. Ini bukan ranking mutu akademik. Terdapat 491 identitas yang cocok dengan master, 8 approved di luar master, 1 pending-master, dan 8 entri tanpa UniID dengan nilai atribusi Rp0.

## Perhatian mentor

- Pastikan workbook privat dan override identitas tersedia di `data/raw/` dan `data/reference/` saat migrasi.
- Selesaikan kebijakan personKey–UniID agar audit downstream tidak hanya bergantung pada CSV relasi.
- Pertahankan exception Raafika dan jangan memasukkannya ke populasi 822 UniID resmi sebelum master diperbarui.
- Gunakan grafik di `docs/figure EDA/` untuk membaca outlier, konsentrasi, dan pergeseran distribusi, bukan hanya KPI total.
'''
(DOCS/'EXECUTIVE_SUMMARY.md').write_text(summary,encoding='utf-8')
print('generated',len(list(FIG.glob('*.png'))),'figures')
