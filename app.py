import base64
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

if "run_count" not in st.session_state:
    st.session_state.run_count = 0

if "last_summary" not in st.session_state:
    st.session_state.last_summary = None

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
        st.session_state.last_summary = None
        st.session_state.run_count = 0
        st.rerun()

render_styled_header()


def clean_str(val) -> str:
    if pd.isna(val):
        return ""
    s = str(val).strip()
    if s.lower() in ("none", "nan", "nat"):
        return ""
    s = re.sub(r"\s+", " ", s)
    return s


def norm_key(val: str) -> str:
    """تطبيع النص للمطابقة الدقيقة دون تغيير النص الأصلي المعروض"""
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


def find_choice_cols(
    df: pd.DataFrame,
    exclude_cols: set[str] | None = None,
    max_choices: int = 5,
) -> list[str]:
    """اكتشاف أعمدة الخيارات حتى 5 خيارات بالترتيب"""
    excluded = exclude_cols or set()
    numbered: dict[int, str] = {}
    unnumbered: list[str] = []

    for col in df.columns:
        if col in excluded:
            continue
        cn = norm_key(col)
        if any(k in cn for k in ["خيار", "اختيار", "رغبه", "رغبة", "مطلوبه", "مطلوبة"]):
            num_match = re.search(r"\b([1-5])\b", cn) or re.search(r"([1-5])", cn)
            if num_match:
                idx_num = int(num_match.group(1))
                if idx_num not in numbered:
                    numbered[idx_num] = col
            else:
                unnumbered.append(col)

    ordered: list[str] = [numbered[i] for i in sorted(numbered.keys()) if 1 <= i <= max_choices]
    for col in unnumbered:
        if len(ordered) >= max_choices:
            break
        if col not in ordered:
            ordered.append(col)

    return ordered[:max_choices]


def to_num(val) -> float:
    if pd.isna(val):
        return 0.0
    s = str(val).strip().replace(",", ".")
    s = re.sub(r"[^\d.\-]", "", s)
    num = pd.to_numeric(s, errors="coerce")
    return 0.0 if pd.isna(num) else float(num)


def format_num(val: float) -> int | float:
    return int(val) if float(val).is_integer() else round(float(val), 2)


def parse_total_score(val) -> tuple[int, float]:
    """استخراج المجموع للفرز من الأعلى إلى الأدنى"""
    s = clean_str(val)
    if not s:
        return (1, 0.0)
    s_clean = s.replace(",", ".")
    match = re.search(r"-?\d+(?:\.\d+)?", s_clean)
    if not match:
        return (1, 0.0)
    num = pd.to_numeric(match.group(0), errors="coerce")
    if pd.isna(num):
        return (1, 0.0)
    return (0, -float(num))


def parse_age_key(age_val, birth_val) -> tuple[int, float]:
    """استخراج السن للفرز تنازلياً (الأكبر سناً أولاً)، ثم تاريخ الميلاد كاحتياط"""
    s_age = clean_str(age_val)
    if s_age:
        s_clean = s_age.replace(",", ".")
        match = re.search(r"-?\d+(?:\.\d+)?", s_clean)
        if match:
            num = pd.to_numeric(match.group(0), errors="coerce")
            if not pd.isna(num):
                return (0, -float(num))

    if birth_val is not None and not pd.isna(birth_val) and clean_str(birth_val):
        dt = pd.to_datetime(birth_val, errors="coerce", dayfirst=True)
        if pd.isna(dt):
            dt = pd.to_datetime(clean_str(birth_val), errors="coerce", dayfirst=True)
        if not pd.isna(dt):
            return (0, float(dt.timestamp()))

    return (1, float("inf"))


def build_combined_sort_key(total_val, age_val, birth_val) -> tuple[int, float, int, float]:
    t_grp, t_score = parse_total_score(total_val)
    a_grp, a_val = parse_age_key(age_val, birth_val)
    return (t_grp, t_score, a_grp, a_val)


def sort_by_combined_criterion(
    df: pd.DataFrame,
    total_col: str | None,
    age_col: str | None,
    birth_col: str | None,
) -> pd.DataFrame:
    if df.empty or (not total_col and not age_col and not birth_col):
        return df.copy()

    work = df.copy()
    keys = work.apply(
        lambda r: build_combined_sort_key(
            r[total_col] if total_col and total_col in work.columns else None,
            r[age_col] if age_col and age_col in work.columns else None,
            r[birth_col] if birth_col and birth_col in work.columns else None,
        ),
        axis=1,
    )
    work["_c_t_grp"] = keys.apply(lambda x: x[0])
    work["_c_t_val"] = keys.apply(lambda x: x[1])
    work["_c_a_grp"] = keys.apply(lambda x: x[2])
    work["_c_a_val"] = keys.apply(lambda x: x[3])

    sorted_df = work.sort_values(
        by=["_c_t_grp", "_c_t_val", "_c_a_grp", "_c_a_val"],
        ascending=[True, True, True, True],
        kind="mergesort",
    ).drop(columns=["_c_t_grp", "_c_t_val", "_c_a_grp", "_c_a_val"]).reset_index(drop=True)
    return sorted_df


def is_potential_vacancy_post(val) -> bool:
    n = norm_key(val)
    return "محتمل" in n or "شغور" in n


def is_forced_post(val) -> bool:
    n = norm_key(val)
    return "مجبر" in n or "مجبور" in n


def match_existing_institution(raw_name: str, inst_pool: dict[str, dict]) -> str | None:
    """مطابقة دقيقة مع أسماء المؤسسات الموجودة في صفحة المؤسسات"""
    wn = norm_key(raw_name)
    if not wn or not inst_pool:
        return None
    if wn in inst_pool:
        return wn
    return None


def try_assign_slot(
    target_norm: str,
    curr_norm: str,
    post_t: str,
    inst_pool: dict[str, dict],
    used_vacant_by_norm: dict[str, int],
    used_freed_by_norm: dict[str, int],
    used_forced_by_norm: dict[str, int],
) -> bool:
    """محاولة إسناد منصب متاح في مؤسسة موجودة بالخريطة وتحرير منصب المغادر كشاغر"""
    if not target_norm or target_norm not in inst_pool:
        return False
    if curr_norm and target_norm == curr_norm:
        return False

    slot_info = inst_pool[target_norm]
    assigned_ok = False

    if slot_info["vac_left"] > 0:
        slot_info["vac_left"] -= 1
        used_vacant_by_norm[target_norm] = used_vacant_by_norm.get(target_norm, 0) + 1
        assigned_ok = True
    elif slot_info["freed_vac"] > 0:
        slot_info["freed_vac"] -= 1
        used_freed_by_norm[target_norm] = used_freed_by_norm.get(target_norm, 0) + 1
        assigned_ok = True
    elif slot_info["forced_left"] > 0:
        slot_info["forced_left"] -= 1
        used_forced_by_norm[target_norm] = used_forced_by_norm.get(target_norm, 0) + 1
        assigned_ok = True

    if assigned_ok and curr_norm in inst_pool:
        inst_pool[curr_norm]["freed_vac"] += 1
        if is_potential_vacancy_post(post_t):
            inst_pool[curr_norm]["pot_left"] = max(0, inst_pool[curr_norm]["pot_left"] - 1)

    return assigned_ok


def run_movement(sheets_dict: dict) -> tuple[dict, pd.DataFrame, dict]:
    updated = {k: v.copy() for k, v in sheets_dict.items() if norm_key(k) != "النتائج"}

    emp_key = next((k for k in updated if "موظف" in norm_key(k)), None)
    inst_key = next((k for k in updated if "مؤسس" in norm_key(k)), None)

    reports_rows = []
    outgoing_by_norm: dict[str, int] = {}
    incoming_by_norm: dict[str, int] = {}
    used_vacant_by_norm: dict[str, int] = {}
    used_freed_by_norm: dict[str, int] = {}
    used_forced_by_norm: dict[str, int] = {}

    summary = {
        "emp_found": emp_key is not None,
        "inst_found": inst_key is not None,
        "total_emp": 0,
        "moved_emp": 0,
        "deferred_forced": 0,
        "granted_col_created": False,
    }

    if emp_key is not None:
        df_emp = updated[emp_key].copy()
        summary["total_emp"] = len(df_emp)

        col_num = find_col(df_emp, ["الرقم", "رقم"], 0)
        col_fname = find_col(df_emp, ["اللقب"], 1)
        col_lname = find_col(df_emp, ["الاسم"], 2)
        col_post_type = find_col(df_emp, ["نوع المنصب", "المنصب", "الصفة"], 3)
        col_curr_inst = find_col(
            df_emp,
            ["المؤسسة الحالية", "المؤسسه الحاليه", "الحالية"],
            4,
        )
        col_birth = find_col(
            df_emp,
            ["تاريخ الميلاد", "تاريخ الازدياد", "الميلاد", "الازدياد"],
            5,
        )
        col_total_score = find_col(
            df_emp,
            ["المجموع", "مجموع", "النقاط", "نقطة"],
            6,
        )
        col_age = find_col(
            df_emp,
            ["السن", "العمر"],
            7,
        )
        col_granted_inst = find_col(
            df_emp,
            ["المؤسسة الممنوحة", "المؤسسه الممنوحه", "الممنوحة"],
            None,
            exclude_cols={col_curr_inst} if col_curr_inst else set(),
        )
        if col_granted_inst is None:
            col_granted_inst = "المؤسسة الممنوحة"
            if col_granted_inst not in df_emp.columns:
                df_emp[col_granted_inst] = ""
            summary["granted_col_created"] = True

        choice_cols = find_choice_cols(
            df_emp,
            exclude_cols={c for c in [col_curr_inst, col_granted_inst] if c},
            max_choices=5,
        )
        col_decision = find_col(df_emp, ["القرار", "الملاحظة"], None)

        df_emp = sort_by_combined_criterion(df_emp, col_total_score, col_age, col_birth)

        inst_pool: dict[str, dict] = {}
        inst_order: list[str] = []
        has_inst_map = False

        if inst_key is not None:
            df_inst_init = updated[inst_key].copy()
            col_inst_name_i = find_col(df_inst_init, ["المؤسسة", "المؤسسه"], 0)
            col_vac_i = find_col(df_inst_init, ["شاغر"], 1)
            col_forced_i = find_col(df_inst_init, ["مجبر", "مجبور", "محجوز"], 2)
            col_pot_vac_i = find_col(df_inst_init, ["محتمل الشغور", "محتمل"], 3)

            if col_inst_name_i:
                for _, i_row in df_inst_init.iterrows():
                    iname = clean_str(i_row[col_inst_name_i])
                    if not iname:
                        continue
                    inorm = norm_key(iname)
                    vac_n = int(max(0.0, to_num(i_row[col_vac_i]) if col_vac_i else 0.0))
                    forced_n = int(max(0.0, to_num(i_row[col_forced_i]) if col_forced_i else 0.0))
                    pot_n = int(max(0.0, to_num(i_row[col_pot_vac_i]) if col_pot_vac_i else 0.0))

                    inst_pool[inorm] = {
                        "name": iname,
                        "norm": inorm,
                        "vac_left": vac_n,
                        "forced_left": forced_n,
                        "pot_left": pot_n,
                        "freed_vac": 0,
                    }
                    inst_order.append(inorm)
                has_inst_map = len(inst_pool) > 0

        n_rows = len(df_emp)
        final_granted_col: list[str] = [""] * n_rows
        moved_flags: list[bool] = [False] * n_rows
        deferred_forced_indices: list[int] = []

        # الدورة الأولى: اختبار الخيارات (1..5) بالترتيب
        for idx, (_, row) in enumerate(df_emp.iterrows()):
            curr_inst = clean_str(row[col_curr_inst]) if col_curr_inst else ""
            curr_norm = (
                match_existing_institution(curr_inst, inst_pool) if has_inst_map else norm_key(curr_inst)
            ) or norm_key(curr_inst)
            post_t = row[col_post_type] if col_post_type else ""

            valid_wishes: list[str] = []
            for c_col in choice_cols[:5]:
                w_raw = clean_str(row[c_col])
                if not w_raw:
                    continue
                if has_inst_map:
                    matched_norm = match_existing_institution(w_raw, inst_pool)
                    if matched_norm and matched_norm not in valid_wishes:
                        valid_wishes.append(matched_norm)
                else:
                    wn = norm_key(w_raw)
                    if wn and wn not in valid_wishes:
                        valid_wishes.append(wn)

            explicit_stay_wish = bool(curr_norm and curr_norm in valid_wishes)
            selected_transfer_norm = None

            for w_norm in valid_wishes:
                if curr_norm and w_norm == curr_norm:
                    continue
                if has_inst_map and try_assign_slot(
                    w_norm,
                    curr_norm,
                    post_t,
                    inst_pool,
                    used_vacant_by_norm,
                    used_freed_by_norm,
                    used_forced_by_norm,
                ):
                    selected_transfer_norm = w_norm
                    break

            if selected_transfer_norm:
                final_granted_col[idx] = inst_pool[selected_transfer_norm]["name"]
                moved_flags[idx] = True
            else:
                if is_forced_post(post_t):
                    deferred_forced_indices.append(idx)
                else:
                    stay_name = inst_pool[curr_norm]["name"] if curr_norm in inst_pool else curr_inst
                    final_granted_col[idx] = stay_name if stay_name else curr_inst
                    moved_flags[idx] = False
                    if explicit_stay_wish and curr_norm in inst_pool and is_potential_vacancy_post(post_t):
                        inst_pool[curr_norm]["pot_left"] = max(
                            0, inst_pool[curr_norm]["pot_left"] - 1
                        )

        summary["deferred_forced"] = len(deferred_forced_indices)

        # الدورة الثانية: الموظف المجبَر الذي لم تُلبَّ رغباته (1..5) ينافس على المناصب المتبقية
        for idx in deferred_forced_indices:
            row = df_emp.iloc[idx]
            curr_inst = clean_str(row[col_curr_inst]) if col_curr_inst else ""
            curr_norm = (
                match_existing_institution(curr_inst, inst_pool) if has_inst_map else norm_key(curr_inst)
            ) or norm_key(curr_inst)
            post_t = row[col_post_type] if col_post_type else ""

            valid_wishes: list[str] = []
            for c_col in choice_cols[:5]:
                w_raw = clean_str(row[c_col])
                if not w_raw:
                    continue
                if has_inst_map:
                    matched_norm = match_existing_institution(w_raw, inst_pool)
                    if matched_norm and matched_norm not in valid_wishes:
                        valid_wishes.append(matched_norm)

            selected_second_norm = None

            for w_norm in valid_wishes:
                if curr_norm and w_norm == curr_norm:
                    continue
                if has_inst_map and try_assign_slot(
                    w_norm,
                    curr_norm,
                    post_t,
                    inst_pool,
                    used_vacant_by_norm,
                    used_freed_by_norm,
                    used_forced_by_norm,
                ):
                    selected_second_norm = w_norm
                    break

            if not selected_second_norm and has_inst_map:
                for cand_norm in inst_order:
                    if curr_norm and cand_norm == curr_norm:
                        continue
                    if try_assign_slot(
                        cand_norm,
                        curr_norm,
                        post_t,
                        inst_pool,
                        used_vacant_by_norm,
                        used_freed_by_norm,
                        used_forced_by_norm,
                    ):
                        selected_second_norm = cand_norm
                        break

            if selected_second_norm:
                final_granted_col[idx] = inst_pool[selected_second_norm]["name"]
                moved_flags[idx] = True
            else:
                stay_name = inst_pool[curr_norm]["name"] if curr_norm in inst_pool else curr_inst
                final_granted_col[idx] = stay_name if stay_name else curr_inst
                moved_flags[idx] = False

        if col_granted_inst and len(final_granted_col) == len(df_emp):
            df_emp[col_granted_inst] = final_granted_col

        updated[emp_key] = df_emp

        for seq_idx, ((_, row), has_moved) in enumerate(zip(df_emp.iterrows(), moved_flags)):
            emp_id = clean_str(row[col_num]) if col_num else ""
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
            total_val = clean_str(row[col_total_score]) if col_total_score else ""
            age_val = clean_str(row[col_age]) if col_age else ""
            birth_val = clean_str(row[col_birth]) if col_birth else ""

            if not curr_inst and not granted_inst and not full_name:
                continue

            curr_norm = (
                match_existing_institution(curr_inst, inst_pool) if has_inst_map else norm_key(curr_inst)
            ) or norm_key(curr_inst)
            granted_norm = (
                match_existing_institution(granted_inst, inst_pool) if has_inst_map else norm_key(granted_inst)
            ) or norm_key(granted_inst)

            actually_moved = bool(
                has_moved
                and curr_norm
                and granted_norm
                and curr_norm != granted_norm
                and (not has_inst_map or granted_norm in inst_pool)
            )

            if actually_moved:
                summary["moved_emp"] += 1
                outgoing_by_norm[curr_norm] = outgoing_by_norm.get(curr_norm, 0) + 1
                incoming_by_norm[granted_norm] = incoming_by_norm.get(granted_norm, 0) + 1

            comb_key = build_combined_sort_key(
                row[col_total_score] if col_total_score else None,
                row[col_age] if col_age else None,
                row[col_birth] if col_birth else None,
            )

            if curr_inst:
                if actually_moved:
                    status_curr = "مغادر / محوّل"
                    relation_info = f"الوجهة: {granted_inst}"
                else:
                    status_curr = "مثبّت / مستقر"
                    relation_info = "في منصبه الأصلي"

                reports_rows.append({
                    "المؤسسة": curr_inst,
                    "_inst_norm": curr_norm,
                    "_c_t_grp": comb_key[0],
                    "_c_t_val": comb_key[1],
                    "_c_a_grp": comb_key[2],
                    "_c_a_val": comb_key[3],
                    "_seq": seq_idx,
                    "الرقم": emp_id,
                    "الموظف": full_name,
                    "المجموع": total_val,
                    "السن": age_val,
                    "تاريخ الميلاد": birth_val,
                    "الصفة في المؤسسة": status_curr,
                    "الوجهة / المصدر": relation_info,
                    "القرار": decision,
                })

            if actually_moved and granted_inst:
                reports_rows.append({
                    "المؤسسة": granted_inst,
                    "_inst_norm": granted_norm,
                    "_c_t_grp": comb_key[0],
                    "_c_t_val": comb_key[1],
                    "_c_a_grp": comb_key[2],
                    "_c_a_val": comb_key[3],
                    "_seq": seq_idx,
                    "الرقم": emp_id,
                    "الموظف": full_name,
                    "المجموع": total_val,
                    "السن": age_val,
                    "تاريخ الميلاد": birth_val,
                    "الصفة في المؤسسة": "محوّل إليها حديثاً",
                    "الوجهة / المصدر": f"قادم من: {curr_inst}",
                    "القرار": decision,
                })

        if inst_key is not None:
            df_inst = updated[inst_key].copy()
            col_inst_name = find_col(df_inst, ["المؤسسة", "المؤسسه"], 0)
            col_vacant = find_col(df_inst, ["شاغر"], 1)
            col_forced_or_res = find_col(df_inst, ["مجبر", "مجبور", "محجوز"], 2)
            col_pot_vac = find_col(df_inst, ["محتمل الشغور", "محتمل"], 3)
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
                    out_cnt = int(outgoing_by_norm.get(i_norm, 0))
                    in_cnt = int(incoming_by_norm.get(i_norm, 0))
                    used_vac = int(used_vacant_by_norm.get(i_norm, 0))
                    used_freed = int(used_freed_by_norm.get(i_norm, 0))
                    used_forced = int(used_forced_by_norm.get(i_norm, 0))

                    vac_init = int(max(0.0, to_num(df_inst.at[idx, col_vacant]) if col_vacant else 0.0))
                    forced_init = int(max(0.0, to_num(df_inst.at[idx, col_forced_or_res]) if col_forced_or_res else 0.0))
                    pot_init = int(max(0.0, to_num(df_inst.at[idx, col_pot_vac]) if col_pot_vac else 0.0))

                    vac_updated = max(0, vac_init - used_vac + out_cnt - used_freed)
                    forced_updated = max(0, forced_init - used_forced)
                    pot_updated = max(0, pot_init - out_cnt)

                    if col_vacant:
                        df_inst.at[idx, col_vacant] = vac_updated
                    if col_forced_or_res:
                        df_inst.at[idx, col_forced_or_res] = forced_updated
                    if col_pot_vac:
                        df_inst.at[idx, col_pot_vac] = pot_updated
                    if col_trans_to:
                        df_inst.at[idx, col_trans_to] = in_cnt

                    total_num = vac_updated + forced_updated + pot_updated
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
            by=["_c_t_grp", "_c_t_val", "_c_a_grp", "_c_a_val", "_seq"],
            ascending=[True, True, True, True, True],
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
        st.session_state.last_summary = None
        st.session_state.run_count = 0
        st.session_state.loaded_file_id = file_id

    if st.button("تشغيل الحركة", type="primary"):
        updated_sheets, df_rep, run_summary = run_movement(st.session_state.sheets_data)
        st.session_state.sheets_data = updated_sheets
        st.session_state.reports_df = df_rep
        st.session_state.last_summary = run_summary
        st.session_state.run_count += 1
        st.rerun()

    if st.session_state.last_summary:
        sm = st.session_state.last_summary
        if not sm["inst_found"]:
            st.warning("لم يتم العثور على ورقة باسم يتضمن «مؤسس» في ملف الإكسل.")
        st.success(
            f"تم تشغيل الحركة — إجمالي الموظفين: {sm['total_emp']} | "
            f"المنتقلون: {sm['moved_emp']} | المجبَرون المرحّلون للدورة الثانية: {sm['deferred_forced']}"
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
                key=f"editor_{file_id}_{name}_{st.session_state.run_count}",
            )
            st.session_state.sheets_data[name] = edited_df

    if has_reports:
        with tabs[-1]:
            st.subheader("تقارير المؤسسات الشاملة")
            df_rep = st.session_state.reports_df.copy()

            inst_options = ["الكل"] + sorted(df_rep["المؤسسة"].dropna().unique().tolist())
            selected_inst = st.selectbox("اختر مؤسسة لعرض تقريرها الكامل", inst_options)

            if selected_inst == "الكل":
                scoped_df = df_rep
            else:
                sel_norm = norm_key(selected_inst)
                scoped_df = df_rep[df_rep["_inst_norm"] == sel_norm]

            stable_count = int((scoped_df["الصفة في المؤسسة"] == "مثبّت / مستقر").sum())
            outgoing_count = int((scoped_df["الصفة في المؤسسة"] == "مغادر / محوّل").sum())
            incoming_count = int((scoped_df["الصفة في المؤسسة"] == "محوّل إليها حديثاً").sum())

            m1, m2, m3, m4 = st.columns(4)
            m1.metric("إجمالي السجلات", len(scoped_df))
            m2.metric("المثبّتون / المستقرون", stable_count)
            m3.metric("المغادرون / المحوّلون", outgoing_count)
            m4.metric("المحوّلون إليها حديثاً", incoming_count)

            view_df = scoped_df.drop(
                columns=["_inst_norm", "_c_t_grp", "_c_t_val", "_c_a_grp", "_c_a_val", "_seq"],
                errors="ignore",
            )
            st.dataframe(view_df, use_container_width=True)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for name, df_item in st.session_state.sheets_data.items():
            df_item.to_excel(writer, sheet_name=name[:31], index=False)
        if has_reports:
            export_rep = st.session_state.reports_df.drop(
                columns=["_inst_norm", "_c_t_grp", "_c_t_val", "_c_a_grp", "_c_a_val", "_seq"],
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
