import numpy as np
import pandas as pd
import streamlit as st
from academic_theme import CREDIT, board, header
import matplotlib.pyplot as plt
import shap
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix, roc_curve
from xgboost import XGBClassifier

st.set_page_config(page_title='نظام الإنذار المبكر للتسرب الدراسي', page_icon='🎓', layout='wide')

FEATURES = ['gpa_sem1','attendance_rate','academic_warnings','lms_activity','failed_courses','credits_completed','age','commute_minutes','financial_stress']
LABELS = {'gpa_sem1':'المعدل','attendance_rate':'الحضور','academic_warnings':'الإنذارات الأكاديمية','lms_activity':'نشاط منصة التعلم','failed_courses':'المقررات المتعثرة','credits_completed':'الساعات المجتازة','age':'العمر','commute_minutes':'زمن التنقل','financial_stress':'الضغط المالي'}

@st.cache_data
def make_data(n=4000, seed=42):
    rng = np.random.default_rng(seed)
    d = pd.DataFrame({
        'student_id':[f'ST-{i:04d}' for i in range(1,n+1)],
        'gpa_sem1':np.clip(rng.normal(2.65,.65,n),.5,4),
        'attendance_rate':np.clip(rng.normal(78,14,n),25,100),
        'academic_warnings':np.clip(rng.poisson(.8,n),0,5),
        'lms_activity':np.clip(rng.normal(62,22,n),0,100),
        'failed_courses':np.clip(rng.poisson(.7,n),0,6),
        'credits_completed':np.clip(rng.normal(27,9,n),6,48),
        'age':np.clip(np.round(rng.normal(21.5,2.2,n)),18,35).astype(int),
        'commute_minutes':np.clip(np.round(rng.normal(38,22,n)),0,150).astype(int),
        'financial_stress':rng.integers(0,4,n)
    })
    z = (1.8 - 1.65*(d.gpa_sem1-2.5) - .035*(d.attendance_rate-70)
         - .018*(d.lms_activity-50) + .48*d.academic_warnings
         + .42*d.failed_courses - .045*(d.credits_completed-24)
         + .25*d.financial_stress + .004*d.commute_minutes)
    p = 1/(1+np.exp(-z))
    d['dropout_risk'] = rng.binomial(1,p)
    return d

@st.cache_resource
def train_models():
    d = make_data()
    X, y = d[FEATURES], d['dropout_risk']
    X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=.20,random_state=42,stratify=y)
    def prep():
        return ColumnTransformer([('num',Pipeline([('imputer',SimpleImputer(strategy='median')),('scaler',StandardScaler())]),FEATURES)])
    lr = Pipeline([('prep',prep()),('model',LogisticRegression(max_iter=2000,class_weight='balanced'))])
    xgb = Pipeline([('prep',prep()),('model',XGBClassifier(n_estimators=250,max_depth=4,learning_rate=.05,subsample=.85,colsample_bytree=.85,eval_metric='logloss',random_state=42))])
    lr.fit(X_train,y_train)
    xgb.fit(X_train,y_train)
    def evaluate(model):
        pred = model.predict(X_test)
        prob = model.predict_proba(X_test)[:,1]
        fpr,tpr,_ = roc_curve(y_test,prob)
        return {'Accuracy':accuracy_score(y_test,pred),'Precision':precision_score(y_test,pred,zero_division=0),'Recall':recall_score(y_test,pred,zero_division=0),'F1':f1_score(y_test,pred,zero_division=0),'AUC-ROC':roc_auc_score(y_test,prob),'CM':confusion_matrix(y_test,pred),'fpr':fpr,'tpr':tpr}
    return d, lr, xgb, {'Logistic Regression':evaluate(lr),'XGBoost':evaluate(xgb)}

df, lr, xgb, metrics = train_models()

def scored(data):
    out = data.copy()
    p = xgb.predict_proba(data[FEATURES])[:,1]
    out['risk_probability'] = p
    out['risk_percent'] = np.round(p*100,1)
    out['risk_level'] = pd.cut(p,[0,.4,.7,1],labels=['منخفض','متوسط','مرتفع'],include_lowest=True)
    return out

def student_table(view):
    columns = {'student_id':'الرقم الجامعي','gpa_sem1':'المعدل','attendance_rate':'الحضور ٪','risk_percent':'احتمال التعثر ٪','risk_level':'مستوى التعثر'}
    rows = st.session_state.get('table_rows',25)
    page_count = max(1,(len(view)+rows-1)//rows)
    current = st.number_input('صفحة النتائج',min_value=1,max_value=page_count,step=1,value=1)
    table = view.sort_values('risk_probability',ascending=False).iloc[(current-1)*rows:current*rows]
    st.dataframe(table[list(columns)].rename(columns=columns),use_container_width=True,hide_index=True)

header()
st.sidebar.title('جامعة صنعاء')
page = st.sidebar.radio('القائمة',['لوحة التحكم','إدارة الطلاب','تقييم طالب','تحليل الدفعة','التنبيهات والإشعارات','التقارير والإحصاءات','تفسير SHAP','تقييم النماذج','الإعدادات','حول النظام'])
st.sidebar.info('البيانات صناعية Demo. لا تستخدم النتائج لاتخاذ قرارات فعلية بحق الطلاب.')

if page == 'لوحة التحكم':
    board(scored(df))

elif page == 'إدارة الطلاب':
    st.title('إدارة الطلاب')
    search = st.text_input('بحث بالرقم الجامعي')
    level = st.selectbox('مستوى التعثر',['الكل','مرتفع','متوسط','منخفض'])
    view = scored(df)
    if search:
        view = view[view.student_id.str.contains(search.strip(),case=False,regex=False)]
    if level != 'الكل':
        view = view[view.risk_level == level]
    st.caption(f'{len(view):,} سجل مطابق')
    student_table(view)

elif page == 'التنبيهات والإشعارات':
    st.title('التنبيهات والإشعارات')
    condition = st.radio('نوع التنبيه',['خطر مرتفع','حضور أقل من ٧٥٪','معدل أقل من ٢'],horizontal=True)
    view = scored(df)
    mask = {'خطر مرتفع':view.risk_probability>=.7,'حضور أقل من ٧٥٪':view.attendance_rate<75,'معدل أقل من ٢':view.gpa_sem1<2}[condition]
    st.caption(f'عدد الحالات المطابقة {int(mask.sum()):,}')
    student_table(view[mask])

elif page == 'التقارير والإحصاءات':
    st.title('التقارير والإحصاءات')
    view = scored(df)
    levels = st.multiselect('مستويات التعثر',['منخفض','متوسط','مرتفع'],default=['منخفض','متوسط','مرتفع'])
    view = view[view.risk_level.isin(levels)]
    st.metric('عدد الطلاب في التقرير',f'{len(view):,}')
    student_table(view)
    st.download_button('تصدير التقرير بصيغة CSV',view.to_csv(index=False).encode('utf-8-sig'),'academic-risk-report.csv','text/csv')

elif page == 'الإعدادات':
    st.title('إعدادات العرض')
    st.selectbox('عدد السجلات الظاهرة في جداول المتابعة',[10,25,50,100],key='rows_choice',index=[10,25,50,100].index(st.session_state.get('table_rows',25)))
    if st.button('حفظ الإعدادات'):
        st.session_state.table_rows=st.session_state.rows_choice
        st.success('حُفظت إعدادات العرض لهذه الجلسة.')

elif page == 'تقييم طالب':
    st.title('🔎 تقييم طالب بشكل فردي')
    sid = st.selectbox('رقم الطالب',df.student_id.tolist())
    row = df[df.student_id==sid].iloc[0]
    X = pd.DataFrame([{f:row[f] for f in FEATURES}])
    p = float(xgb.predict_proba(X)[0,1])
    level = 'مرتفع' if p>=.7 else ('متوسط' if p>=.4 else 'منخفض')
    a,b,c = st.columns(3)
    a.metric('الطالب',sid); b.metric('احتمالية التسرب',f'{p*100:.1f}%'); c.metric('مستوى الخطر',level)
    if p>=.7: st.error('توصية: تدخل أكاديمي عاجل ومراجعة أسباب التعثر.')
    elif p>=.4: st.warning('توصية: متابعة قريبة وخطة دعم وقائية.')
    else: st.success('توصية: متابعة دورية؛ لا توجد إشارة خطر مرتفعة حاليًا.')
    st.dataframe(pd.DataFrame({'المؤشر':[LABELS[f] for f in FEATURES],'القيمة':[row[f] for f in FEATURES]}),use_container_width=True,hide_index=True)

elif page == 'تحليل الدفعة':
    st.title('📊 تحليل دفعة كاملة')
    up = st.file_uploader('ارفع CSV بنفس أسماء الحقول',type='csv')
    work = pd.read_csv(up) if up else df.copy()
    missing = [f for f in FEATURES if f not in work.columns]
    if missing:
        st.error('حقول ناقصة: '+', '.join(missing))
    else:
        s = scored(work)
        selected = st.multiselect('مستويات الخطر',['منخفض','متوسط','مرتفع'],default=['منخفض','متوسط','مرتفع'])
        view = s[s.risk_level.astype(str).isin(selected)].sort_values('risk_probability',ascending=False)
        st.dataframe(view,use_container_width=True,hide_index=True)
        st.download_button('⬇️ تصدير CSV',view.to_csv(index=False).encode('utf-8-sig'),'early_warning_results.csv','text/csv')

elif page == 'تفسير SHAP':
    st.title('🧠 تفسير التنبؤ باستخدام SHAP')
    sid = st.selectbox('رقم الطالب',df.student_id.tolist(),key='shap_student')
    row = df[df.student_id==sid].iloc[0]
    X = pd.DataFrame([{f:row[f] for f in FEATURES}])
    p = float(xgb.predict_proba(X)[0,1])
    st.metric('احتمالية التسرب',f'{p*100:.1f}%')
    prep = xgb.named_steps['prep']
    estimator = xgb.named_steps['model']
    transformed = prep.transform(X)
    values = shap.TreeExplainer(estimator).shap_values(transformed)
    values = values[1] if isinstance(values,list) else values
    vals = np.asarray(values)[0]
    imp = pd.DataFrame({'المتغير':[LABELS[f] for f in FEATURES],'SHAP':vals}).sort_values('SHAP')
    st.caption('الموجب يرفع الخطر، والسالب يخفضه.')
    st.bar_chart(imp.set_index('المتغير')['SHAP'])
    st.dataframe(imp.reindex(imp.SHAP.abs().sort_values(ascending=False).index).head(5),use_container_width=True,hide_index=True)

elif page == 'تقييم النماذج':
    st.title('🧪 تقييم ومقارنة النماذج')
    table = pd.DataFrame([{'النموذج':name,**{k:v for k,v in m.items() if k in ['Accuracy','Precision','Recall','F1','AUC-ROC']}} for name,m in metrics.items()]).set_index('النموذج')
    st.dataframe(table.style.format('{:.4f}'),use_container_width=True)
    st.bar_chart(table)
    fig, ax = plt.subplots(figsize=(8,5))
    for name,m in metrics.items():
        ax.plot(m['fpr'],m['tpr'],label=f"{name} AUC={m['AUC-ROC']:.3f}")
    ax.plot([0,1],[0,1],'--',label='Random')
    ax.set_xlabel('False Positive Rate'); ax.set_ylabel('True Positive Rate'); ax.set_title('ROC Curve'); ax.legend(); ax.grid(alpha=.2)
    st.pyplot(fig)
    st.info('النتائج الحالية ناتجة عن Dataset صناعية للمحاكاة، وليست بيانات جامعة فعلية.')

else:
    st.title('حول النظام')
    st.markdown('### نظام إنذار مبكر ذكي للحد من تسرب الطالب\n\nالنظام يتنبأ باحتمال الخطر، يقارن نموذجين، ويستخدم SHAP لتفسير العوامل المؤثرة. البيانات الحالية صناعية لأغراض العرض الأكاديمي.')


st.markdown(f'<footer class="ref-credit">{CREDIT}</footer>',unsafe_allow_html=True)
