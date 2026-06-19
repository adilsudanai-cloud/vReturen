import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
import os
from datetime import datetime
from analysis import load_data, compute_statistics, build_prediction_model, clean_data, predict_return

font_names = ['Segoe UI', 'Arial', 'DejaVu Sans']
for fn in font_names:
    try:
        matplotlib.rcParams['font.family'] = fn
        matplotlib.rcParams['axes.unicode_minus'] = False
        break
    except:
        continue

st.set_page_config(page_title="استبيان العودة الطوعية", layout="wide")

DATA_PATH = r'D:\Projects\vReturen\data_raw.xlsx'
NEW_DATA_PATH = r'D:\Projects\vReturen\data_collected.xlsx'
MODEL_PATH = r'D:\Projects\vReturen\model_data.pkl'

st.title("📊 منصة تحليل العودة الطوعية")
st.markdown("---")

@st.cache_data(ttl=60)
def get_stats():
    df = load_data(DATA_PATH)
    stats = compute_statistics(df)
    return df, stats

df, stats = get_stats()

tab1, tab2, tab3 = st.tabs(["📈 تحليل البيانات", "📝 جمع البيانات", "🔮 التنبؤ"])

with tab1:
    st.header("تحليل بيانات العودة الطوعية")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("إجمالي الاستجابات", stats['total_responses'])
    with col2:
        st.metric("متوسط العمر", f"{stats['avg_age']:.1f}")
    with col3:
        st.metric("قرار نهائي (نعم)", stats['decision_yes'])
    with col4:
        st.metric("معدل الأمان", f"{stats['avg_safety']:.2f}/5")

    st.markdown("---")

    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader("توزيع النوع")
        fig1, ax1 = plt.subplots()
        ax1.bar(['ذكر', 'أنثى'], [stats['male_count'], stats['female_count']],
                color=['#3498db', '#e91e63'])
        ax1.set_ylabel('العدد')
        for i, v in enumerate([stats['male_count'], stats['female_count']]):
            ax1.text(i, v + 1, str(v), ha='center')
        st.pyplot(fig1)

        st.subheader("قرار العودة")
        fig2, ax2 = plt.subplots()
        labels = ['نعم', 'لا', 'غير متأكد']
        values = [stats['decision_yes'], stats['decision_no'], stats['decision_unsure']]
        colors = ['#2ecc71', '#e74c3c', '#f39c12']
        ax2.pie(values, labels=labels, autopct='%1.0f%%', colors=colors, startangle=90)
        ax2.axis('equal')
        st.pyplot(fig2)

    with col_b:
        st.subheader("العوامل المؤثرة في قرار العودة")
        factor_names = list(stats['factors'].keys())
        factor_means = [stats['factors'][f]['mean'] for f in factor_names]

        fig3, ax3 = plt.subplots(figsize=(10, 5))
        bars = ax3.barh(factor_names, factor_means, color='#3498db')
        ax3.set_xlabel('متوسط التأثير (1=قوي, 5=ضعيف)')
        ax3.invert_xaxis()
        for bar, v in zip(bars, factor_means):
            ax3.text(v + 0.1, bar.get_y() + bar.get_height() / 2, f'{v:.2f}', va='center')
        st.pyplot(fig3)

        st.subheader("أهم مدن العودة")
        cities_df = pd.DataFrame(list(stats['top_cities'].items()), columns=['المدينة', 'العدد'])
        st.dataframe(cities_df, width='stretch')

    st.markdown("---")
    st.subheader("جدول البيانات")
    df_display = clean_data(load_data(DATA_PATH))
    display_cols = ['age_clean', 'gender', 'marital_status', 'family_size_clean',
                    'return_city', 'has_job_binary', 'safety_level', 'final_decision']
    st.dataframe(df_display[display_cols], width='stretch')

with tab2:
    st.header("نموذج جمع البيانات")
    st.markdown("هذا النموذج يساعد في جمع بيانات أفضل وأكثر دقة.")

    with st.form("survey_form"):
        col1, col2 = st.columns(2)

        with col1:
            age = st.number_input("العمر", min_value=10, max_value=100, value=30)
            gender = st.selectbox("النوع", ["ذكر", "أنثى"])
            marital = st.selectbox("الحالة الاجتماعية", ["متزوج", "غير متزوج", "اخري"])
            family_size = st.number_input("عدد أفراد الأسرة", min_value=1, max_value=30, value=5)
            return_city = st.text_input("مدينة العودة في السودان")
            same_region = st.radio("هل تعود لنفس المنطقة الأصلية؟", ["نعم", "لا"])

        with col2:
            has_job = st.radio("هل لديك عمل في مصر؟", ["لا", "نعم"])
            job_type = st.text_input("نوع العمل (إن وجد)")
            income = st.selectbox("مستوى الدخل الشهري", [
                "أقل من 4000 جنيه",
                "4000 - 7000 جنيه",
                "أكثر من 7000 جنيه",
                "ليس لدي دخل"
            ])
            decision = st.radio("هل قرار العودة نهائي؟", ["نعم", "لا", "لا اعلم"])
            safety = st.slider("مستوى الأمان في منطقة العودة (1=آمن, 5=غير آمن)", 1, 5, 2)
            job_sudan = st.slider("توفر فرص عمل في السودان (1=متوفرة, 5=غير متوفرة)", 1, 5, 3)

        st.markdown("#### العوامل المؤثرة في قرار العودة (1=سبب قوي, 5=غير مؤثر)")

        col3, col4, col5 = st.columns(3)
        with col3:
            f_security = st.selectbox("الحملات الأمنية", [1, 2, 3, 4, 5])
            f_cost = st.selectbox("ارتفاع تكاليف المعيشة", [1, 2, 3, 4, 5])
        with col4:
            f_currency = st.selectbox("ضعف العملة السودانية", [1, 2, 3, 4, 5])
            f_nowork = st.selectbox("عدم توفر عمل في مصر", [1, 2, 3, 4, 5])
        with col5:
            f_family = st.selectbox("الاستقرار الأسري", [1, 2, 3, 4, 5])

        comments = st.text_area("ملاحظات إضافية")
        email = st.text_input("البريد الإلكتروني (اختياري)", "")

        submitted = st.form_submit_button("إرسال", width='stretch')

    if submitted:
        new_entry = {
            'timestamp': datetime.now(),
            'age': age,
            'gender': gender,
            'marital_status': marital,
            'family_size': family_size,
            'return_city': return_city,
            'same_region': same_region,
            'has_job_egypt': has_job,
            'job_type': job_type,
            'income': income,
            'factor_security': f_security,
            'factor_cost_living': f_cost,
            'factor_currency': f_currency,
            'factor_no_work': f_nowork,
            'factor_family': f_family,
            'safety_level': safety,
            'job_availability_sudan': job_sudan,
            'final_decision': decision,
            'comments': comments,
            'email': email if email else '',
        }

        new_df = pd.DataFrame([new_entry])

        if os.path.exists(NEW_DATA_PATH):
            existing = pd.read_excel(NEW_DATA_PATH)
            combined = pd.concat([existing, new_df], ignore_index=True)
        else:
            combined = new_df

        combined.to_excel(NEW_DATA_PATH, index=False)
        st.success("✅ تم حفظ الاستجابة بنجاح! شكراً لمشاركتك.")

with tab3:
    st.header("نموذج التنبؤ بقرار العودة")

    model, accuracy, importances, imputer = build_prediction_model(df)

    if accuracy is not None:
        st.metric("دقة النموذج", f"{accuracy:.1%}")
    else:
        st.info("البيانات غير كافية لتقييم دقة النموذج.")

    st.subheader("أهم العوامل في قرار العودة")
    fig4, ax4 = plt.subplots(figsize=(10, 5))
    colors = ['#3498db'] * len(importances)
    top_features = importances.head(8)
    ax4.barh(top_features['feature'], top_features['importance'], color='#2ecc71')
    ax4.set_xlabel('الأهمية')
    st.pyplot(fig4)

    st.markdown("### توقع قرار العودة لشخص جديد")
    st.markdown("أدخل بيانات الشخص للتنبؤ بما إذا كان سيعود نهائياً.")

    with st.form("predict_form"):
        c1, c2 = st.columns(2)
        with c1:
            p_age = st.number_input("العمر", min_value=10, max_value=100, value=35, key="p_age")
            p_gender = st.selectbox("النوع", ["ذكر", "أنثى"], key="p_gender")
            p_family = st.number_input("عدد أفراد الأسرة", min_value=1, max_value=30, value=5, key="p_family")
            p_marital = st.selectbox("الحالة الاجتماعية", ["متزوج", "غير متزوج", "اخري"], key="p_marital")
        with c2:
            p_security = st.selectbox("تأثير الحملات الأمنية", [1, 2, 3, 4, 5], key="p_security")
            p_cost = st.selectbox("تأثير تكاليف المعيشة", [1, 2, 3, 4, 5], key="p_cost")
            p_currency = st.selectbox("تأثير ضعف العملة", [1, 2, 3, 4, 5], key="p_currency")
            p_nowork = st.selectbox("تأثير عدم توفر عمل", [1, 2, 3, 4, 5], key="p_nowork")
            p_family_factor = st.selectbox("تأثير الاستقرار الأسري", [1, 2, 3, 4, 5], key="p_family_f")

        c3, c4 = st.columns(2)
        with c3:
            p_safety = st.slider("مستوى الأمان", 1, 5, 2, key="p_safety")
            p_job_sudan = st.slider("توفر فرص عمل في السودان", 1, 5, 3, key="p_job_sudan")
        with c4:
            p_has_job = st.radio("هل لديه عمل في مصر؟", ["لا", "نعم"], key="p_has_job")
            p_same_region = st.radio("نفس المنطقة الأصلية؟", ["نعم", "لا"], key="p_same_region")

        pred_submitted = st.form_submit_button("توقع", width='stretch')

    if pred_submitted:
        from sklearn.preprocessing import LabelEncoder
        le = LabelEncoder()
        le.fit(df['marital_status'].fillna('اخري'))

        input_data = pd.DataFrame([[
            p_age,
            1 if p_gender == 'ذكر' else 0,
            p_family,
            p_security, p_cost, p_currency, p_nowork, p_family_factor,
            p_safety, p_job_sudan,
            1 if p_has_job == 'نعم' else 0,
            1 if p_same_region == 'نعم' else 0,
            le.transform([p_marital])[0]
        ]], columns=[
            'age_clean', 'gender_binary', 'family_size_clean',
            'factor_security', 'factor_cost_living', 'factor_currency',
            'factor_no_work', 'factor_family', 'safety_level',
            'job_availability_sudan', 'has_job_binary', 'same_region_binary',
            'marital_encoded'
        ])

        input_clean = pd.DataFrame(imputer.transform(input_data), columns=input_data.columns)
        pred, prob = predict_return(model, imputer, input_clean)

        if pred:
            st.success(f"✅ **يتوقع: عودة نهائية** (بنسبة ثقة {prob:.1%})")
        else:
            st.warning(f"❌ **يتوقع: عودة غير نهائية** (بنسبة ثقة {prob:.1%})")

st.markdown("---")
st.markdown("vReturen - منصة تحليل العودة الطوعية")
