import streamlit as st
import os as _os
# Inject Banque Misr CSS theme
_css_path = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "heba.css")
with open(_css_path) as f:
    css = f.read()
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
# Inject Banque Misr header design using custom HTML and classes
st.markdown('''
<div class="page">
    <header class="header">
        <div class="logo">
            <img src="banque_misr_logo.png" alt="Banque Misr Logo" />
        </div>
        <div class="headings">
            <h1 class="title">إفادة بنكية – Banque Misr Statement</h1>
            <p class="subtitle">Official Banking Document • وثيقة رسمية صادرة من بنك مصر</p>
        </div>
    </header>
</div>
''', unsafe_allow_html=True)
import pandas as pd
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from io import BytesIO
import arabic_reshaper
from bidi.algorithm import get_display
from datetime import datetime
import random
import base64
import streamlit as st

# ===============================
# CONFIG
# ===============================
DATA_FILE = "data.xlsx"
UPLOADS_DIR = "uploads"
LOGO_PATH = "banque_misr_logo.png"
os.makedirs(UPLOADS_DIR, exist_ok=True)

# Register Arabic font
try:
    pdfmetrics.registerFont(TTFont('Arabic', 'arial.ttf'))
except:
    st.warning("⚠️ Arabic font not found. PDF may not display Arabic correctly.")

# ===============================
# NORMALIZE COLUMN NAMES
# ===============================
COLUMN_ALIASES = {
    "اسم العمليه": "اسم العملية",
    "اسم العملية": "اسم العملية",
    "اسم الشركة": "اسم الشركة",
    "موقف العمليه": "موقف العملية",
    "موقف العملية": "موقف العملية",
    "ملاحظات": "ملاحظات",
}

def normalize_columns(df):
    new_cols = {}
    for col in df.columns:
        col_clean = col.strip()
        if col_clean in COLUMN_ALIASES:
            new_cols[col] = COLUMN_ALIASES[col_clean]
        else:
            new_cols[col] = col_clean
    df = df.rename(columns=new_cols)
    return df

# ===============================
# LOAD DATA
# ===============================
@st.cache_data
def load_data():
    try:
        df = pd.read_excel(DATA_FILE, engine="openpyxl")
        df = normalize_columns(df)

        # Clean Arabic data
        arabic_cols = ['اسم العملية', 'اسم الشركة', 'موقف العملية', 'ملاحظات']
        for col in arabic_cols:
            if col in df.columns:
                df[col] = df[col].astype(str).str.strip()

        return df
    except Exception as e:
        st.error(f"❌ خطأ في تحميل الملف: {str(e)}")
        
        return pd.DataFrame()

# ===============================
# PDF GENERATION (ARABIC SUPPORT)
# ===============================
def format_arabic(text):
    """Format Arabic text for PDF"""
    if pd.isna(text):
        return ""
    try:
        reshaped = arabic_reshaper.reshape(str(text))
        return get_display(reshaped)
    except:
        return str(text)

def generate_pdf(row):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Receipt ID & Date
    receipt_id = f"BM-{random.randint(1000,9999)}"
    today = datetime.today().strftime("%Y-%m-%d")

    # ============ HEADER ============
    if os.path.exists(LOGO_PATH):
        c.drawImage(LOGO_PATH, 50, height - 120, width=80, height=80, mask='auto')

    try:
        c.setFont("Arabic", 18)
        c.drawCentredString(width/2, height - 50, format_arabic("بنك مصر"))
        c.setFont("Arabic", 14)
        c.drawCentredString(width/2, height - 80, format_arabic("فاتورة / إيصال معاملة"))
    except:
        c.setFont("Helvetica-Bold", 16)
        c.drawCentredString(width/2, height - 50, "Banque Misr")
        c.setFont("Helvetica", 12)
        c.drawCentredString(width/2, height - 70, "Transaction Receipt")

    # Receipt Info (top right)
    c.setFont("Helvetica", 10)
    c.drawRightString(width - 50, height - 60, f"Receipt No: {receipt_id}")
    c.drawRightString(width - 50, height - 75, f"Date: {today}")

    # ============ CONTENT BOX ============
    y_position = height - 150
    box_margin = 40
    c.roundRect(box_margin, 100, width - 2*box_margin, y_position - 80, 10, stroke=1, fill=0)

    # Add fields inside the box
    y = y_position - 20
    for col, val in row.items():
        if pd.isna(val):
            continue

        try:
            c.setFont("Arabic", 12)
            col_text = format_arabic(col)
            val_text = format_arabic(val)
            c.drawRightString(width - box_margin - 20, y, f"{col_text}: {val_text}")
        except:
            c.setFont("Helvetica", 12)
            c.drawRightString(width - box_margin - 20, y, f"{col}: {val}")

        y -= 25
        if y < 120:
            c.showPage()
            y = height - 100

    # ============ FOOTER ============
    c.setFont("Arabic", 12)
    c.drawString(60, 80, format_arabic("توقيع الموظف: ______________"))
    c.drawRightString(width - 60, 80, format_arabic("شكراً لتعاملكم مع بنك مصر"))

    c.save()
    buffer.seek(0)
    return buffer

# ===============================
# STREAMLIT APP (ARABIC UI)
# ===============================
st.set_page_config(page_title="نظام المتابعة - بنك مصر", layout="centered")



if "page" not in st.session_state:
    st.session_state.page = "start"
if "selected_operation" not in st.session_state:
    st.session_state.selected_operation = None

df = load_data()

# Page 1
if st.session_state.page == "start":
    st.title("مرحباً بكم في نظام المتابعة - بنك مصر")
    if st.button("بدء"):
        st.session_state.page = "operation_selection"
        st.rerun()

# Page 2
elif st.session_state.page == "operation_selection" and not df.empty:
    st.header("اختر العملية")
    operations = df['اسم العملية'].dropna().unique().tolist()

    st.session_state.selected_operation = st.selectbox(
        "اسم العملية:",
        operations,
        index=None
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("رجوع"):
            st.session_state.page = "start"
            st.rerun()
    with col2:
        if st.button("التالي") and st.session_state.selected_operation:
            st.session_state.page = "operation_details"
            st.rerun()

# Page 3
elif st.session_state.page == "operation_details" and not df.empty:
    st.header("تفاصيل العملية")

    operation_data = df[df['اسم العملية'] == st.session_state.selected_operation].iloc[0]

    cols_to_show = [
        'اسم العملية', 'اسم الشركة', 'قيمة الاسناد', 'مدة التنفيذ',
        'تسليم الموقع \\ توريد', 'تاريخ الانتهاء المتوقع',
        'وجود الاستشاري', 'المهندس المسئول', 'موقف العملية', 'ملاحظات'
    ]

    for col in cols_to_show:
        if col in operation_data:
            st.write(f"**{col}**: {operation_data[col]}")

    # ==========================
    # FILES SECTION
    # ==========================
    st.subheader("📂 المستندات المرفقة")

    # Create folder for the operation
    operation_folder = os.path.join(UPLOADS_DIR, st.session_state.selected_operation)
    os.makedirs(operation_folder, exist_ok=True)

    # Show existing files
    files = os.listdir(operation_folder)
    if files:
        st.write("### الملفات الحالية:")
        for f in files:
            file_path = os.path.join(operation_folder, f)

            if f.lower().endswith(".pdf"):
                # Preview PDF
                st.write(f"📄 {f}")
                with open(file_path, "rb") as pdf_file:
                    base64_pdf = base64.b64encode(pdf_file.read()).decode('utf-8')
                pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="700" height="500" type="application/pdf"></iframe>'
                st.markdown(pdf_display, unsafe_allow_html=True)

            elif f.lower().endswith((".png", ".jpg", ".jpeg")):
                # Preview image
                st.write(f"🖼️ {f}")
                st.image(file_path, use_column_width=True)

            else:
                st.write(f"📎 {f} (لا يمكن عرض هذا النوع من الملفات)")
    else:
        st.info("لا يوجد ملفات حالياً")

    # File upload
    uploaded_file = st.file_uploader("➕ إرفاق مستند", type=['pdf', 'jpg', 'png'])
    if uploaded_file:
        file_path = os.path.join(operation_folder, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        st.success("✅ تم حفظ الملف بنجاح")
        st.rerun()

    # PDF report
    st.subheader("إنشاء إيصال / فاتورة")
    if st.button("تحميل التقرير PDF"):
        pdf = generate_pdf(operation_data)
        st.download_button(
            label="تنزيل الفاتورة",
            data=pdf,
            file_name=f"فاتورة_{st.session_state.selected_operation}.pdf",
            mime="application/pdf"
        )

    if st.button("العودة للقائمة الرئيسية"):
        st.session_state.page = "start"
        st.rerun()