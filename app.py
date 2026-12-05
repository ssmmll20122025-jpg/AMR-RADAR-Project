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
st.sidebar.markdown("[WHO AMR Dashboard](https://who.int)")
st.sidebar.markdown("[WHO GLASS Dashboard](https://shinyapps.io)")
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
df.columns = [
    " ".join(str(c).strip().lower().split()).replace(" ", "_")
    for c in df.columns
]

aliases = {
    "country": ["country", "countries", "nation", "الدولة", "الدول"],
    "bacteria": ["bacteria", "bacterium", "pathogen", "organism", "microbe", "البكتيريا"],
    "antibiotic": ["antibiotic", "antibiotics", "antimicrobial", "drug", "agent", "المضاد"],
    "year": ["year", "years", "date_year", "السنة"],
    "resistance_percent": [
        "resistance_percent", "resistance_percentage", "percent_resistant",
        "resistance", "resistant_percent", "rate", "نسبة_المقاومة"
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

# تنظيف القيم النصية وتوحيد المسافات الداخلية والخارجية
for c in ["country", "bacteria", "antibiotic"]:
    df[c] = (
        df[c]
        .astype(str)
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
    )

# إزالة الصفوف ذات القيم النصية الفارغة أو غير الصالحة
df = df[~df["country"].isin(["", "nan", "None", "null"])]
df = df[~df["bacteria"].isin(["", "nan", "None", "null"])]
df = df[~df["antibiotic"].isin(["", "nan", "None", "null"])]

df["year"] = pd.to_numeric(df["year"], errors="coerce")
df["resistance_percent"] = pd.to_numeric(
    df["resistance_percent"]
    .astype(str)
    .str.replace("%", "", regex=False)
    .str.replace(",", ".", regex=False)
    .str.strip(),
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
).reset_index(drop=True)

st.success("تم تحميل البيانات بنجاح.")

a, b, c, d = st.columns(4)
a.metric("السجلات", f"{len(df):,}")
b.metric("الدول", df["country"].nunique())
c.metric("أنواع البكتيريا", df["bacteria"].nunique())
d.metric("السنوات", df["year"].nunique())

st.caption(
    "كل النتائج محسوبة من الملف المرفوع فقط (بيانات تجريبية/توضيحية مرفوعة)، ولا تعني أن قاعدة البيانات عالمية أو مكتملة."
)

# إدارة حالة إعادة الضبط وعرض جميع النتائج
if "show_all_mode" not in st.session_state:
    st.session_state.show_all_mode = False

def reset_filters():
    st.session_state.show_all_mode = True
    all_countries = sorted(df["country"].unique())
    st.session_state.filter_country = all_countries[0]
    df_c0 = df[df["country"] == all_countries[0]]
    all_bact0 = sorted(df_c0["bacteria"].unique())
    st.session_state.filter_bacteria = all_bact0[0]
    df_cb0 = df_c0[df_c0["bacteria"] == all_bact0[0]]
    all_anti0 = sorted(df_cb0["antibiotic"].unique())
    st.session_state.filter_antibiotic = all_anti0[0]
    df_cba0 = df_cb0[df_cb0["antibiotic"] == all_anti0[0]]
    all_years0 = sorted(df_cba0["year"].unique())
    st.session_state.filter_year = all_years0[-1]

def on_filter_change():
    st.session_state.show_all_mode = False

# الاختيارات المترابطة تلقائيًا
st.header("2. اختيارات البحث | Research filters")

countries = sorted(df["country"].unique())
if "filter_country" not in st.session_state or st.session_state.filter_country not in countries:
    st.session_state.filter_country = countries[0]

x1, x2 = st.columns(2)
with x1:
    country = st.selectbox(
        "الدولة | Country",
        countries,
        key="filter_country",
        on_change=on_filter_change
    )

df_country = df[df["country"] == country]
bacteria_list = sorted(df_country["bacteria"].unique())
if "filter_bacteria" not in st.session_state or st.session_state.filter_bacteria not in bacteria_list:
    st.session_state.filter_bacteria = bacteria_list[0]

with x1:
    bacteria = st.selectbox(
        "البكتيريا | Bacteria",
        bacteria_list,
        key="filter_bacteria",
        on_change=on_filter_change
    )

df_country_bact = df_country[df_country["bacteria"] == bacteria]
antibiotics = sorted(df_country_bact["antibiotic"].unique())
if "filter_antibiotic" not in st.session_state or st.session_state.filter_antibiotic not in antibiotics:
    st.session_state.filter_antibiotic = antibiotics[0]

with x2:
    antibiotic = st.selectbox(
        "المضاد | Antibiotic",
        antibiotics,
        key="filter_antibiotic",
        on_change=on_filter_change
    )

df_country_bact_anti = df_country_bact[df_country_bact["antibiotic"] == antibiotic]
years = sorted(df_country_bact_anti["year"].unique())
if "filter_year" not in st.session_state or st.session_state.filter_year not in years:
    st.session_state.filter_year = years[-1]

with x2:
    year = st.selectbox(
        "السنة | Year",
        years,
        key="filter_year",
        on_change=on_filter_change
    )

btn_col1, btn_col2 = st.columns([1, 3])
with btn_col1:
    st.button("عرض جميع النتائج", on_click=reset_filters, use_container_width=True)
with btn_col2:
    if st.session_state.show_all_mode:
        st.info("تمت إعادة ضبط الفلاتر لعرض جميع سجلات الملف أدناه، مع ضبط الاختيارات على أول تركيبة صالحة.")

selected = df[
    (df["country"] == country) &
    (df["bacteria"] == bacteria) &
    (df["antibiotic"] == antibiotic) &
    (df["year"] == year)
]

st.divider()

# النتيجة الأساسية
st.header("3. تحليل نسبة المقاومة | Resistance analysis")

if selected.empty:
    reasons = []
    if df[df["country"] == country].empty:
        reasons.append(f"الدولة ({country}) غير موجودة في الملف.")
    elif df[(df["country"] == country) & (df["bacteria"] == bacteria)].empty:
        avail_b = ", ".join(sorted(df[df["country"] == country]["bacteria"].unique()))
        reasons.append(f"البكتيريا ({bacteria}) غير مسجلة لدولة {country}. المتاح: {avail_b}.")
    elif df[(df["country"] == country) & (df["bacteria"] == bacteria) & (df["antibiotic"] == antibiotic)].empty:
        avail_a = ", ".join(sorted(df[(df["country"] == country) & (df["bacteria"] == bacteria)]["antibiotic"].unique()))
        reasons.append(f"المضاد ({antibiotic}) غير متوفر لبكتيريا {bacteria} في {country}. المتاح: {avail_a}.")
    else:
        avail_y = ", ".join(map(str, sorted(df[(df["country"] == country) & (df["bacteria"] == bacteria) & (df["antibiotic"] == antibiotic)]["year"].unique())))
        reasons.append(f"السنة ({year}) غير متوفرة لهذه التركيبة. السنوات المتاحة: {avail_y}.")

    st.warning("لا توجد نتيجة مطابقة لهذه الاختيارات: " + " ".join(reasons))
else:
    value = selected["resistance_percent"].mean()
    st.metric(
        f"نسبة المقاومة المسجلة ({country} | {bacteria} | {antibiotic} | {year})",
        f"{value:.1f}%"
    )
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
        (df["country"] == country) &
        (df["bacteria"] == bacteria) &
        (df["antibiotic"] == antibiotic)
    ].groupby("year", as_index=False).agg(
        resistance_percent=("resistance_percent", "mean")
    ).sort_values("year")

    if history["year"].nunique() >= 2:
        st.line_chart(history.set_index("year")["resistance_percent"])
        st.dataframe(history, use_container_width=True, hide_index=True)
    elif history["year"].nunique() == 1:
        st.info("الملف يحتوي على سنة واحدة فقط لهذا الاختيار؛ نحتاج سنوات أخرى لإظهار اتجاه زمني.")
        st.dataframe(history, use_container_width=True, hide_index=True)
    else:
        st.info("لا توجد بيانات تاريخية مطابقة.")

# مقارنة الدول
with tab2:
    st.subheader("مقارنة الدول")
    country_data = df[
        (df["bacteria"] == bacteria) &
        (df["antibiotic"] == antibiotic) &
        (df["year"] == year)
    ].groupby("country", as_index=False).agg(
    resistance_percent=("resistance_percent", "mean")
    )
import os
import json
import shutil
import hashlib
from datetime import datetime, timezone
import requests
import pandas as pd

DATA_DIR = "data"
BACKUP_DIR = os.path.join(DATA_DIR, "backups")
VERIFIED_CSV_PATH = os.path.join(DATA_DIR, "who_glass_verified.csv")
METADATA_PATH = os.path.join(DATA_DIR, "metadata.json")

WHO_BASE_URL = "https://ghoapi.azureedge.net/api"
INDICATORS = {
    "AMR_INFECT_MRSA": {
        "Bacteria": "Staphylococcus aureus",
        "Antibiotic": "Methicillin (MRSA)",
    },
    "AMR_INFECT_ECOLI": {
        "Bacteria": "Escherichia coli",
        "Antibiotic": "Third-generation cephalosporins",
    },
}


def ensure_dirs():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(BACKUP_DIR, exist_ok=True)


def compute_hash(df: pd.DataFrame) -> str:
    csv_bytes = df.sort_values(by=list(df.columns)).to_csv(index=False).encode("utf-8")
    return hashlib.sha256(csv_bytes).hexdigest()


def fetch_country_map() -> dict:
    url = f"{WHO_BASE_URL}/DIMENSION/COUNTRY/DimensionValues"
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    items = resp.json().get("value", [])
    return {item["Code"]: item["Title"] for item in items if "Code" in item and "Title" in item}


def fetch_who_glass_data() -> tuple[bool, str]:
    """
    يسحب البيانات الرسمية المنشورة من واجهة WHO GHO OData API
    ويحتفظ بنسخة احتياطية قبل الاستبدال.
    """
    ensure_dirs()
    try:
        country_map = fetch_country_map()
        records = []

        for code, meta in INDICATORS.items():
            url = f"{WHO_BASE_URL}/{code}"
            resp = requests.get(url, timeout=45)
            resp.raise_for_status()
            rows = resp.json().get("value", [])

            for r in rows:
                spatial_type = r.get("SpatialDimType")
                if spatial_type != "COUNTRY":
                    continue
                iso3 = r.get("SpatialDim")
                year = r.get("TimeDim")
                val = r.get("NumericValue")
                if iso3 and year is not None and val is not None:
                    country_name = country_map.get(iso3, iso3)
                    records.append({
                        "Country": country_name,
                        "ISO3": iso3,
                        "Year": int(year),
                        "Bacteria": meta["Bacteria"],
                        "Antibiotic": meta["Antibiotic"],
                        "Resistance_Rate": round(float(val), 2),
                        "Source_Type": "Official_WHO_GLASS",
                    })

        if not records:
            return False, "لم تُرجع واجهة منظمة الصحة العالمية أي سجلات صالحة."

        new_df = pd.DataFrame(records).drop_duplicates(
            subset=["Country", "Year", "Bacteria", "Antibiotic"]
        )
        new_hash = compute_hash(new_df)

        old_hash = None
        if os.path.exists(METADATA_PATH):
            with open(METADATA_PATH, "r", encoding="utf-8") as f:
                old_meta = json.load(f)
                old_hash = old_meta.get("sha256")

        now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

        if old_hash == new_hash and os.path.exists(VERIFIED_CSV_PATH):
            meta_info = {
                "last_checked": now_str,
                "last_updated": old_meta.get("last_updated", now_str),
                "source_name": "WHO Global Health Observatory (GLASS / SDG 3.d.2 OData API)",
                "source_url": WHO_BASE_URL,
                "sha256": new_hash,
                "record_count": len(new_df),
                "status": "up_to_date",
            }
            with open(METADATA_PATH, "w", encoding="utf-8") as f:
                json.dump(meta_info, f, ensure_ascii=False, indent=2)
            return True, "البيانات محدثة بالفعل لأحدث إصدار من منظمة الصحة العالمية (WHO)."

        # حفظ نسخة احتياطية قبل الكتابة
        if os.path.exists(VERIFIED_CSV_PATH):
            ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(BACKUP_DIR, f"who_glass_backup_{ts}.csv")
            shutil.copy2(VERIFIED_CSV_PATH, backup_file)

        new_df.to_csv(VERIFIED_CSV_PATH, index=False, encoding="utf-8")

        meta_info = {
            "last_checked": now_str,
            "last_updated": now_str,
            "source_name": "WHO Global Health Observatory (GLASS / SDG 3.d.2 OData API)",
            "source_url": WHO_BASE_URL,
            "sha256": new_hash,
            "record_count": len(new_df),
            "status": "updated",
        }
        with open(METADATA_PATH, "w", encoding="utf-8") as f:
            json.dump(meta_info, f, ensure_ascii=False, indent=2)

        return True, f"تم تحديث البيانات بنجاح من WHO ({len(new_df)} سجل) وحفظ النسخة السابقة."

    except Exception as e:
        return False, f"تعذر الاتصال بواجهة WHO الرسمية: {str(e)}"


if __name__ == "__main__":
    ok, msg = fetch_who_glass_data()
    print(f"[{'OK' if ok else 'ERROR'}] {msg}")
