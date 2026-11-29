import pandas as pd
import streamlit as st

st.set_page_config(page_title="تنقلات الموظفين", layout="wide", initial_sidebar_state="expanded")
st.title("تنقلات الموظفين")

entered_password = st.text_input("أدخل الرقم السري للدخول", type="password").strip()
expected_password = st.secrets.get("app_password") or st.secrets.get("password") or ""

if not entered_password:
    st.warning("يرجى إدخال الرقم السري الصحيح للوصول إلى التطبيق.")
    st.stop()

if expected_password and entered_password != str(expected_password).strip():
    st.error("الرقم السري غير صحيح.")
    st.stop()

st.success("تم تأكيد كلمة المرور بنجاح")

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
