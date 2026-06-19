import streamlit as st
import pandas as pd
from datetime import datetime
import os
import io

st.set_page_config(page_title="استبيان العودة الطوعية", layout="centered")
st.title("📋 استبيان العودة الطوعية للسودانيين في مصر")
st.markdown("---")

st.markdown("""
<style>
    .stApp { direction: rtl; }
    .stSelectbox label, .stRadio label, .stSlider label { font-size: 16px; }
    .reportview-container .main .block-container { max-width: 800px; }
</style>
""", unsafe_allow_html=True)

if 'responses' not in st.session_state:
    st.session_state.responses = []

with st.form("survey_form"):
    st.subheader("المعلومات الأساسية")

    c1, c2 = st.columns(2)
    with c1:
        age = st.number_input("العمر", min_value=10, max_value=100, value=30)
        gender = st.selectbox("النوع", ["ذكر", "أنثى"])
        marital = st.selectbox("الحالة الاجتماعية", ["متزوج", "غير متزوج", "اخري"])
    with c2:
        family_size = st.number_input("عدد أفراد الأسرة", min_value=1, max_value=30, value=5)
        return_city = st.text_input("مدينة العودة في السودان")
        same_region = st.radio("هل تعود لنفس المنطقة الأصلية؟", ["نعم", "لا"])

    st.subheader("الوضع الحالي في مصر")
    c3, c4 = st.columns(2)
    with c3:
        has_job = st.radio("هل لديك عمل في مصر؟", ["لا", "نعم"])
        job_type = st.text_input("نوع العمل (إن وجد)")
    with c4:
        income = st.selectbox("مستوى الدخل الشهري", [
            "أقل من 4000 جنيه", "4000 - 7000 جنيه", "أكثر من 7000 جنيه", "ليس لدي دخل"
        ])
        current_residence = st.text_input("مكان السكن الحالي في القاهرة")

    st.subheader("قرار العودة")
    decision = st.radio("هل قرار العودة نهائي؟", ["نعم", "لا", "لا اعلم"])
    safety = st.slider("مستوى الأمان في منطقة العودة (1=آمن جداً, 5=غير آمن)", 1, 5, 2)
    job_sudan = st.slider("توفر فرص عمل في السودان (1=متوفرة جداً, 5=غير متوفرة)", 1, 5, 3)

    st.subheader("العوامل المؤثرة في قرار العودة")
    st.markdown("**اختر درجة التأثير (1=سبب قوي جداً, 5=غير مؤثر)**")

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        f_security = st.selectbox("الحملات الأمنية", [1, 2, 3, 4, 5])
        f_cost = st.selectbox("ارتفاع تكاليف المعيشة", [1, 2, 3, 4, 5])
    with col_b:
        f_currency = st.selectbox("ضعف العملة السودانية", [1, 2, 3, 4, 5])
        f_nowork = st.selectbox("عدم توفر عمل في مصر", [1, 2, 3, 4, 5])
    with col_c:
        f_family = st.selectbox("الاستقرار الأسري", [1, 2, 3, 4, 5])

    comments = st.text_area("ملاحظات إضافية")
    email = st.text_input("البريد الإلكتروني (اختياري)", "")

    submitted = st.form_submit_button("إرسال الاستبيان", use_container_width=True, type="primary")

if submitted:
    entry = {
        'timestamp': datetime.now().isoformat(),
        'age': age, 'gender': gender, 'marital_status': marital,
        'family_size': family_size, 'return_city': return_city,
        'same_region': same_region, 'has_job_egypt': has_job,
        'job_type': job_type, 'income': income,
        'current_residence': current_residence,
        'final_decision': decision, 'safety_level': safety,
        'job_availability_sudan': job_sudan,
        'factor_security': f_security, 'factor_cost_living': f_cost,
        'factor_currency': f_currency, 'factor_no_work': f_nowork,
        'factor_family': f_family, 'comments': comments, 'email': email
    }
    st.session_state.responses.append(entry)
    st.success("✅ تم تسجيل استجابتك بنجاح! شكراً لمشاركتك.")

st.markdown("---")
st.subheader("📊 إحصائيات سريعة")
if st.session_state.responses:
    df = pd.DataFrame(st.session_state.responses)
    st.metric("عدد الاستجابات المسجلة", len(df))

    csv = df.to_csv(index=False).encode('utf-8-sig')
    st.download_button(
        label="📥 تحميل جميع الاستجابات (CSV)",
        data=csv,
        file_name=f"استبيان_العودة_الطوعية_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

    with st.expander("عرض آخر الاستجابات"):
        st.dataframe(df.tail(10), use_container_width=True)
else:
    st.info("لا توجد استجابات بعد. كن أول من يشارك!")

st.markdown("---")
st.caption("الباحث: [اسمك] · هذا الاستبيان لأغراض بحثية")
