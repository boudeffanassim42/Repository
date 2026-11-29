import pandas as pd
import streamlit as st

st.set_page_config(page_title="تنقلات الموظفين", layout="wide")

uploaded_file = st.file_uploader("اختر ملف الإكسل (.xlsx)", type=["xlsx", "xls"])

if uploaded_file is not None:
    excel_file = pd.ExcelFile(uploaded_file)
    sheet_names = excel_file.sheet_names

    # إنشاء تبويب لكل ورقة عمل موجودة في الملف
    tabs = st.tabs(sheet_names)

    for tab, sheet_name in zip(tabs, sheet_names):
        with tab:
            df_sheet = pd.read_excel(excel_file, sheet_name=sheet_name)
            st.dataframe(df_sheet, use_container_width=True)
