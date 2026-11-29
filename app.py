import pandas as pd
import streamlit as st

st.set_page_config(page_title="تنقلات الموظفين", layout="wide", initial_sidebar_state="expanded")

# 1. اسم التطبيق
st.title("تنقلات الموظفين")

# 2. الحماية الخارجية بالرقم السري
PASSWORD = "1234"  # غيّر الرقم السري إلى رقمك الفعلي أو اجلبه من st.secrets
entered_password = st.text_input("أدخل الرقم السري للدخول", type="password")

if entered_password != PASSWORD:
    st.warning("يرجى إدخال الرقم السري الصحيح للوصول إلى التطبيق.")
    st.stop()

st.success("تم تأكيد كلمة المرور بنجاح")

# 3. رفع ملف الإكسل وعرض جميع الأوراق
uploaded_file = st.file_uploader("اختر ملف الإكسل (.xlsx)", type=["xlsx", "xls"])

if uploaded_file is not None:
    excel_file = pd.ExcelFile(uploaded_file)
    sheet_names = excel_file.sheet_names
    st.info(f"ورقات العمل المكتشفة في الملف: {', '.join(sheet_names)}")

    tabs = st.tabs(sheet_names)
    for tab, sheet_name in zip(tabs, sheet_names):
        with tab:
            df_sheet = pd.read_excel(excel_file, sheet_name=sheet_name)
            st.dataframe(df_sheet, use_container_width=True)
