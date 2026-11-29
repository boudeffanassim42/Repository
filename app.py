import io
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="تنقلات الموظفين",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 1. التحقق من الرقم السري وإخفاء شاشة الدخول بعد النجاح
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

# 2. عنوان التطبيق بعد الدخول
st.title("تنقلات الموظفين")

# 3. تفعيل رفع ملفين (الملف الأساسي وملف المؤسسات أو الملف الثاني)
col_f1, col_f2 = st.columns(2)
with col_f1:
    file_1 = st.file_uploader("الملف الأول (الحركة / الموظفون)", type=["xlsx", "xls"], key="file_1")
with col_f2:
    file_2 = st.file_uploader("الملف الثاني (المؤسسات / مرجع إضافي)", type=["xlsx", "xls"], key="file_2")

def run_movement(sheets_dict: dict) -> dict:
    # ضع هنا منطق حساب الحركة الفعلي وتحديث ورقة النتائج
    return sheets_dict

if file_1 is not None:
    if "sheets_data" not in st.session_state or st.session_state.get("last_f1") != file_1.name:
        xl1 = pd.ExcelFile(file_1)
        data = {f"ملف1 - {name}": pd.read_excel(xl1, sheet_name=name) for name in xl1.sheet_names}

        if file_2 is not None:
            xl2 = pd.ExcelFile(file_2)
            for name in xl2.sheet_names:
                data[f"ملف2 - {name}"] = pd.read_excel(xl2, sheet_name=name)

        st.session_state.sheets_data = data
        st.session_state.last_f1 = file_1.name

    # 4. زر الحركة ظاهر ومباشر
    if st.button("تشغيل الحركة", type="primary"):
        st.session_state.sheets_data = run_movement(st.session_state.sheets_data)
        st.success("تم تنفيذ الحركة وتحديث البيانات.")

    sheet_names = list(st.session_state.sheets_data.keys())
    tabs = st.tabs(sheet_names)
    for tab, name in zip(tabs, sheet_names):
        with tab:
            edited = st.data_editor(
                st.session_state.sheets_data[name],
                num_rows="dynamic",
                use_container_width=True,
                key=f"ed_{name}",
            )
            st.session_state.sheets_data[name] = edited

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for name, df_item in st.session_state.sheets_data.items():
            df_item.to_excel(writer, sheet_name=name[:31], index=False)
    output.seek(0)

    st.download_button(
        "تحميل النتائج بصيغة Excel",
        data=output,
        file_name="نتائج_الحركة.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
