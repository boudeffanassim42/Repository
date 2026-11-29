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

st.title("تنقلات الموظفين")


def clean_str(val) -> str:
    if pd.isna(val):
        return ""
    return str(val).strip()


def find_col(df: pd.DataFrame, candidates: list[str], fallback_idx: int | None = None) -> str | None:
    for col in df.columns:
        c_clean = str(col).strip()
        for cand in candidates:
            if c_clean == cand or cand in c_clean:
                return col
    if fallback_idx is not None and 0 <= fallback_idx < len(df.columns):
        return df.columns[fallback_idx]
    return None


def run_movement(sheets_dict: dict) -> tuple[dict, pd.DataFrame]:
    updated = {k: v.copy() for k, v in sheets_dict.items()}

    # تحديد ورقة الموظفين والمؤسسات (مع تجاهل ورقة النتائج إن وُجدت)
    emp_key = next((k for k in updated if "الموظف" in k), None)
    inst_key = next((k for k in updated if "المؤسس" in k), None)

    reports_rows = []

    if emp_key is not None:
        df_emp = updated[emp_key].copy()

        col_num = find_col(df_emp, ["رقم"], 0)
        col_fname = find_col(df_emp, ["اللقب"], 1)
        col_lname = find_col(df_emp, ["الاسم"], 2)
        col_curr_inst = find_col(df_emp, ["المؤسسة الحالية"], 4)
        col_granted_inst = find_col(df_emp, ["المؤسسة الممنوحة"], 14)
        col_decision = find_col(df_emp, ["القرار", "الملاحظة"], 15)

        # حساب الأعمدة وتوليد تقرير كل مؤسسة
        outgoing_counts = {}
        incoming_counts = {}

        for _, row in df_emp.iterrows():
            emp_id = clean_str(row[col_num]) if col_num else ""
            full_name = " ".join(
                p for p in [
                    clean_str(row[col_fname]) if col_fname else "",
                    clean_str(row[col_lname]) if col_lname else "",
                ] if p
            ).strip()
            if not full_name:
                full_name = clean_str(row[col_lname]) if col_lname else ""

            curr_inst = clean_str(row[col_curr_inst]) if col_curr_inst else ""
            granted_inst = clean_str(row[col_granted_inst]) if col_granted_inst else ""
            decision = clean_str(row[col_decision]) if col_decision else ""

            if not curr_inst and not granted_inst and not full_name:
                continue

            # هل غادر المؤسسة الحالية إلى مؤسسة أخرى؟
            left_curr = bool(curr_inst and granted_inst and curr_inst != granted_inst)
            # هل التحق بالمؤسسة الممنوحة قادماً من مؤسسة أخرى؟
            arrived_granted = bool(granted_inst and curr_inst and granted_inst != curr_inst)

            if left_curr:
                outgoing_counts[curr_inst] = outgoing_counts.get(curr_inst, 0) + 1
            if arrived_granted:
                incoming_counts[granted_inst] = incoming_counts.get(granted_inst, 0) + 1

            # سجل الموظف في مؤسسته الحالية
            if curr_inst:
                if left_curr:
                    status_curr = "مغادر / محوّل"
                    dest_or_src = f"الوجهة: {granted_inst}"
                else:
                    status_curr = "مثبّت / مستقر"
                    dest_or_src = "في منصبه الأصلي"

                reports_rows.append({
                    "المؤسسة": curr_inst,
                    "رقم": emp_id,
                    "الموظف": full_name,
                    "الصفة في المؤسسة": status_curr,
                    "التفاصيل / الوجهة / المصدر": dest_or_src,
                    "القرار": decision,
                })

            # سجل الموظف المحوّل حديثاً في المؤسسة الممنوحة
            if arrived_granted:
                reports_rows.append({
                    "المؤسسة": granted_inst,
                    "رقم": emp_id,
                    "الموظف": full_name,
                    "الصفة في المؤسسة": "محوّل إليها حديثاً",
                    "التفاصيل / الوجهة / المصدر": f"قادم من: {curr_inst}",
                    "القرار": decision,
                })

        # تحديث جدول المؤسسات تلقائياً
        if inst_key is not None:
            df_inst = updated[inst_key].copy()
            col_inst_name = find_col(df_inst, ["المؤسسة"], 0)
            col_vacant = find_col(df_inst, ["شاغر"], 1)
            col_reserved = find_col(df_inst, ["محجوز"], 2)
            col_pot_vac = find_col(df_inst, ["محتمل الشغور"], 3)
            col_total = find_col(df_inst, ["المجموع"], 4)
            col_trans_to = find_col(df_inst, ["المناصب المحول إليها", "المحول إليها"], 5)

            if col_inst_name:
                for idx, i_row in df_inst.iterrows():
                    inst_name = clean_str(i_row[col_inst_name])
                    if not inst_name:
                        continue

                    pot_vac_val = outgoing_counts.get(inst_name, 0)
                    trans_to_val = incoming_counts.get(inst_name, 0)

                    if col_pot_vac:
                        df_inst.at[idx, col_pot_vac] = pot_vac_val
                    if col_trans_to:
                        df_inst.at[idx, col_trans_to] = trans_to_val

                    vac_val = pd.to_numeric(df_inst.at[idx, col_vacant], errors="coerce") if col_vacant else 0
                    res_val = pd.to_numeric(df_inst.at[idx, col_reserved], errors="coerce") if col_reserved else 0
                    vac_val = 0 if pd.isna(vac_val) else vac_val
                    res_val = 0 if pd.isna(res_val) else res_val

                    if col_total:
                        df_inst.at[idx, col_total] = vac_val + res_val + pot_vac_val

            updated[inst_key] = df_inst

    df_reports = pd.DataFrame(reports_rows)
    return updated, df_reports


uploaded_file = st.file_uploader(
    "اختر ملف الإكسل (.xlsx)",
    type=["xlsx", "xls"],
    key="main_excel_file",
)

if uploaded_file is not None:
    file_id = f"{uploaded_file.name}_{uploaded_file.size}"

    if st.session_state.get("loaded_file_id") != file_id:
        excel_file = pd.ExcelFile(uploaded_file)
        st.session_state.sheets_data = {
            name: pd.read_excel(excel_file, sheet_name=name)
            for name in excel_file.sheet_names
        }
        st.session_state.reports_df = pd.DataFrame()
        st.session_state.loaded_file_id = file_id

    if st.button("تشغيل الحركة", type="primary"):
        updated_sheets, df_rep = run_movement(st.session_state.sheets_data)
        st.session_state.sheets_data = updated_sheets
        st.session_state.reports_df = df_rep
        st.success("تم تشغيل الحركة وتحديث جدول المؤسسات وتوليد التقارير.")

    sheet_names = list(st.session_state.sheets_data.keys())
    has_reports = not st.session_state.reports_df.empty
    tab_titles = sheet_names + (["تقارير المؤسسات"] if has_reports else [])

    tabs = st.tabs(tab_titles)

    # تبويبات أوراق الإكسل مع التعديل المباشر
    for tab, name in zip(tabs[: len(sheet_names)], sheet_names):
        with tab:
            edited_df = st.data_editor(
                st.session_state.sheets_data[name],
                num_rows="dynamic",
                use_container_width=True,
                key=f"editor_{file_id}_{name}",
            )
            st.session_state.sheets_data[name] = edited_df

    # تبويب تقارير المؤسسات الشاملة
    if has_reports:
        with tabs[-1]:
            st.subheader("تقارير المؤسسات الشاملة")
            df_rep = st.session_state.reports_df
            inst_list = ["الكل"] + sorted(df_rep["المؤسسة"].dropna().unique().tolist())
            selected_inst = st.selectbox("اختر مؤسسة لعرض تقريرها الكامل", inst_list)

            if selected_inst == "الكل":
                st.dataframe(df_rep, use_container_width=True)
            else:
                filtered_rep = df_rep[df_rep["المؤسسة"] == selected_inst]
                st.dataframe(filtered_rep, use_container_width=True)

    # تصدير ملف الإكسل بعد التعديل (مع تضمين تقرير المؤسسات إن وُجد)
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for name, df_item in st.session_state.sheets_data.items():
            df_item.to_excel(writer, sheet_name=name[:31], index=False)
        if has_reports:
            st.session_state.reports_df.to_excel(writer, sheet_name="تقارير_المؤسسات", index=False)
    output.seek(0)

    st.download_button(
        label="تحميل ملف الإكسل بعد التعديل",
        data=output,
        file_name="الحركة_معدّل.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
