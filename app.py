
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="AMR RADAR",
    page_icon="🧬",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background-color: #f3fafa;
}
h1, h2, h3 {
    color: #087f8c;
}
</style>
""", unsafe_allow_html=True)

st.title("🧬 AMR RADAR")
st.subheader("Antimicrobial Resistance Research Dashboard")
st.write("منصة لتنظيم وتحليل بيانات مقاومة مضادات الميكروبات")

st.info(
    "هذا البرنامج أداة بحثية لتحليل البيانات المنشورة. "
    "لا يشخّص المرضى ولا يوصي باستخدام المضادات الحيوية."
)

st.markdown("### مصدر البيانات | Data Source")
st.markdown(
    "[World Health Organization – WHO AMR Data Portal]"
    "(https://data.who.int/dashboards/amr)"
)

st.markdown("---")
st.header("📂 Upload Research Data | رفع بيانات البحث")

st.write(
    "ارفعي ملف CSV يحتوي على بيانات منشورة وموثقة. "
    "لن يعرض البرنامج أي نسب من عنده."
)

st.caption(
    "الأعمدة المطلوبة: country, year, bacteria, infection, "
    "antibiotic, resistance_percent, source"
)

uploaded_file = st.file_uploader(
    "Choose CSV file | اختاري ملف البيانات",
    type=["csv"]
)

if uploaded_file is None:
    st.warning(
        "لا توجد بيانات محمّلة حتى الآن. "
        "ارفعي ملف البيانات الموثقة لبدء التحليل."
    )
    st.markdown("### مكونات البرنامج")
    st.write("- اختيار البكتيريا ونوع العدوى والمضاد الحيوي.")
    st.write("- عرض نسب المقاومة الموجودة في الملف.")
    st.write("- مقارنة النتائج ورسم مخططات بيانية.")
    st.write("- عرض مصدر البيانات وسنة تسجيلها.")
    st.write("- تنبيهات بحثية عند وجود تغير في البيانات.")
    st.stop()

try:
    df = pd.read_csv(uploaded_file)
except Exception:
    st.error("تعذر قراءة الملف. تأكدي أنه ملف CSV صالح.")
    st.stop()

required_columns = [
    "country",
    "year",
    "bacteria",
    "infection",
    "antibiotic",
    "resistance_percent",
    "source"
]

missing = [c for c in required_columns if c not in df.columns]

if missing:
    st.error("الملف لا يحتوي على كل الأعمدة المطلوبة:")
    st.write(missing)
    st.stop()

df["year"] = pd.to_numeric(df["year"], errors="coerce")
df["resistance_percent"] = pd.to_numeric(
    df["resistance_percent"], errors="coerce"
)

df = df.dropna(subset=[
    "year",
    "resistance_percent",
    "bacteria",
    "antibiotic"
])

if df.empty:
    st.error("لا توجد سجلات صالحة للتحليل.")
    st.stop()

if not df["resistance_percent"].between(0, 100).all():
    st.error("توجد نسب خارج النطاق من 0 إلى 100.")
    st.stop()

st.success("تم تحميل البيانات وقراءة السجلات بنجاح.")

st.header("🔎 Research Filters | اختيارات البحث")

countries = ["All"] + sorted(df["country"].dropna().astype(str).unique())
bacteria_list = sorted(df["bacteria"].dropna().astype(str).unique())
infection_list = ["All"] + sorted(df["infection"].dropna().astype(str).unique())
antibiotic_list = sorted(df["antibiotic"].dropna().astype(str).unique())

country = st.selectbox("Country | الدولة", countries)
bacteria = st.selectbox("Bacteria | البكتيريا", bacteria_list)
infection = st.selectbox("Infection | نوع العدوى", infection_list)
antibiotic = st.selectbox("Antibiotic | المضاد الحيوي", antibiotic_list)

filtered = df[
    (df["bacteria"].astype(str) == bacteria) &
    (df["antibiotic"].astype(str) == antibiotic)
]

if country != "All":
    filtered = filtered[filtered["country"].astype(str) == country]

if infection != "All":
    filtered = filtered[filtered["infection"].astype(str) == infection]

st.markdown("---")
st.header("📊 Analysis | التحليل")

if filtered.empty:
    st.warning("لا توجد بيانات مطابقة للاختيارات.")
    st.stop()

average = filtered["resistance_percent"].mean()

col1, col2, col3 = st.columns(3)

col1.metric("Records | السجلات", len(filtered))
col2.metric("Average resistance | متوسط المقاومة", f"{average:.1f}%")
col3.metric("Years covered | عدد السنوات", filtered["year"].nunique())

st.subheader("Resistance Data | بيانات المقاومة")
st.dataframe(filtered, use_container_width=True)

st.subheader("Resistance Chart | الرسم البياني")

chart_data = (
    filtered.groupby("year")["resistance_percent"]
    .mean()
    .sort_index()
)

st.line_chart(chart_data)

st.subheader("🔔 Research Alerts | التنبيهات البحثية")

if len(chart_data) >= 2:
    first = chart_data.iloc[0]
    last = chart_data.iloc[-1]

    if last > first:
        st.warning(
            "ارتفع متوسط النسبة بين أول وآخر سنة متاحة في البيانات."
        )
    elif last < first:
        st.success(
            "انخفض متوسط النسبة بين أول وآخر سنة متاحة في البيانات."
        )
    else:
        st.info("لم يتغير متوسط النسبة بين أول وآخر سنة.")
else:
    st.info("نحتاج بيانات لسنتين مختلفتين على الأقل لمقارنة الاتجاه.")

st.caption(
    "التنبيهات وصفية للبيانات فقط، ولا تمثل تنبؤًا مؤكدًا "
    "أو قرارًا طبيًا."
)

st.subheader("📚 Data References | مصادر البيانات")
for source in sorted(filtered["source"].dropna().astype(str).unique()):
    st.write("- " + source)

st.caption("AMR RADAR | Research Data Analysis Prototype")
