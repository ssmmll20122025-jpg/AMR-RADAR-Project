
import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

# ==========================================
# AMR RADAR
# Research dashboard prototype
# ==========================================

st.set_page_config(
    page_title="AMR RADAR",
    page_icon="🧬",
    layout="wide"
)

# ---------- DESIGN ----------
st.markdown("""
<style>
.stApp {
    background-color: #f5fbfc;
}
h1, h2, h3 {
    color: #087e8b;
}
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #d8eeee;
    padding: 15px;
    border-radius: 12px;
}
.stButton button {
    background-color: #087e8b;
    color: white;
    border-radius: 9px;
}
</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.title("🧬 AMR RADAR")
st.subheader("Antimicrobial Resistance Research Dashboard")
st.write(
    "منصة بحثية لتنظيم وتحليل بيانات مقاومة مضادات الميكروبات."
)

st.info(
    "AMR RADAR أداة بحثية لتحليل البيانات والاتجاهات. "
    "لا تشخّص المرضى ولا تصف المضادات الحيوية."
)

current_year = datetime.now().year

st.caption(
    f"Current calendar year | السنة الحالية: {current_year}"
)

# ---------- DATA SOURCE ----------
st.sidebar.title("AMR RADAR")
st.sidebar.caption("Research settings | إعدادات البحث")

st.sidebar.markdown("### Data source | مصدر البيانات")
st.sidebar.markdown(
    "[WHO AMR Dashboard](https://data.who.int/dashboards/amr)"
)
st.sidebar.markdown(
    "[WHO GLASS Dashboard](https://worldhealthorg.shinyapps.io/glass-dashboard)"
)

st.sidebar.caption(
    "يجب تحميل ملف بيانات موثوق من مصدر منشور. "
    "تغيير السنة لا يعني وصول بيانات جديدة تلقائيًا."
)

# ---------- UPLOAD ----------
st.header("1. Data | البيانات")

uploaded_file = st.file_uploader(
    "Upload AMR CSV data | ارفع ملف بيانات CSV",
    type=["csv"]
)

if uploaded_file is None:
    st.warning(
        "لم يتم تحميل ملف بيانات حتى الآن. "
        "ارفع ملف CSV يحتوي على بيانات موثوقة لعرض التحليلات."
    )

    st.markdown("### Required CSV columns | الأعمدة المطلوبة")
    st.code(
        "country,bacteria,antibiotic,year,resistance_percent",
        language="text"
    )

    st.markdown("""
    **معنى الأعمدة:**
    - country: الدولة
    - bacteria: نوع البكتيريا
    - antibiotic: المضاد الحيوي
    - year: سنة تسجيل البيانات
    - resistance_percent: نسبة المقاومة المسجلة
    """)

    st.stop()

# ---------- READ AND VALIDATE ----------,try:
        try:
        uploaded_file.seek(0)
        df = pd.read_csv(
            uploaded_file,
            sep=None,
            engine="python",
            encoding="utf-8-sig",
            on_bad_lines="warn"
        )
    except Exception as e:
        st.error(f"Could not read CSV file: {e}")
        st.stop()
except Exception:
    uploaded_file.seek(0)
    df = pd.read_csv(uploaded_file, sep=None, engine="python", encoding="utf-8-sig", 
except Exception as error:
    st.error(f"تعذرت قراءة الملف: {error}")
    st.stop()

required_columns = [
    "country",
    "bacteria",
    "antibiotic",
    "year",
    "resistance_percent"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    st.error(
        "الملف لا يحتوي على الأعمدة المطلوبة: "
        + ", ".join(missing_columns)
    )
    st.stop()

df = df.copy()

df["country"] = df["country"].astype(str).str.strip()
df["bacteria"] = df["bacteria"].astype(str).str.strip()
df["antibiotic"] = df["antibiotic"].astype(str).str.strip()

df["year"] = pd.to_numeric(df["year"], errors="coerce")
df["resistance_percent"] = pd.to_numeric(
    df["resistance_percent"], errors="coerce"
)

df = df.dropna(
    subset=[
        "country",
        "bacteria",
        "antibiotic",
        "year",
        "resistance_percent"
    ]
)

df = df[
    (df["resistance_percent"] >= 0) &
    (df["resistance_percent"] <= 100)
]

df["year"] = df["year"].astype(int)

if df.empty:
    st.error("لا توجد سجلات صالحة للتحليل في الملف.")
    st.stop()

# ---------- DATA SUMMARY ----------
st.success("تم تحميل البيانات وقراءتها بنجاح.")

m1, m2, m3 = st.columns(3)
m1.metric("Records | السجلات", f"{len(df):,}")
m2.metric("Countries | الدول", df["country"].nunique())
m3.metric("Bacteria | أنواع البكتيريا", df["bacteria"].nunique())

st.caption(
    "الأرقام المعروضة هنا محسوبة من الملف الذي رفعه المستخدم، "
    "وليست بالضرورة بيانات عالمية كاملة."
)

# ---------- FILTERS ----------
st.header("2. Research filters | اختيارات البحث")

countries = sorted(df["country"].unique().tolist())
bacteria_list = sorted(df["bacteria"].unique().tolist())
antibiotics = sorted(df["antibiotic"].unique().tolist())
years = sorted(df["year"].unique().tolist())

c1, c2 = st.columns(2)

with c1:
    selected_country = st.selectbox(
        "Country | الدولة",
        countries
    )

    selected_bacteria = st.selectbox(
        "Bacteria | البكتيريا",
        bacteria_list
    )

with c2:
    selected_antibiotic = st.selectbox(
        "Antibiotic | المضاد الحيوي",
        antibiotics
    )

    selected_year = st.selectbox(
        "Research year | سنة البحث",
        years,
        index=len(years) - 1
    )

filtered = df[
    (df["country"] == selected_country) &
    (df["bacteria"] == selected_bacteria) &
    (df["antibiotic"] == selected_antibiotic) &
    (df["year"] == selected_year)
]

st.divider()

# ---------- RESISTANCE RESULT ----------
st.header("3. Resistance analysis | تحليل المقاومة")

if filtered.empty:
    st.warning("لا توجد بيانات مطابقة للاختيارات الحالية.")
else:
    resistance = float(
        filtered["resistance_percent"].mean()
    )

    st.metric(
        "Resistance percentage | نسبة المقاومة",
        f"{resistance:.1f}%"
    )

    if resistance < 30:
        st.success("Low value | قيمة منخفضة")
    elif resistance < 70:
        st.warning("Moderate value | قيمة متوسطة")
    else:
        st.error("High value | قيمة مرتفعة")

    st.caption(
        "هذه تسميات وصفية داخل النموذج وليست حدودًا علاجية "
        "أو توصيات طبية."
    )

# ---------- HISTORICAL TREND ----------
st.divider()
st.header("4. Historical trends | الاتجاهات التاريخية")

history = df[
    (df["country"] == selected_country) &
    (df["bacteria"] == selected_bacteria) &
    (df["antibiotic"] == selected_antibiotic)
].groupby("year", as_index=False)["resistance_percent"].mean()

history = history.sort_values("year")

if len(history) > 0:
    st.line_chart(
        history.set_index("year")["resistance_percent"]
    )

    st.dataframe(history, use_container_width=True)
else:
    st.info("لا توجد بيانات تاريخية لهذا الاختيار.")

# ---------- COUNTRY COMPARISON ----------
st.divider()
st.header("5. Country comparison | مقارنة الدول")

comparison_data = df[
    (df["bacteria"] == selected_bacteria) &
    (df["antibiotic"] == selected_antibiotic) &
    (df["year"] == selected_year)
].groupby("country", as_index=False)["resistance_percent"].mean()

if not comparison_data.empty:
    comparison_data = comparison_data.sort_values(
        "resistance_percent",
        ascending=False
    )

    st.bar_chart(
        comparison_data.set_index("country")["resistance_percent"]
    )

    st.dataframe(comparison_data, use_container_width=True)
else:
    st.info("لا توجد بيانات تسمح بمقارنة الدول في هذه السنة.")

# ---------- BACTERIA COMPARISON ----------
st.divider()
st.header("6. Bacteria comparison | مقارنة البكتيريا")

bacteria_comparison = df[
    (df["country"] == selected_country) &
    (df["antibiotic"] == selected_antibiotic) &
    (df["year"] == selected_year)
].groupby("bacteria", as_index=False)["resistance_percent"].mean()

if not bacteria_comparison.empty:
    st.bar_chart(
        bacteria_comparison.set_index("bacteria")[
            "resistance_percent"
        ]
    )
else:
    st.info("لا توجد بيانات كافية للمقارنة.")

# ---------- RESEARCH ALERTS ----------
st.divider()
st.header("7. Research alerts | التنبيهات البحثية")

if len(history) >= 2:
    latest = float(history.iloc[-1]["resistance_percent"])
    previous = float(history.iloc[-2]["resistance_percent"])
    difference = latest - previous

    if difference > 0:
        st.warning(
            f"ارتفاع في آخر قيمة مسجلة بمقدار {difference:.1f} "
            "نقطة مئوية مقارنة بالسنة السابقة المتاحة."
        )
    elif difference < 0:
        st.success(
            f"انخفاض في آخر قيمة مسجلة بمقدار {abs(difference):.1f} "
            "نقطة مئوية مقارنة بالسنة السابقة المتاحة."
        )
    else:
        st.info("لا يوجد تغير بين آخر قيمتين مسجلتين.")
else:
    st.info(
        "تحتاج التنبيهات إلى سجلين سنويين على الأقل "
        "لنفس الدولة والبكتيريا والمضاد الحيوي."
    )

# ---------- SIX YEAR FORECAST ----------
st.divider()
st.header("8. Six-year estimates | توقعات ست سنوات")

st.write(
    "يعتمد هذا الجزء على اتجاه البيانات التاريخية المتاحة "
    "باستخدام نموذج خطي مبسط."
)

if len(history) >= 3:
    x = history["year"].to_numpy(dtype=float)
    y = history["resistance_percent"].to_numpy(dtype=float)

    slope, intercept = np.polyfit(x, y, 1)

    future_years = np.arange(
        current_year + 1,
        current_year + 7
    )

    predictions = slope * future_years + intercept
    predictions = np.clip(predictions, 0, 100)

    forecast = pd.DataFrame({
        "Year": future_years,
        "Estimated resistance (%)": np.round(predictions, 1)
    })

    st.line_chart(
        forecast.set_index("Year")
    )

    st.dataframe(
        forecast,
        use_container_width=True
    )

    st.caption(
        "تنبيه: هذه توقعات إحصائية مبسطة وليست بيانات WHO "
        "ولا نتائج مؤكدة. لا تمثل تنبؤًا طبيًا."
    )
else:
    st.info(
        "لا يمكن إنشاء توقعات موثوقة من أقل من 3 سنوات تاريخية "
        "لهذا الاختيار."
    )

# ---------- DATA DOWNLOAD ----------
st.divider()
st.header("9. Export | تصدير البيانات")

st.download_button(
    "Download filtered data | تحميل البيانات المعروضة",
    data=df.to_csv(index=False).encode("utf-8-sig"),
    file_name="AMR_RADAR_data.csv",
    mime="text/csv"
)

# ---------- DATA TABLE ----------
st.header("10. Full data preview | معاينة البيانات")

st.dataframe(
    df,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "AMR RADAR | Research and Educational Prototype"
)
