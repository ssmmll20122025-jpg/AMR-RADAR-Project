
import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(page_title="AMR RADAR", page_icon="🧬", layout="wide")

st.markdown("""
<style>
.stApp {background-color:#f5fbfc;}
h1,h2,h3 {color:#087e8b;}
div[data-testid="stMetric"] {
    background:white; border:1px solid #d8eeee;
    padding:12px; border-radius:12px;
}
</style>
""", unsafe_allow_html=True)

st.title("🧬 AMR RADAR")
st.subheader("Antimicrobial Resistance Research Dashboard")
st.write("منصة بحثية لتنظيم وتحليل بيانات مقاومة مضادات الميكروبات.")
st.info("أداة بحثية لتحليل البيانات فقط؛ لا تشخّص المرضى ولا تصف المضادات الحيوية.")

st.sidebar.title("AMR RADAR")
st.sidebar.markdown("[WHO AMR Dashboard](https://data.who.int/dashboards/amr)")
st.sidebar.markdown("[WHO GLASS Dashboard](https://worldhealthorg.shinyapps.io/glass-dashboard)")
st.sidebar.caption("يجب تحديث ملف البيانات يدويًا عند توفر بيانات منشورة جديدة.")

st.header("1. تحميل البيانات | Upload data")
uploaded = st.file_uploader("ارفعي ملف CSV", type=["csv"])

if uploaded is None:
    st.warning("ارفعي ملف CSV لبدء التحليل.")
    st.code("country,bacteria,antibiotic,year,resistance_percent")
    st.stop()

try:
    uploaded.seek(0)
    df = pd.read_csv(uploaded, sep=None, engine="python", encoding="utf-8-sig")
except Exception as e:
    st.error(f"تعذرت قراءة الملف: {e}")
    st.stop()

# توحيد أسماء الأعمدة الشائعة
df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]

aliases = {
    "country": ["country", "countries", "الدولة", "الدول"],
    "bacteria": ["bacteria", "pathogen", "organism", "البكتيريا"],
    "antibiotic": ["antibiotic", "antimicrobial", "drug", "المضاد"],
    "year": ["year", "date_year", "السنة"],
    "resistance_percent": [
        "resistance_percent", "resistance_percentage",
        "resistance", "resistant_percent", "نسبة_المقاومة"
    ]
}

rename = {}
for standard, choices in aliases.items():
    for choice in choices:
        if choice in df.columns:
            rename[choice] = standard
            break

df = df.rename(columns=rename)

required = ["country", "bacteria", "antibiotic", "year", "resistance_percent"]
missing = [c for c in required if c not in df.columns]

if missing:
    st.error("الأعمدة الناقصة: " + ", ".join(missing))
    st.write("الأعمدة التي وجدها البرنامج:", df.columns.tolist())
    st.stop()

for c in ["country", "bacteria", "antibiotic"]:
    df[c] = df[c].astype(str).str.strip()

df["year"] = pd.to_numeric(df["year"], errors="coerce")
df["resistance_percent"] = pd.to_numeric(
    df["resistance_percent"].astype(str).str.replace("%", "", regex=False),
    errors="coerce"
)

df = df.dropna(subset=required)
df = df[
    (df["resistance_percent"] >= 0) &
    (df["resistance_percent"] <= 100)
].copy()
df["year"] = df["year"].astype(int)

if df.empty:
    st.error("لا توجد سجلات صالحة للتحليل.")
    st.stop()

# حذف التكرار المطابق فقط
df = df.drop_duplicates(
    subset=["country", "bacteria", "antibiotic", "year", "resistance_percent"]
)

st.success("تم تحميل البيانات بنجاح.")

a, b, c, d = st.columns(4)
a.metric("السجلات", f"{len(df):,}")
b.metric("الدول", df["country"].nunique())
c.metric("أنواع البكتيريا", df["bacteria"].nunique())
d.metric("السنوات", df["year"].nunique())

st.caption(
    "كل النتائج محسوبة من الملف المرفوع فقط، ولا تعني أن قاعدة البيانات عالمية أو مكتملة."
)

# الاختيارات
st.header("2. اختيارات البحث | Research filters")

countries = sorted(df["country"].unique())
bacteria_list = sorted(df["bacteria"].unique())
antibiotics = sorted(df["antibiotic"].unique())
years = sorted(df["year"].unique())

x1, x2 = st.columns(2)
with x1:
    country = st.selectbox("الدولة | Country", countries)
    bacteria = st.selectbox("البكتيريا | Bacteria", bacteria_list)
with x2:
    antibiotic = st.selectbox("المضاد | Antibiotic", antibiotics)
    year = st.selectbox("السنة | Year", years, index=len(years)-1)

selected = df[
    (df.country == country) &
    (df.bacteria == bacteria) &
    (df.antibiotic == antibiotic) &
    (df.year == year)
]

st.divider()

# النتيجة الأساسية
st.header("3. تحليل نسبة المقاومة | Resistance analysis")

if selected.empty:
    st.warning("لا توجد نتيجة مطابقة لهذه الاختيارات.")
else:
    value = selected.resistance_percent.mean()
    st.metric("نسبة المقاومة المسجلة", f"{value:.1f}%")
    if value < 30:
        st.success("قيمة منخفضة وفق تصنيف النموذج")
    elif value < 70:
        st.warning("قيمة متوسطة وفق تصنيف النموذج")
    else:
        st.error("قيمة مرتفعة وفق تصنيف النموذج")

    st.caption("هذا تصنيف وصفي داخل النموذج وليس حدًا طبيًا أو توصية علاجية.")

# تبويبات التحليل
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "الاتجاهات التاريخية",
    "مقارنة الدول",
    "مقارنة البكتيريا",
    "التنبيهات",
    "التوقعات"
])

# الاتجاهات التاريخية
with tab1:
    st.subheader("الاتجاه التاريخي لنفس الاختيارات")
    history = df[
        (df.country == country) &
        (df.bacteria == bacteria) &
        (df.antibiotic == antibiotic)
    ].groupby("year", as_index=False).agg(
        resistance_percent=("resistance_percent", "mean")
    ).sort_values("year")

    if history.year.nunique() >= 2:
        st.line_chart(history.set_index("year")["resistance_percent"])
        st.dataframe(history, use_container_width=True, hide_index=True)
    elif history.year.nunique() == 1:
        st.info("الملف يحتوي على سنة واحدة فقط لهذا الاختيار؛ نحتاج سنوات أخرى لإظهار اتجاه زمني.")
        st.dataframe(history, use_container_width=True, hide_index=True)
    else:
        st.info("لا توجد بيانات تاريخية مطابقة.")

# مقارنة الدول
with tab2:
    st.subheader("مقارنة الدول")
    country_data = df[
        (df.bacteria == bacteria) &
        (df.antibiotic == antibiotic) &
        (df.year == year)
    ].groupby("country", as_index=False).agg(
        resistance_percent=("resistance_percent", "mean")
    ).sort_values("resistance_percent", ascending=False)

    if country_data.country.nunique() >= 2:
        st.bar_chart(country_data.set_index("country")["resistance_percent"])
        st.dataframe(country_data, use_container_width=True, hide_index=True)
    elif country_data.country.nunique() == 1:
        st.info("توجد دولة واحدة فقط بهذه الشروط؛ نحتاج بيانات دول أخرى للمقارنة.")
        st.dataframe(country_data, use_container_width=True, hide_index=True)
    else:
        st.info("لا توجد بيانات تسمح بالمقارنة.")

# مقارنة البكتيريا
with tab3:
    st.subheader("مقارنة أنواع البكتيريا")
    bacteria_data = df[
        (df.country == country) &
        (df.antibiotic == antibiotic) &
        (df.year == year)
    ].groupby("bacteria", as_index=False).agg(
        resistance_percent=("resistance_percent", "mean")
    ).sort_values("resistance_percent", ascending=False)

    if bacteria_data.bacteria.nunique() >= 2:
        st.bar_chart(bacteria_data.set_index("bacteria")["resistance_percent"])
        st.dataframe(bacteria_data, use_container_width=True, hide_index=True)
    elif bacteria_data.bacteria.nunique() == 1:
        st.info("نوع بكتيريا واحد فقط متاح للمقارنة بهذه الشروط.")
        st.dataframe(bacteria_data, use_container_width=True, hide_index=True)
    else:
        st.info("لا توجد بيانات للمقارنة.")

# التنبيهات البحثية
with tab4:
    st.subheader("التنبيهات البحثية")
    alert_history = df[
        (df.country == country) &
        (df.bacteria == bacteria) &
        (df.antibiotic == antibiotic)
    ].groupby("year", as_index=False).agg(
        resistance_percent=("resistance_percent", "mean")
    ).sort_values("year")

    if alert_history.year.nunique() >= 2:
        last_two = alert_history.tail(2)
        old = float(last_two.iloc[0].resistance_percent)
        new = float(last_two.iloc[1].resistance_percent)
        change = new - old
        old_year = int(last_two.iloc[0].year)
        new_year = int(last_two.iloc[1].year)

        st.write(f"المقارنة بين {old_year} و {new_year}")
        if change > 0:
            st.warning(f"ارتفاع بمقدار {change:.1f} نقطة مئوية.")
        elif change < 0:
            st.success(f"انخفاض بمقدار {abs(change):.1f} نقطة مئوية.")
        else:
            st.info("لا يوجد تغير بين آخر سنتين متاحتين.")
    else:
        st.info("يلزم توفر سنتين مختلفتين على الأقل لإصدار تنبيه اتجاهي.")

# التوقعات
with tab5:
    st.subheader("تقديرات إحصائية للسنوات القادمة")
    forecast_history = df[
        (df.country == country) &
        (df.bacteria == bacteria) &
        (df.antibiotic == antibiotic)
    ].groupby("year", as_index=False).agg(
        resistance_percent=("resistance_percent", "mean")
    ).sort_values("year")

    if forecast_history.year.nunique() >= 3:
        x = forecast_history.year.to_numpy(dtype=float)
        y = forecast_history.resistance_percent.to_numpy(dtype=float)

        slope, intercept = np.polyfit(x, y, 1)
        future_years = np.arange(int(x.max()) + 1, int(x.max()) + 7)
        estimates = np.clip(slope * future_years + intercept, 0, 100)

        forecast = pd.DataFrame({
            "السنة": future_years,
            "النسبة التقديرية (%)": np.round(estimates, 1)
        })

        st.line_chart(
            forecast.set_index("السنة")["النسبة التقديرية (%)"]
        )
        st.dataframe(forecast, use_container_width=True, hide_index=True)
        st.caption(
            "هذه تقديرات رياضية مبسطة مبنية على البيانات المتاحة، "
            "وليست بيانات مستقبلية فعلية أو تنبؤات طبية مؤكدة."
        )
    else:
        st.info("نحتاج 3 سنوات مختلفة على الأقل لنفس الاختيار قبل حساب تقدير إحصائي.")

# التصدير
st.divider()
st.header("6. تصدير البيانات")
st.download_button(
    "تحميل ملف البيانات CSV",
    data=df.to_csv(index=False).encode("utf-8-sig"),
    file_name="AMR_RADAR_data.csv",
    mime="text/csv"
)

st.header("معاينة جميع السجلات")
st.dataframe(df, use_container_width=True, hide_index=True)

st.caption("AMR RADAR | Research prototype")
