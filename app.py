import io
import pandas as pd
import streamlit as st

uploaded_file = st.file_uploader("اختر ملف الإكسل (.xlsx)", type=["xlsx", "xls"])

if uploaded_file is not None:
    excel_file = pd.ExcelFile(uploaded_file)
    sheet_names = excel_file.sheet_names
    edited_sheets = {}

    tabs = st.tabs(sheet_names)
    for tab, name in zip(tabs, sheet_names):
        with tab:
            df_sheet = pd.read_excel(excel_file, sheet_name=name)
            # إتاحة التعديل المباشر على خلايا الجدول
            edited_df = st.data_editor(
                df_sheet,
                num_rows="dynamic",
                use_container_width=True,
                key=f"editor_{name}",
            )
            edited_sheets[name] = edited_df

    # تحويل جميع الأوراق المعدّلة إلى ملف Excel قابل للتحميل
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        for name, df_ed in edited_sheets.items():
            df_ed.to_excel(writer, sheet_name=name, index=False)
    buffer.seek(0)

    st.download_button(
        label="تحميل ملف الإكسل بعد التعديل",
        data=buffer,
        file_name="الحركة_معدّل.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
