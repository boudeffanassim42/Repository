import io
import os
import re
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="تنقلات الموظفين",
    layout="wide",
    initial_sidebar_state="expanded",
)


def find_header_image() -> tuple[str, str, str] | None:
    base_dir = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else "."
    search_dirs = [".", base_dir, "assets", os.path.join(base_dir, "assets")]

    exact_names = [
        "sunset-forest.jpg.webp",
        "sunset-forest.webp",
        "sunset-forest.jpg",
        "sunset-forest.jpeg",
        "sunset-forest.png",
        "sunset_forest.jpg.webp",
        "sunset_forest.webp",
        "sunset_forest.jpg",
        "sunset_forest.jpeg",
        "sunset_forest.png",
    ]

    candidates = []
    for d in search_dirs:
        for n in exact_names:
            candidates.append(os.path.join(d, n))

    found_path = next((p for p in candidates if os.path.exists(p) and os.path.isfile(p)), None)

    if not found_path:
        img_exts = (".webp", ".jpg", ".jpeg", ".png")
        for d in search_dirs:
            if os.path.isdir(d):
                try:
                    for fname in sorted(os.listdir(d)):
                        low = fname.lower()
                        if low.endswith(img_exts) and ("sunset" in low or "forest" in low):
                            full_p = os.path.join(d, fname)
                            if os.path.isfile(full_p):
                                found_path = full_p
                                break
                except Exception:
                    pass
            if found_path:
                break

    if not found_path:
        return None

    import base64

    with open(found_path, "rb") as img_file:
        encoded_img = base64.b64encode(img_file.read()).decode("utf-8")

    low_name = os.path.basename(found_path).lower()
    if low_name.endswith(".webp"):
        mime_type = "image/webp"
    elif low_name.endswith(".png"):
        mime_type = "image/png"
    else:
        mime_type = "image/jpeg"

    return mime_type, encoded_img, found_path


def apply_login_backdrop(overlay_opacity: float = 0.52):
    img_data = find_header_image()
    if not img_data:
        return

    mime_type, encoded_img, _ = img_data
    st.markdown(
        f"""
        <style>
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"],
        [data-testid="stBottom"] {{
            background: transparent !important;
        }}
        .bg-photo-layer {{
            position: fixed;
            inset: 0;
            width: 100vw;
            height: 100vh;
            object-fit: cover;
            object-position: center;
            z-index: -2;
            pointer-events: none;
        }}
        .bg-dark-scrim {{
            position: fixed;
            inset: 0;
            width: 100vw;
            height: 100vh;
            background: rgba(15, 23, 42, {overlay_opacity});
            z-index: -1;
            pointer-events: none;
        }}
        [data-testid="stForm"] {{
            background: rgba(15, 23, 42, 0.72);
            padding: 20px 22px;
            border-radius: 12px;
            border: 1px solid rgba(255, 255, 255, 0.18);
        }}
        </style>
        <img class="bg-photo-layer" src="data:{mime_type};base64,{encoded_img}" alt="خلفية الطبيعة" />
        <div class="bg-dark-scrim"></div>
        """,
        unsafe_allow_html=True,
    )


def render_styled_header(
    title: str = "تنقلات الموظفين",
    subtitle: str = "منظومة متابعة الحركة وتقارير المؤسسات",
):
    img_data = find_header_image()
    if img_data:
        mime_type, encoded_img, _ = img_data
        bg_css = (
            f"background-image: linear-gradient(rgba(15, 23, 42, 0.55), rgba(15, 23, 42, 0.55)), "
            f"url('data:{mime_type};base64,{encoded_img}');"
            "background-size: cover;"
            "background-position: center;"
        )
    else:
        bg_css = "background: linear-gradient(135deg, #2c3e50 0%, #8e5430 100%);"

    st.markdown(
        f"""
        <style>
        .app-hero-banner {{
            {bg_css}
            padding: 26px 30px;
            border-radius: 14px;
            margin-bottom: 20px;
            box-shadow: 0 4px 16px rgba(0, 0, 0, 0.14);
            border: 1px solid rgba(255, 255, 255, 0.18);
        }}
        .app-hero-banner h1 {{
            margin: 0;
            font-size: 2rem;
            font-weight: 700;
            color: #ffffff !important;
            text-shadow: 0 2px 6px rgba(0, 0, 0, 0.45);
        }}
        .app-hero-banner p {{
            margin: 6px 0 0 0;
            font-size: 1rem;
            color: #f8fafc !important;
            text-shadow: 0 1px 4px rgba(0, 0, 0, 0.45);
        }}
        </style>
        <div class="app-hero-banner">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    apply_login_backdrop(overlay_opacity=0.48)
    render_styled_header(
        title="تنقلات الموظفين",
        subtitle="يرجى إدخال الرقم السري للمتابعة",
    )
    login_box = st.empty()
    with login_box.container():
        with st.form("login_form", clear_on_submit=True):
            entered_password = st.text_input(
                "أدخل الرقم السري للدخول",
                value="",
                type="password",
                autocomplete="new-password",
            ).strip()
            submitted = st.form_submit_button("دخول", type="primary")

        expected_password = str(
            st.secrets.get("app_password") or st.secrets.get("password") or ""
        ).strip()

        if submitted:
            if not entered_password:
                st.warning("يرجى إدخال الرقم السري.")
            elif not expected_password or entered_password == expected_password:
                st.session_state.authenticated = True
                entered_password = ""
                login_box.empty()
                st.rerun()
            else:
                st.error("الرقم السري غير صحيح.")
    st.stop()

with st.sidebar:
    st.markdown("### الجلسة")
    if st.button("تسجيل الخروج", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.pop("sheets_data", None)
        st.session_state.pop("reports_df", None)
        st.session_state.pop("loaded_file_id", None)
        st.session_state.pop("run_summary", None)
        st.rerun()

render_styled_header()


def clean_str(val) -> str:
    if pd.isna(val):
        return ""
    s = str(val).strip()
    s = re.sub(r"\s+", " ", s)
    return s


def norm_key(val: str) -> str:
    """تطبيع النص للمطابقة الذكية دون تغيير النص الأصلي المعروض"""
    s = clean_str(val).lower()
    s = re.sub(r"[\u064b-\u065f\u0670]", "", s)
    s = re.sub(r"[إأآا]", "ا", s)
    s = re.sub(r"ى", "ي", s)
    s = re.sub(r"ة", "ه", s)
    s = re.sub(r"ؤ", "و", s)
    s = re.sub(r"ئ", "ي", s)
    return s


def find_col(
    df: pd.DataFrame,
    candidates: list[str],
    fallback_idx: int | None = None,
    exclude_cols: set[str] | None = None,
) -> str | None:
    excluded = exclude_cols or set()
    for col in df.columns:
        if col in excluded:
            continue
        c_norm = norm_key(col)
        for cand in candidates:
            cand_norm = norm_key(cand)
            if c_norm == cand_norm or cand_norm in c_norm:
                return col
    if fallback_idx is not None and 0 <= fallback_idx < len(df.columns):
        fb_col = df.columns[fallback_idx]
        if fb_col not in excluded:
            return fb_col
    return None


def to_num(val) -> float:
    num = pd.to_numeric(val, errors="coerce")
    return 0.0 if pd.isna(num) else float(num)


def parse_rank_value(val) -> tuple[int, float, str]:
    """تحويل قيمة معيار الترتيب إلى مفتاح فرز منظم (رقم صحيح، رقم عشري، أو نص)"""
    s = clean_str(val)
    if not s:
        return (2, float("inf"), "")
    num = pd.to_numeric(s, errors="coerce")
    if not pd.isna(num):
        return (0, float(num), s)
    match = re.search(r"-?\d+(?:\.\d+)?", s)
    if match:
        return (0, float(match.group(0)), s)
    return (1, float("inf"), norm_key(s))


def format_num(val: float) -> int | float:
    return int(val) if float(val).is_integer() else round(float(val), 2)


def sort_employees_by_rank(df_emp: pd.DataFrame, rank_col: str | None) -> pd.DataFrame:
    if df_emp.empty or not rank_col or rank_col not in df_emp.columns:
        return df_emp.copy()

    work = df_emp.copy()
    parsed = work[rank_col].apply(parse_rank_value)
    work["_r_grp"] = parsed.apply(lambda x: x[0])
    work["_r_num"] = parsed.apply(lambda x: x[1])
    work["_r_txt"] = parsed.apply(lambda x: x[2])

    work = work.sort_values(
        by=["_r_grp", "_r_num", "_r_txt"],
        ascending=[True, True, True],
        kind="mergesort",
    ).drop(columns=["_r_grp", "_r_num", "_r_txt"]).reset_index(drop=True)
    return work


def run_movement(sheets_dict: dict) -> tuple[dict, pd.DataFrame, dict]:
    updated = {k: v.copy() for k, v in sheets_dict.items() if norm_key(k) != "النتائج"}

    emp_key = next((k for k in updated if "موظف" in norm_key(k)), None)
    inst_key = next((k for k in updated if "مؤسس" in norm_key(k)), None)

    reports_rows = []
    outgoing_by_norm = {}
    incoming_by_norm = {}

    summary = {
        "curr_col": None,
        "granted_col": None,
        "rank_col": None,
        "moved": 0,
        "stable": 0,
    }

    if emp_key is not None:
        df_emp = updated[emp_key].copy()

        col_num = find_col(df_emp, ["رقم"], 0)
        col_fname = find_col(df_emp, ["اللقب"], 1)
        col_lname = find_col(df_emp, ["الاسم"], 2)
        col_rank = find_col(
            df_emp,
            ["الترتيب", "ترتيب", "رتبة الترتيب", "مرتبة"],
            fallback_idx=None,
        )
        col_curr_inst = find_col(
            df_emp,
            ["المؤسسة الحالية", "المؤسسه الحاليه", "الحالية"],
            4,
        )
        col_granted_inst = find_col(
            df_emp,
            ["المؤسسة الممنوحة", "المؤسسه الممنوحه", "الممنوحة"],
            14,
            exclude_cols={col_curr_inst} if col_curr_inst else set(),
        )
        col_decision = find_col(df_emp, ["القرار", "الملاحظة"], 15)

        df_emp = sort_employees_by_rank(df_emp, col_rank)
        updated[emp_key] = df_emp

        summary["curr_col"] = str(col_curr_inst)
        summary["granted_col"] = str(col_granted_inst)
        summary["rank_col"] = str(col_rank) if col_rank else "غير موجود (بقي الترتيب الأصلي)"

        for order_idx, (_, row) in enumerate(df_emp.iterrows()):
            emp_id = clean_str(row[col_num]) if col_num else ""
            rank_val = clean_str(row[col_rank]) if col_rank else ""
            full_name = " ".join(
                p for p in [
                    clean_str(row[col_fname]) if col_fname else "",
                    clean_str(row[col_lname]) if col_lname else "",
                ] if p
            ).strip()
            if not full_name and col_lname:
                full_name = clean_str(row[col_lname])

            curr_inst = clean_str(row[col_curr_inst]) if col_curr_inst else ""
            granted_inst = clean_str(row[col_granted_inst]) if col_granted_inst else ""
            decision = clean_str(row[col_decision]) if col_decision else ""

            if not curr_inst and not granted_inst and not full_name:
                continue

            curr_norm = norm_key(curr_inst)
            granted_norm = norm_key(granted_inst)

            has_moved = bool(curr_norm and granted_norm and curr_norm != granted_norm)

            if has_moved:
                summary["moved"] += 1
                outgoing_by_norm[curr_norm] = outgoing_by_norm.get(curr_norm, 0) + 1
                incoming_by_norm[granted_norm] = incoming_by_norm.get(granted_norm, 0) + 1
            elif curr_norm:
                summary["stable"] += 1

            rank_sort_key = parse_rank_value(rank_val) if col_rank else (1, float(order_idx), "")

            if curr_inst:
                if has_moved:
                    status_curr = "مغادر / محوّل"
                    relation_info = f"الوجهة: {granted_inst}"
                else:
                    status_curr = "مثبّت / مستقر"
                    relation_info = "في منصبه الأصلي"

                reports_rows.append({
                    "المؤسسة": curr_inst,
                    "_inst_norm": curr_norm,
                    "_rank_grp": rank_sort_key[0],
                    "_rank_num": rank_sort_key[1],
                    "_rank_txt": rank_sort_key[2],
                    "_seq": order_idx,
                    "الترتيب": rank_val if col_rank else (order_idx + 1),
                    "رقم": emp_id,
                    "الموظف": full_name,
                    "الصفة في المؤسسة": status_curr,
                    "الوجهة / المصدر": relation_info,
                    "القرار": decision,
                })

            if has_moved and granted_inst:
                status_arr = "محوّل إليها حديثاً"
                reports_rows.append({
                    "المؤسسة": granted_inst,
                    "_inst_norm": granted_norm,
                    "_rank_grp": rank_sort_key[0],
                    "_rank_num": rank_sort_key[1],
                    "_rank_txt": rank_sort_key[2],
                    "_seq": order_idx,
                    "الترتيب": rank_val if col_rank else (order_idx + 1),
                    "رقم": emp_id,
                    "الموظف": full_name,
                    "الصفة في المؤسسة": status_arr,
                    "الوجهة / المصدر": f"قادم من: {curr_inst}",
                    "القرار": decision,
                })

        if inst_key is not None:
            df_inst = updated[inst_key].copy()
            col_inst_name = find_col(df_inst, ["المؤسسة", "المؤسسه"], 0)
            col_vacant = find_col(df_inst, ["شاغر"], 1)
            col_reserved = find_col(df_inst, ["محجوز"], 2)
            col_pot_vac = find_col(df_inst, ["محتمل الشغور"], 3)
            col_total = find_col(df_inst, ["المجموع"], 4)
            col_trans_to = find_col(df_inst, ["المناصب المحول إليها", "المحول إليها"], 5)

            combined_col_name = "مجموع العمودين الأخيرين"
            if combined_col_name not in df_inst.columns:
                df_inst[combined_col_name] = 0

            if col_inst_name:
                for idx, i_row in df_inst.iterrows():
                    inst_name = clean_str(i_row[col_inst_name])
                    if not inst_name:
                        continue

                    i_norm = norm_key(inst_name)
                    pot_vac_val = int(outgoing_by_norm.get(i_norm, 0))
                    trans_to_val = int(incoming_by_norm.get(i_norm, 0))

                    if col_pot_vac:
                        df_inst.at[idx, col_pot_vac] = pot_vac_val
                    if col_trans_to:
                        df_inst.at[idx, col_trans_to] = trans_to_val

                    vac_val = to_num(df_inst.at[idx, col_vacant]) if col_vacant else 0.0
                    res_val = to_num(df_inst.at[idx, col_reserved]) if col_reserved else 0.0
                    total_num = vac_val + res_val + pot_vac_val

                    if col_total:
                        df_inst.at[idx, col_total] = format_num(total_num)

                    candidate_cols = [c for c in df_inst.columns if c != combined_col_name]
                    if len(candidate_cols) >= 2:
                        second_last_col = candidate_cols[-2]
                        last_col = candidate_cols[-1]
                        val_a = to_num(df_inst.at[idx, second_last_col])
                        val_b = to_num(df_inst.at[idx, last_col])
                        df_inst.at[idx, combined_col_name] = format_num(val_a + val_b)

            updated[inst_key] = df_inst

    df_reports = pd.DataFrame(reports_rows)
    if not df_reports.empty:
        df_reports = df_reports.sort_values(
            by=["_rank_grp", "_rank_num", "_rank_txt", "_seq"],
            ascending=[True, True, True, True],
            kind="mergesort",
        ).reset_index(drop=True)

    return updated, df_reports, summary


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
            if norm_key(name) != "النتائج"
        }
        st.session_state.reports_df = pd.DataFrame()
        st.session_state.run_summary = {}
        st.session_state.loaded_file_id = file_id

    if st.button("تشغيل الحركة", type="primary"):
        updated_sheets, df_rep, summ = run_movement(st.session_state.sheets_data)
        st.session_state.sheets_data = updated_sheets
        st.session_state.reports_df = df_rep
        st.session_state.run_summary = summ
        st.success(
            f"تم تشغيل الحركة والترتيب — معيار الترتيب: ({summ.get('rank_col')}) | "
            f"المحوّلون: {summ.get('moved', 0)} | المثبّتون: {summ.get('stable', 0)} | "
            f"عمود الحالية: ({summ.get('curr_col')}) | عمود الممنوحة: ({summ.get('granted_col')})"
        )

    sheet_names = list(st.session_state.sheets_data.keys())
    has_reports = not st.session_state.reports_df.empty
    tab_titles = sheet_names + (["تقارير المؤسسات"] if has_reports else [])

    tabs = st.tabs(tab_titles)

    for tab, name in zip(tabs[: len(sheet_names)], sheet_names):
        with tab:
            edited_df = st.data_editor(
                st.session_state.sheets_data[name],
                num_rows="dynamic",
                use_container_width=True,
                key=f"editor_{file_id}_{name}",
            )
            st.session_state.sheets_data[name] = edited_df

    if has_reports:
        with tabs[-1]:
            st.subheader("تقارير المؤسسات الشاملة")
            df_rep = st.session_state.reports_df.copy()

            c_filter, c_order = st.columns([3, 1])
            with c_filter:
                inst_options = ["الكل"] + sorted(df_rep["المؤسسة"].dropna().unique().tolist())
                selected_inst = st.selectbox("اختر مؤسسة لعرض تقريرها الكامل", inst_options)
            with c_order:
                sort_dir = st.selectbox("اتجاه معيار الترتيب", ["تصاعدي (1 ← ...)", "تنازلي"])

            if selected_inst == "الكل":
                scoped_df = df_rep.copy()
            else:
                sel_norm = norm_key(selected_inst)
                scoped_df = df_rep[df_rep["_inst_norm"] == sel_norm].copy()

            is_asc = sort_dir.startswith("تصاعدي")
            if "_rank_grp" in scoped_df.columns:
                scoped_df = scoped_df.sort_values(
                    by=["_rank_grp", "_rank_num", "_rank_txt", "_seq"],
                    ascending=[is_asc, is_asc, is_asc, is_asc],
                    kind="mergesort",
                ).reset_index(drop=True)

            stable_count = int((scoped_df["الصفة في المؤسسة"] == "مثبّت / مستقر").sum())
            outgoing_count = int((scoped_df["الصفة في المؤسسة"] == "مغادر / محوّل").sum())
            incoming_count = int((scoped_df["الصفة في المؤسسة"] == "محوّل إليها حديثاً").sum())

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("إجمالي السجلات", len(scoped_df))
            m2.metric("المثبّتون / المستقرون", stable_count)
            m3.metric("المغادرون / المحوّلون", outgoing_count)
            m4.metric("المحوّلون إليها حديثاً", incoming_count)

            view_df = scoped_df.drop(
                columns=["_inst_norm", "_rank_grp", "_rank_num", "_rank_txt", "_seq"],
                errors="ignore",
            )
            st.dataframe(view_df, use_container_width=True)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for name, df_item in st.session_state.sheets_data.items():
            df_item.to_excel(writer, sheet_name=name[:31], index=False)
        if has_reports:
            export_rep = st.session_state.reports_df.drop(
                columns=["_inst_norm", "_rank_grp", "_rank_num", "_rank_txt", "_seq"],
                errors="ignore",
            )
            export_rep.to_excel(writer, sheet_name="تقارير_المؤسسات", index=False)
    output.seek(0)

    st.download_button(
        label="تحميل ملف الإكسل بعد التعديل",
        data=output,
        file_name="الحركة_معدّل.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
