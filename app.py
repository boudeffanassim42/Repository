import io
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="تنقلات الموظفين",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 1. التحقق بالرقم السري فقط وإخفاء شاشة الدخول بعد النجاح
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("تنقلات الموظفين")
    login_box = st.empty()
    with login_box.container():
        entered_password = st.text_input(
            "أدخل الرقم السري للدخول",
            type="password",
            key="pwd_input",
        ).strip()
        expected_password = str(
            st.secrets.get("app_password") or st.secrets.get("password") or ""
        ).strip()

        if entered_password:
            if not expected_password or entered_password == expected_password:
                st.session_state.authenticated = True
                login_box.empty()
                st.rerun()
            else:
                st.error("الرقم السري غير صحيح.")
        st.stop()

# 2. العنوان ورفع ملف الإكسل الأساسي فقط
st.title("تنقلات الموظفين")

uploaded_file = st.file_uploader(
    "اختر ملف الإكسل (.xlsx)",
    type=["xlsx", "xls"],
    key="main_excel_file",
)


def run_movement(sheets_dict: dict) -> dict:
    # ضع هنا منطق حساب الحركة الفعلي وتحديث ورقة النتائج
    return sheets_dict


if uploaded_file is not None:
    file_id = f"{uploaded_file.name}_{uploaded_file.size}"

    if st.session_state.get("loaded_file_id") != file_id:
        excel_file = pd.ExcelFile(uploaded_file)
        st.session_state.sheets_data = {
            name: pd.read_excel(excel_file, sheet_name=name)
            for name in excel_file.sheet_names
        }
        st.session_state.loaded_file_id = file_id

    # 3. زر تشغيل الحركة
    if st.button("تشغيل الحركة", type="primary"):
        st.session_state.sheets_data = run_movement(st.session_state.sheets_data)
        st.success("تم تنفيذ الحركة وتحديث البيانات.")

    # 4. عرض جميع الأوراق والتعديل المباشر
    sheet_names = list(st.session_state.sheets_data.keys())
    tabs = st.tabs(sheet_names)
    for tab, name in zip(tabs, sheet_names):
        with tab:
            edited_df = st.data_editor(
                st.session_state.sheets_data[name],
                num_rows="dynamic",
                use_container_width=True,
                key=f"editor_{file_id}_{name}",
            )
            st.session_state.sheets_data[name] = edited_df

    # 5. تحميل ملف الإكسل بعد التعديل
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for name, df_item in st.session_state.sheets_data.items():
            df_item.to_excel(writer, sheet_name=name[:31], index=False)
    output.seek(0)

    st.download_button(
        label="تحميل ملف الإكسل بعد التعديل",
        data=output,
        file_name="الحركة_معدّل.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

