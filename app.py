import io
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="ØªÙÙÙØ§Øª Ø§ÙÙÙØ¸ÙÙÙ",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 1. Ø§ÙØªØ­ÙÙ ÙÙ Ø§ÙØ±ÙÙ Ø§ÙØ³Ø±Ù ÙØ¥Ø®ÙØ§Ø¡ Ø´Ø§Ø´Ø© Ø§ÙØ¯Ø®ÙÙ Ø¨Ø¹Ø¯ Ø§ÙÙØ¬Ø§Ø­
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("ØªÙÙÙØ§Øª Ø§ÙÙÙØ¸ÙÙÙ")
    login_box = st.empty()
    with login_box.container():
        entered_password = st.text_input(
            "Ø£Ø¯Ø®Ù Ø§ÙØ±ÙÙ Ø§ÙØ³Ø±Ù ÙÙØ¯Ø®ÙÙ",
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
                st.error("Ø§ÙØ±ÙÙ Ø§ÙØ³Ø±Ù ØºÙØ± ØµØ­ÙØ­.")
        st.stop()

# 2. Ø¹ÙÙØ§Ù Ø§ÙØªØ•Ø¨ÙÙ Ø¨Ø¹Ø¯ Ø§ÙØ¯Ø®ÙÙ
st.title("ØªÙÙÙØ§Øª Ø§ÙÙÙØ¸ÙÙÙ")

# 3. ØªÙØ¹ÙÙ Ø±ÙØ¹ ÙÙÙÙÙ (Ø§ÙÙÙÙ Ø§ÙØ£Ø³Ø§Ø³Ù ÙÙÙÙ Ø§ÙÙØ¤Ø³Ø³Ø§Øª Ø£Ù Ø§ÙÙÙÙ Ø§ÙØ«Ø§ÙÙ)
col_f1, col_f2 = st.columns(2)
with col_f1:
    file_1 = st.file_uploader("Ø§ÙÙÙÙ Ø§ÙØ£ÙÙ (Ø§ÙØ­Ø±ÙØ© / Ø§ÙÙÙØ¸ÙÙÙ)", type=["xlsx", "xls"], key="file_1")
with col_f2:
    file_2 = st.file_uploader("Ø§ÙÙÙÙ Ø§ÙØ«Ø§ÙÙ (Ø§ÙÙØ¤Ø³Ø³Ø§Øª / ÙØ±Ø¬Ø¹ Ø¥Ø¶Ø§ÙÙ)", type=["xlsx", "xls"], key="file_2")

def run_movement(sheets_dict: dict) -> dict:
    # Ø¶Ø¹ ÙÙØ§ ÙÙØ•Ù Ø­Ø³Ø§Ø¨ Ø§ÙØ­Ø±ÙØ© Ø§ÙÙØ¹ÙÙ ÙØªØ­Ø¯ÙØ« ÙØ±ÙØ© Ø§ÙÙØªØ§Ø¦Ø¬
    return sheets_dict

if file_1 is not None:
    if "sheets_data" not in st.session_state or st.session_state.get("last_f1") != file_1.name:
        xl1 = pd.ExcelFile(file_1)
        data = {f"ÙÙÙ1 - {name}": pd.read_excel(xl1, sheet_name=name) for name in xl1.sheet_names}

        if file_2 is not None:
            xl2 = pd.ExcelFile(file_2)
            for name in xl2.sheet_names:
                data[f"ÙÙÙ2 - {name}"] = pd.read_excel(xl2, sheet_name=name)

        st.session_state.sheets_data = data
        st.session_state.last_f1 = file_1.name

    # 4. Ø²Ø± Ø§ÙØ­Ø±ÙØ© Ø¸Ø§ÙØ± ÙÙØ¨Ø§Ø´Ø±
    if st.button("ØªØ´ØºÙÙ Ø§ÙØ­Ø±ÙØ©", type="primary"):
        st.session_state.sheets_data = run_movement(st.session_state.sheets_data)
        st.success("ØªÙ ØªÙÙÙØ° Ø§ÙØ­Ø±ÙØ© ÙØªØ­Ø¯ÙØ« Ø§ÙØ¨ÙØ§ÙØ§Øª.")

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
        "ØªØ­ÙÙÙ Ø§ÙÙØªØ§Ø¦Ø¬ Ø¨ØµÙØºØ© Excel",
        data=output,
        file_name="ÙØªØ§Ø¦Ø¬_Ø§ÙØ­Ø±ÙØ©.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

