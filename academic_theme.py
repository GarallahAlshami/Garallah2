"""Arabic presentation for the academic early-warning dashboard."""
from html import escape
import numpy as np
import pandas as pd
import streamlit as st

CREDIT = "تم تصميم وتطوير هذا النظام بواسطة المبرمج جارالله ابن ياسر الشامي والمبرمج علي منير عبدالمغني"
LOGO = "data:image/webp;base64,UklGRkgFAABXRUJQVlA4IDwFAAAwHQCdASonAC0APhUGgkEhBjsyBABRLQATplCPJfUPwY9gSm/0D7nfuRxmJvOqH8x9uXaa8UDcK/rxvh/7Fdaf6IHSzftx6Jtyl+ivs++1XrjoAfxf67/UPyY/mf7Lajr+jfjr+UXHHVL/wH5Aepx8r/vv5OfzfzApTP8g/yX4xe5/eDUAP5V/PP7h+Rn+V+kP+Q/2H4zeqz8u/vf+q/wH7Xf177A/47/N/75+Vv94//f05evH9r/Yl/VUTmdWfYedxBzHabv21fvV1Ldx8z332n5ldfjvHoKJuvCskC8hOsRdearg3HNfy5RO/7RcHgbAAAD+//6YB/DSN2fCMu8QdsORcKvVNjrOMDi1Cobl1X5CSshL4oFLQe8VdRpo46Yf5hhjAgVA/F/BR2inpD/AizszAWEuQT/xwOY3SK0dGw6vqqHG6+DNEqfXtg+hThohgaDagxskWs6CtEl2mtMr4CCY1f8cAfrd/PDDff5wnfvsgL7iM6pO7wab3uVPttj/Bg7+xqMtmQq///HIwZpqYEB6f6jzy1RHD2+HjKf/Jt3VLph/k0+QgcBo8sDf55Wy6lDtdfmAcl7NwjJ7wfj7a9HNCMaR93r1tEjGlqfWabIFBLep2tvTxq7PPn3Ika6ae1l1knf1lgUEYd0r2z6c1d+Bg09NkoLWAGIajMGXvEHiP9/MhthrjbtELtylVa0gXU16EnSahkU91X2Fvo1aX4PX+b51h5la6HVmMSUHcAANy9wxykYkvopNleCIRcUb8fpzG5qZmacZsVdoTxnzrR18XxB0Jk/9Z66Uetog/f9d755qwFlxYrQ/80VmVhvs0WQrSuqr8RriGprTRWqDUVLY3OgFx+f/ufp2cYZfAs2n3yYgDshH10xPqRDuouBQkjRdhZf9nInZtPZLqYV+hXY5e7MMPviMggFnYDPE8QcHFElvX/GUEY03gXRV5Pfo6woGvp+aHN2VlSL07GollcgNckFLftqbENKu7H8VM6LC+jpxA3l5QWJobkbLj93giuEtToD/008yRND6kWUVf5nA2Jj1DtLay//LTK7XdU1uI7QpXLSGS5c21lsXVxTVkquOsg0onYHcilRvxQ3nK/UtF7FDr5AnwvpnSGFuMXvpGI/lyb6nT253r5HJl1j7gRkBF5wK/pzxeuqlBquh5qini2nCo/L2D911UZ9BAQmcmVe1+FwuneCRAGdsuQl/MaaMCddhPJvZcz/7duJQOYLHHe7GT9T25wKSiMzzh/9FHZ0Z5n/EWoRmU74U64fzJT6XQRYTx+ONnmCw0rAQ7c+OkQF//zs+PlkdGPe5bO1P9pfA3An5wx5wKRzFbLJ7wvXBbrN3ZljTg/zGAJBULdDorT1HnnC3GDmeEl4fUlSHrIXhQVJb2uG1S5khBphcGKU3GtSl4r/ztTxotoEFRtl7v5ELhVCrAvF8sGJTMqdJZxoa2fD2S+ivgEmDH2JUCpUBLT1Zkc/XNwkDZBIyYB7wn7MIGwdhf6RMWkhegWV7w3TCTm+NBhpXH8YqviRJrFFZ58FeOJotkS5GAX8iWkdjjtflyOdk6Zb/BWli5dzm03jxrQGxmHrpQg7dw+z1r00L0TrWeYb//qezgVEJ8NKeI2//yHADcv1nCofVLETXx/2wPwLlk6xnPcEv+u1/g7ZmWwDtkBF/xWjlKL3aXOXD1g+OR4BcdCFpjzjV0SKAjWZPemMxCiF9m9fysYD+iViEjjqbbh4WV6Lx9UX4QNTL96czzWSK0mGWl3tl4q+27DSAOw639AAAAA=="
CSS = """
<style>
[data-testid="stAppViewContainer"],.stApp{background:#edf1f5;color:#152e47}
[data-testid="stMain"]{direction:rtl;text-align:right}
[data-testid="stMainBlockContainer"],.block-container{max-width:1580px;padding:2.5rem 1.2rem 1rem}
[data-testid="stHeader"]{background:transparent;height:2.3rem}
[data-testid="stSidebar"]{background:linear-gradient(155deg,#03162b,#092943 92%,#a58446 98%,#081f33);color:white;border-inline-end:1px solid #887342}
[data-testid="stSidebar"] *{color:white}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked){background:linear-gradient(105deg,#c89c40,#ffe8a0,#c89a36);border-radius:8px;color:#14233a}
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) *{color:#162637}
[data-testid="stSidebar"] [role=radiogroup] label{padding:7px 10px;direction:rtl}
[data-testid="stSidebar"] [data-testid="stSidebarUserContent"]{direction:rtl}
@media(min-width:850px){[data-testid="stAppViewContainer"]{flex-direction:row-reverse}[data-testid="stSidebar"]{left:auto;right:0}}
.stApp:has(.ref-board),[data-testid="stAppViewContainer"]:has(.ref-board){background:radial-gradient(at top right,#10334c,#031629 65%);color:white}
.ref-head,.ref-board{font-family:Tahoma,"Segoe UI",sans-serif;color:#f2f6fa;direction:rtl}
.ref-head{display:flex;align-items:center;gap:20px;background:linear-gradient(123deg,transparent 24%,#d0aa51 24.2%,#e9cd81 25.4%,transparent 25.6%),linear-gradient(110deg,#17344c,#051a31 60%);border:1px solid #887347;border-radius:12px;padding:12px 20px}
.ref-head img{width:44px}.ref-head strong,.ref-head small{display:block}.ref-head small{font:12px/1.5 system-ui}.ref-head .name{border-inline-start:1px solid #b79951;padding-inline-start:20px;font-size:clamp(15px,2vw,25px)}
.ref-board h2,.ref-board h3{color:white;margin:0;font-family:inherit}.ref-board h2{font-size:21px;padding:0 0 12px}.ref-board h3{font-size:16px;border-bottom:1px solid #294051;padding:0 0 8px;margin:0 0 10px}
.ref-stats{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:12px}
.ref-stat{position:relative;overflow:hidden;background:radial-gradient(ellipse at 6% 125%,var(--accent),transparent 37%),linear-gradient(145deg,var(--deep),#081b30);border:1px solid var(--accent);border-radius:12px;padding:13px 14px;display:flex;align-items:center;gap:13px}.ref-stat b{display:block;color:white;font:700 clamp(23px,2.4vw,38px)/1.3 system-ui}.ref-stat small{color:#fff;display:block;font-size:12px}.ref-stat i{font:700 19px/37px system-ui;text-align:center;background:var(--accent);border-radius:50%;width:37px;height:37px;color:white}
.ref-grid{display:grid;grid-template-columns:minmax(0,1.65fr) minmax(0,1fr);gap:12px}
.ref-panel{min-width:0;border:1px solid #867447;border-radius:12px;padding:12px;background:linear-gradient(135deg,#0d263b,#05192a);overflow:auto}
.ref-line{width:100%;height:auto;max-height:190px}.ref-ringwrap{display:flex;align-items:center;justify-content:space-evenly;gap:12px;min-height:155px}.ref-ring{width:125px;height:125px;border-radius:50%;display:grid;place-items:center;flex-shrink:0}.ref-ring b{display:grid;place-content:center;text-align:center;width:91px;height:91px;border-radius:50%;background:#071d30;font-size:20px}.ref-ring small{font-size:12px}.ref-key{font-size:12px;line-height:2.1}.ref-key i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-inline-end:5px}
.ref-board table{width:100%;border-collapse:collapse;text-align:right;font-size:13px;color:white}.ref-board th,.ref-board td{padding:6px;border:0;border-bottom:1px solid #264256;white-space:nowrap}.ref-board th{color:#e7d7aa}.ref-badge{padding:2px 9px;color:white;border-radius:4px}.ref-alert{margin:6px 0;background:#142f45;border-radius:5px;border-inline-start:4px solid var(--accent);padding:7px 10px;font-size:14px}
.ref-credit{font-size:12px;color:#78899b;text-align:center;padding:12px 0;direction:rtl}
@media(max-width:800px){.ref-grid{grid-template-columns:1fr}.ref-stats{grid-template-columns:repeat(2,1fr)}.ref-head{gap:8px;padding:10px}.ref-head .name{padding-inline-start:8px}.ref-stat{gap:8px;padding:9px}.ref-head img{width:30px}.ref-head small{font-size:10px}.ref-ringwrap{min-height:125px}}
</style>"""

def header():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(f'<div class="ref-head"><img src="{LOGO}" alt=""><div><strong>جامعة صنعاء</strong><small>Sana’a University</small></div><div class="name"><strong>نظام الإنذار المبكر للتعثر الأكاديمي</strong><small>Early Warning System for Academic Risk</small></div></div>',unsafe_allow_html=True)

def line_chart(data):
    # Each point is the observed mean GPA within one attendance band.
    bands = pd.cut(data.attendance_rate,[0,59.99,69.99,79.99,89.99,100],include_lowest=True)
    values = data.groupby(bands,observed=False).gpa_sem1.mean()
    xs=np.linspace(60,560,5)
    points=[(x,135-25*float(y),float(y)) for x,y in zip(xs,values) if pd.notna(y)]
    grid=''.join(f'<path d="M50 {135-25*i} H575" stroke="#294154"/><text x="28" y="{138-25*i}" fill="#bacad7">{i}</text>' for i in range(5))
    labels=''.join(f'<text x="{x}" y="157" text-anchor="middle" fill="#c7d5df">{label}</text>' for x,label in zip(xs,['&lt;60%','60–69%','70–79%','80–89%','90–100%']))
    coords=' '.join(f'{x},{y}' for x,y,v in points)
    dots=''.join(f'<circle cx="{x}" cy="{y}" r="4" fill="#fff0be"><title>{v:.2f}/4</title></circle>' for x,y,v in points)
    return f'<svg class="ref-line" dir="ltr" viewBox="0 0 610 166" role="img" aria-label="متوسط المعدل حسب نسبة الحضور"><defs><linearGradient id="fill" x2="0" y2="1"><stop stop-color="#d5ae50" stop-opacity=".48"/><stop offset="1" stop-color="#d5ae50" stop-opacity="0"/></linearGradient></defs>{grid}<polygon points="60,135 {coords} 560,135" fill="url(#fill)"/><polyline points="{coords}" fill="none" stroke="#edc868" stroke-width="3"/>{dots}{labels}</svg>'

def board(s):
    total=len(s)
    high=int((s.risk_probability>=.7).sum())
    medium=int(((s.risk_probability>=.4)&(s.risk_probability<.7)).sum())
    low=total-high-medium
    levels=[('حالة مستقرة',low,'#21af68','#143e32','✓'),('إنذار متوسط',medium,'#e69d29','#49351b','!'),('في خطر مرتفع',high,'#d94853','#49222e','⚠')]
    cards=''
    for title,count,color,dark,icon in [('إجمالي الطلاب',total,'#367bc4','#102f53','●')]+levels:
        hint='طالب مسجّل' if count==total and title=='إجمالي الطلاب' else f'{count/max(1,total):.1%}'
        cards+=f'<div class="ref-stat" style="--accent:{color};--deep:{dark}"><i>{icon}</i><div>{title}<b>{count:,}</b><small>{hint}</small></div></div>'
    green=100*low/max(1,total)
    gold=green+100*medium/max(1,total)
    legend=''.join(f'<div><i style="background:{color}"></i>{title} ({cnt/max(1,total):.1%})</div>' for title,cnt,color,_,_ in levels)
    rows=''
    for r in s.nlargest(5,'risk_probability').itertuples():
        risk=str(r.risk_level)
        color={'مرتفع':'#a62936','متوسط':'#986113','منخفض':'#167849'}[risk]
        rows+=f'<tr><td>{escape(str(r.student_id))}</td><td>{r.gpa_sem1:.2f}</td><td>{r.attendance_rate:.0f}%</td><td>{r.risk_percent:.1f}%</td><td><span class="ref-badge" style="background:{color}">{risk}</span></td></tr>'
    alerts=''.join(f'<div class="ref-alert" style="--accent:{c}">{n:,} {title}</div>' for n,title,c in [(high,'طالبًا في خطر مرتفع','#d94853'),(int((s.attendance_rate<75).sum()),'طالبًا يقل حضورهم عن ٧٥٪','#eca533'),(int((s.gpa_sem1<2).sum()),'طالبًا بمعدل أقل من ٢','#daa540'),(low,'طالبًا في حالة مستقرة','#21af68')])
    html=f"""<div class="ref-board"><h2>لوحة التحكم الرئيسية</h2><div class="ref-stats">{cards}</div><div class="ref-grid">
<article class="ref-panel"><h3>الأداء الأكاديمي حسب نسبة الحضور</h3>{line_chart(s)}</article>
<article class="ref-panel"><h3>توزيع مستويات التعثر</h3><div class="ref-ringwrap"><div class="ref-ring" style="background:conic-gradient(#21af68 0 {green}%,#e69d29 {green}% {gold}%,#d94853 {gold}% 100%)"><b>{total:,}<small>طالب</small></b></div><div class="ref-key">{legend}</div></div></article>
<article class="ref-panel"><h3>الطلاب الأكثر عرضة للتعثر</h3><table><thead><tr><th>الرقم الجامعي</th><th>المعدل</th><th>الحضور</th><th>احتمال التعثر</th><th>المستوى</th></tr></thead><tbody>{rows}</tbody></table></article>
<article class="ref-panel"><h3>تنبيهات المتابعة</h3>{alerts}</article></div></div>"""
    st.markdown(html,unsafe_allow_html=True)
