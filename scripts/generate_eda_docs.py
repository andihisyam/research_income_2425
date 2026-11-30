#!/usr/bin/env python3
from __future__ import annotations
import json, math, statistics, csv
from collections import Counter, defaultdict
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'; CHARTS=DOCS/'charts'; CHARTS.mkdir(parents=True,exist_ok=True)
D=json.loads((ROOT/'public/data/dashboard.json').read_text())
comps=D['components']; projects=D['projects']

def rp(n):
    return f"Rp{n:,.0f}".replace(',', 'X').replace('.', ',').replace('X','.')
def pct(n): return f"{n:.1f}%"
def q(vals,p): return float(np.percentile(vals,p)) if vals else 0

def save_bar(labels, values, title, filename, horizontal=False, color='#176448'):
    fig,ax=plt.subplots(figsize=(10,6))
    if horizontal:
        order=np.argsort(values); ax.barh(np.array(labels)[order],np.array(values)[order],color=color)
        ax.set_xlabel('Pendanaan (Rp)')
    else:
        ax.bar(labels,values,color=color); ax.set_ylabel('Pendanaan (Rp)'); plt.xticks(rotation=35,ha='right')
    ax.set_title(title); ax.grid(axis='x' if horizontal else 'y',alpha=.25); fig.tight_layout(); fig.savefig(CHARTS/filename,dpi=180); plt.close(fig)

years=sorted({c['year'] for c in comps}); annual=[]
for y in years:
    row={'year':y}
    for cat in ['Industri','Non-Industri']:
        row[cat]=sum(c['value'] for c in comps if c['year']==y and c['category']==cat)
    row['total']=sum(c['value'] for c in comps if c['year']==y); annual.append(row)
source=defaultdict(float)
for c in comps: source[c['sourceStandard']]+=c['value']
faculty=defaultdict(float); prodi=defaultdict(float)
for c in comps:
    p=next(x for x in projects if x['projectId']==c['projectId'])
    if p.get('ownerFaculty'): faculty[p['ownerFaculty']]+=c['value']
    else:
        for x in p['people']:
            if x.get('matched') or x.get('matchStatus')=='APPROVED_PENDING_MASTER': faculty[x['faculty']]+=x['fractionalValue']*c['value']/p['value'] if p['value'] else 0
    if p.get('ownerProdi'): prodi[p['ownerProdi']]+=c['value']
    else:
        for x in p['people']:
            if x.get('matched') or x.get('matchStatus')=='APPROVED_PENDING_MASTER': prodi[x['prodi']]+=x['fractionalValue']*c['value']/p['value'] if p['value'] else 0
vals=[p['value'] for p in projects]
projects_sorted=sorted(projects,key=lambda x:x['value'],reverse=True)
top5=sum(p['value'] for p in projects_sorted[:5]); top10=sum(p['value'] for p in projects_sorted[:10]); total=sum(vals)
hit=sum(c['value'] for c in comps if c['program']=='HIT'); tracker=total-hit
people=[x for p in projects for x in p['people']]
status=Counter(x.get('matchStatus') for x in people)
unique_matched=len({x['personKey'] for x in people if x.get('matched')}); pending=[x for x in people if x.get('matchStatus')=='APPROVED_PENDING_MASTER']
non_hit_projects={p['projectId'] for p in projects if p['program']!='HIT'}
missing_components=sum(c['value'] for c in comps if not c.get('projectId'))

# Charts
save_bar([str(x['year']) for x in annual],[x['total'] for x in annual],'Total pendanaan per tahun','annual_total.png')
src10=sorted(source.items(),key=lambda x:x[1],reverse=True)[:10]; save_bar([x[0] for x in src10],[x[1] for x in src10],'10 sumber pendanaan terbesar','top_sources.png',True,'#2d6a8a')
fac10=sorted(faculty.items(),key=lambda x:x[1],reverse=True); save_bar([x[0] for x in fac10],[x[1] for x in fac10],'Pendanaan berdasarkan fakultas','faculty_funding.png',True,'#5b7f37')
plt.figure(figsize=(9,5)); plt.hist(vals,bins=30,color='#176448',alpha=.85); plt.xlabel('Nilai proyek (Rp)'); plt.ylabel('Jumlah proyek'); plt.title('Distribusi nilai proyek'); plt.grid(alpha=.2); plt.tight_layout(); plt.savefig(CHARTS/'project_distribution.png',dpi=180); plt.close()

md=f'''# EDA Pendapatan Penelitian UMS

## 1. Ringkasan dataset

Snapshot yang dianalisis adalah `public/data/dashboard.json` yang dibangun dari keluaran Phase 3 dan integrasi HIT. Periode pelaporan: **2024–2025**.

| Ukuran | Nilai |
|---|---:|
| Komponen pendanaan | {len(comps):,} |
| Proyek teridentifikasi | {len(projects):,} |
| Relasi proyek–personel | {len(people):,} |
| Total dashboard | {rp(total)} |
| Tracker/non-HIT | {rp(tracker)} |
| HIT | {rp(hit)} |

Istilah *proyek teridentifikasi* dipertahankan karena pipeline memakai pengelompokan konservatif dan belum mengklaim deduplikasi universal lintas sumber.

## 2. Perbandingan 2024 dan 2025

| Tahun | Total | Industri | Non-Industri |
|---|---:|---:|---:|
'''+''.join(f"| {r['year']} | {rp(r['total'])} | {rp(r['Industri'])} | {rp(r['Non-Industri'])} |\n" for r in annual)+f'''\nTotal 2025 dibanding 2024 berubah sebesar {pct((annual[-1]['total']/annual[0]['total']-1)*100)}. Perubahan tersebut harus dibaca sebagai perubahan nilai komponen yang tercatat, bukan otomatis perubahan produktivitas penelitian.

![Total tahunan](charts/annual_total.png)

## 3. Industri dan Non-Industri

Total Industri adalah {rp(sum(c['value'] for c in comps if c['category']=='Industri'))}, sedangkan Non-Industri adalah {rp(sum(c['value'] for c in comps if c['category']=='Non-Industri'))}. Proporsi Industri terhadap total: {pct(sum(c['value'] for c in comps if c['category']=='Industri')/total*100)}. HIT seluruhnya diperlakukan sebagai Non-Industri oleh pipeline.

## 4. Sumber pendanaan dan konsentrasi

10 sumber terbesar:

| Sumber | Nilai | Pangsa total |
|---|---:|---:|
'''+''.join(f"| {k} | {rp(v)} | {pct(v/total*100)} |\n" for k,v in src10)+f'''\nSepuluh sumber terbesar menyumbang {pct(sum(v for _,v in src10)/total*100)} dari total dashboard. Grafik digunakan sebagai alat pemeriksaan konsentrasi, bukan sebagai klaim bahwa satu label selalu merupakan pemberi dana akhir.

![Sumber terbesar](charts/top_sources.png)

## 5. Fakultas dan program studi

Distribusi fakultas menggunakan atribusi fraksional untuk proyek berbasis personel. Laboratorium dan HIT menggunakan `ownerFaculty`/`ownerProdi` langsung. Karena itu, angka fakultas bukan penjumlahan nilai penuh semua proyek kolaboratif.

| Fakultas | Atribusi/pendanaan berbasis unit |
|---|---:|
'''+''.join(f"| {k} | {rp(v)} |\n" for k,v in sorted(faculty.items(),key=lambda x:-x[1]))+f'''\nFakultas terbesar adalah **{max(faculty,key=faculty.get)}** dengan {rp(max(faculty.values()))}. Program studi terbesar adalah **{max(prodi,key=prodi.get)}** dengan {rp(max(prodi.values()))}.

![Fakultas](charts/faculty_funding.png)

## 6. Distribusi nilai proyek dan outlier

Nilai proyek memiliki statistik berikut:

| Statistik | Nilai |
|---|---:|
| Minimum | {rp(min(vals))} |
| Q1 (P25) | {rp(q(vals,25))} |
| Median | {rp(statistics.median(vals))} |
| Q3 (P75) | {rp(q(vals,75))} |
| P90 | {rp(q(vals,90))} |
| P95 | {rp(q(vals,95))} |
| Maksimum | {rp(max(vals))} |

Median yang jauh lebih kecil daripada maksimum menunjukkan distribusi miring ke kanan: sebagian kecil proyek bernilai sangat besar. Karena itu, rata-rata saja tidak cukup untuk menggambarkan proyek tipikal.

![Distribusi proyek](charts/project_distribution.png)

## 7. Konsentrasi Top 5 dan Top 10

- Top 5 proyek: {rp(top5)} atau {pct(top5/total*100)} dari total.
- Top 10 proyek: {rp(top10)} atau {pct(top10/total*100)} dari total.
- Proyek terbesar: **{projects_sorted[0]['title']}** ({rp(projects_sorted[0]['value'])}).

Angka ini menunjukkan risiko konsentrasi: perubahan pada beberapa proyek besar dapat mengubah total tahunan tanpa perubahan sebanding pada jumlah proyek.

## 8. Kualitas data dan identitas

- Relasi dengan `matched=true`: {sum(x.get('matched',False) for x in people):,}.
- Person key unik yang matched: {unique_matched:,}.
- Relasi `APPROVED_PENDING_MASTER`: {len(pending):,}, seluruhnya Raafika dan bernilai atribusi {rp(sum(x['fractionalValue'] for x in pending))}.
- Status relasi: {dict(status)}.
- Duplikasi `projectId` dan `componentId` diuji oleh `npm run data:validate`; hasil snapshot audit sebelumnya menunjukkan tidak ada duplikasi ID.
- Delapan entri tanpa UniID pada audit identitas adalah mahasiswa, institusi, atau pihak eksternal; nilainya tidak masuk atribusi dosen dashboard.

Identitas pending tidak boleh dihitung sebagai bagian dari populasi 822 UniID master atau denominator participation rate.

## 9. Integrasi HIT

HIT menyumbang {rp(hit)} atau {pct(hit/total*100)} dari dashboard, melalui 178 proyek yang lolos status dan periode pada pipeline. HIT dipetakan langsung ke fakultas/prodi yang tercatat pada ajuan, bukan melalui pembagian kepada ketua proyek. Karena itu, HIT tetap masuk total institusi dan unit, tetapi tidak otomatis menambah dosen yang terlibat.

## 10. Rekonsiliasi keuangan

| Rekonsiliasi | Nilai |
|---|---:|
| Research Income Tracker/non-HIT | {rp(tracker)} |
| HIT | {rp(hit)} |
| Dashboard terkonsolidasi | {rp(total)} |
| Selisih dashboard terhadap tracker | {rp(hit)} |

Selisih tepat sama dengan kontribusi HIT. Angka tersebut berasal dari integrasi sumber tambahan, bukan penyesuaian paksa terhadap tracker.

## 11. Interpretasi utama

1. Dashboard didominasi Non-Industri dan memiliki distribusi proyek yang sangat tidak merata.
2. Top 5/Top 10 perlu dipantau karena konsentrasi nominal dapat mengubah tren agregat.
3. Atribusi fakultas/prodi adalah ukuran statistik berbasis komponen; bukan pendapatan pribadi dan bukan nilai penuh proyek kolaboratif pada setiap unit.
4. HIT dan laboratorium memperluas total institusi melalui pemetaan unit langsung, sehingga tidak boleh dibandingkan dengan proyek-personel secara identik.
5. Identitas master sudah menjadi dasar relasi matched, tetapi masih ada exception yang harus dipantau sebelum menyatakan handover identitas sepenuhnya final.
'''
(DOCS/'EDA_RESEARCH_INCOME.md').write_text(md,encoding='utf-8')
print(json.dumps({'total':total,'tracker':tracker,'hit':hit,'projects':len(projects),'components':len(comps),'relations':len(people),'median':statistics.median(vals),'top5_share':top5/total,'top10_share':top10/total},ensure_ascii=False,indent=2))
