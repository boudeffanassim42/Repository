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


def is_empty_like(val) -> bool:
    if val is None:
        return True
    try:
        if pd.isna(val):
            return True
    except Exception:
        pass
    return str(val).strip().lower() in ("", "none", "nan", "nat", "<na>")


def clean_str(val) -> str:
    if is_empty_like(val):
        return ""
    return re.sub(r"\s+", " ", str(val).strip())


def sanitize_df_display(df: pd.DataFrame) -> pd.DataFrame:
    """تنظيف الجدول من None والقيم الفارغة دون الإضرار بنوع البيانات"""
    rows = []
    for _, r in df.iterrows():
        new_r = {}
        for col in df.columns:
            v = r[col]
            if is_empty_like(v):
                new_r[col] = ""
            else:
                new_r[col] = v
        rows.append(new_r)
    if not rows:
        return pd.DataFrame(columns=df.columns).astype(object)
    return pd.DataFrame(rows, columns=df.columns).astype(object)


def norm_key(val: str) -> str:
    """تطبيع النص للمطابقة دون تغيير النص الأصلي المعروض"""
    s = clean_str(val).lower()
    s = re.sub(r"[\u064b-\u065f\u0670]", "", s)
    s = re.sub(r"[إأآا]", "ا", s)
    s = re.sub(r"ى", "ي", s)
    s = re.sub(r"ة", "ه", s)
    s = re.sub(r"ؤ", "و", s)
    s = re.sub(r"ئ", "ي", s)
    return s


def core_inst_tokens(val: str) -> set[str]:
    """استخراج الكلمات الجوهرية لاسم المؤسسة بعد إزالة الكلمات التمهيدية العامة"""
    s = norm_key(val)
    s = re.sub(
        r"\b(مؤسسه|موسسه|ثانويه|متوسطه|ابتدائيه|مدرسه|مجمع|اكماليه|ثانوي|متوسط|ابتدائي|ال)\b",
        " ",
        s,
    )
    return {t for t in re.findall(r"[a-z0-9\u0621-\u064a]+", s) if len(t) >= 2}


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
    if is_empty_like(val):
        return 0.0
    s = str(val).strip().replace(",", ".")
    s = re.sub(r"[^\d.\-]", "", s)
    num = pd.to_numeric(s, errors="coerce")
    return 0.0 if pd.isna(num) else float(num)


def format_num(val: float) -> int | float:
    return int(val) if float(val).is_integer() else round(float(val), 2)


def parse_criterion_key(val) -> tuple[int, float]:
    """الفرز حسب قيمة معيار الترتيب فقط (من الأعلى إلى الأدنى)"""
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


def sort_by_criterion_only(
    df: pd.DataFrame,
    criterion_col: str | None,
) -> pd.DataFrame:
    if df.empty or not criterion_col or criterion_col not in df.columns:
        return df.copy()

    work = df.copy()
    keys = work[criterion_col].apply(parse_criterion_key)
    work["_c_grp"] = keys.apply(lambda x: x[0])
    work["_c_val"] = keys.apply(lambda x: x[1])

    sorted_df = (
        work.sort_values(
            by=["_c_grp", "_c_val"],
            ascending=[True, True],
            kind="mergesort",
        )
        .drop(columns=["_c_grp", "_c_val"])
        .reset_index(drop=True)
    )
    return sorted_df


def filter_non_empty_employees(df: pd.DataFrame) -> pd.DataFrame:
    """حذف الأسطر الفارغة وحصر الجدول بالموظفين الفعليين فقط"""
    if df.empty:
        return df.copy()

    col_fname = find_col(df, ["اللقب"], None)
    col_lname = find_col(df, ["الاسم"], None)
    col_curr_inst = find_col(df, ["المؤسسة الحالية", "المؤسسه الحاليه", "الحالية"], None)

    id_cols = [c for c in [col_fname, col_lname, col_curr_inst] if c and c in df.columns]
    if id_cols:
        mask = df.apply(lambda r: any(clean_str(r[c]) != "" for c in id_cols), axis=1)
        return df[mask].copy().reset_index(drop=True)

    mask = df.apply(lambda r: any(clean_str(r[c]) != "" for c in df.columns), axis=1)
    return df[mask].copy().reset_index(drop=True)


def is_potential_vacancy_post(val) -> bool:
    n = norm_key(val)
    return "محتمل" in n or "شغور" in n


def is_forced_post(val) -> bool:
    n = norm_key(val)
    return "مجبر" in n or "مجبور" in n


def match_existing_institution(raw_name: str, inst_pool: dict[str, dict]) -> str | None:
    """مطابقة اسم المؤسسة مع قائمة المؤسسات الموجودة في صفحة المؤسسات"""
    wn = norm_key(raw_name)
    if not wn or not inst_pool:
        return None
    if wn in inst_pool:
        return wn

    w_tokens = core_inst_tokens(raw_name)
    if w_tokens:
        best_key = None
        best_score = 0
        ambiguous = False
        for k in inst_pool.keys():
            k_tokens = core_inst_tokens(k)
            if not k_tokens:
                continue
            if w_tokens.issubset(k_tokens) or k_tokens.issubset(w_tokens):
                overlap = len(w_tokens.intersection(k_tokens))
                if overlap > best_score:
                    best_score = overlap
                    best_key = k
                    ambiguous = False
                elif overlap == best_score and k != best_key:
                    ambiguous = True
        if best_key and not ambiguous:
            return best_key

    return None


def try_assign_target_slot(
    target_norm: str,
    curr_norm: str,
    post_t: str,
    is_forced: bool,
    inst_pool: dict[str, dict],
    used_vacant_by_norm: dict[str, int],
    used_freed_by_norm: dict[str, int],
    used_forced_by_norm: dict[str, int],
) -> bool:
    """
    إسناد منصب متاح في المؤسسة المطلوبة:
    - لا يُمنح منصب خارج الرغبات المطلوبة.
    - منصب "محتمل الشغور" محصّن لصاحبه ولا يُتاح لغيره إلا بعد مغادرة صاحبه.
    """
    if not target_norm or target_norm not in inst_pool:
        return False
    if curr_norm and target_norm == curr_norm:
        return False

    slot_info = inst_pool[target_norm]
    assigned_ok = False

    if is_forced:
        if slot_info["forced_left"] > 0:
            slot_info["forced_left"] -= 1
            used_forced_by_norm[target_norm] = used_forced_by_norm.get(target_norm, 0) + 1
            assigned_ok = True
        elif slot_info["vac_left"] > 0:
            slot_info["vac_left"] -= 1
            used_vacant_by_norm[target_norm] = used_vacant_by_norm.get(target_norm, 0) + 1
            assigned_ok = True
        elif slot_info["freed_vac"] > 0:
            slot_info["freed_vac"] -= 1
            used_freed_by_norm[target_norm] = used_freed_by_norm.get(target_norm, 0) + 1
            assigned_ok = True
    else:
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


def detect_inst_sheet_key(updated: dict, emp_key: str | None) -> str | None:
    """تحديد ورقة المؤسسات بدقة"""
    for k in updated:
        if k == emp_key:
            continue
        nk = norm_key(k)
        if nk in ("المؤسسات", "المؤسسه", "الموسسات", "الموسسه") or any(
            w in nk for w in ["مؤسس", "موسس", "مقرات", "مقر"]
        ):
            return k

    for k, df_s in updated.items():
        if k == emp_key or norm_key(k) == "احصائيات_الحركه":
            continue
        if not df_s.empty and find_col(df_s, ["المؤسسة", "المؤسسه"], None) is not None:
            return k

    return None


def detect_stats_sheet_key(updated: dict, emp_key: str | None, inst_key: str | None) -> str | None:
    """تحديد ورقة إحصائيات الحركة إن وُجدت"""
    for k in updated:
        if k in (emp_key, inst_key):
            continue
        nk = norm_key(k)
        if "احصائ" in nk or "احصا" in nk or "حركه" in nk or "حركة" in nk:
            return k
    return None


def build_institution_stats_df(
    inst_pool: dict[str, dict],
    inst_display_order: list[tuple[str, str]],
    emp_records: list[dict],
) -> pd.DataFrame:
    """بناء جدول إحصائيات الحركة لكل مؤسسة على حدة دون اختلاط"""
    ordered_norms: list[tuple[str, str]] = []
    seen_norms: set[str] = set()

    for nrm, disp in inst_display_order:
        if nrm and nrm not in seen_norms:
            seen_norms.add(nrm)
            ordered_norms.append((nrm, disp))

    for rec in emp_records:
        for nrm, disp in [
            (rec.get("curr_norm"), rec.get("curr_inst")),
            (rec.get("granted_norm"), rec.get("granted_inst")),
        ]:
            if nrm and nrm not in seen_norms:
                seen_norms.add(nrm)
                ordered_norms.append((nrm, disp or nrm))

    rows = []
    for nrm, disp_name in ordered_norms:
        inst_label = inst_pool[nrm]["name"] if nrm in inst_pool else (disp_name or nrm)

        # المحولون: الموظفون المنتقلون من هذه المؤسسة إلى مؤسسة أخرى
        transferred_out = [
            rec["name"]
            for rec in emp_records
            if rec.get("status") == "moved" and rec.get("curr_norm") == nrm
        ]
        # الوافدون: الموظفون المحوّلون إليها من مؤسسات أخرى
        arrived_in = [
            rec["name"]
            for rec in emp_records
            if rec.get("status") == "moved" and rec.get("granted_norm") == nrm
        ]
        # المثبتون: الموظفون المستقرون في هذه المؤسسة
        stayed_here = [
            rec["name"]
            for rec in emp_records
            if rec.get("status") == "stayed" and rec.get("curr_norm") == nrm
        ]
        # المؤجلون: الموظفون المجبرون المؤجلون المرتبطون بهذه المؤسسة
        deferred_here = [
            rec["name"]
            for rec in emp_records
            if rec.get("status") == "deferred" and rec.get("curr_norm") == nrm
        ]

        rows.append(
            {
                "المؤسسة": inst_label,
                "عدد المحولين": len(transferred_out),
                "أسماء المحولين": " ، ".join(transferred_out),
                "عدد الوافدين": len(arrived_in),
                "أسماء الوافدين": " ، ".join(arrived_in),
                "عدد المثبتين": len(stayed_here),
                "أسماء المثبتين": " ، ".join(stayed_here),
                "عدد المؤجلين": len(deferred_here),
                "أسماء المؤجلين": " ، ".join(deferred_here),
            }
        )

    if not rows:
        return pd.DataFrame(
            columns=[
                "المؤسسة",
                "عدد المحولين",
                "أسماء المحولين",
                "عدد الوافدين",
                "أسماء الوافدين",
                "عدد المثبتين",
                "أسماء المثبتين",
                "عدد المؤجلين",
                "أسماء المؤجلين",
            ]
        ).astype(object)

    return pd.DataFrame(rows).astype(object)


def run_movement(sheets_dict: dict) -> tuple[dict, pd.DataFrame, dict]:
    updated = {k: sanitize_df_display(v) for k, v in sheets_dict.items() if norm_key(k) != "النتائج"}

    emp_key = next(
        (
            k
            for k in updated
            if any(w in norm_key(k) for w in ["موظف", "موظفون", "العاملون", "الاساتذه", "الأساتذة"])
        ),
        None,
    )
    if emp_key is None and updated:
        emp_key = next(iter(updated.keys()))

    inst_key = detect_inst_sheet_key(updated, emp_key)
    stats_key = detect_stats_sheet_key(updated, emp_key, inst_key)

    reports_rows = []
    emp_records = []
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
    }

    inst_pool: dict[str, dict] = {}
    inst_display_order: list[tuple[str, str]] = []
    has_inst_map = False

    if emp_key is not None:
        df_emp = filter_non_empty_employees(updated[emp_key]).astype(object)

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
        col_criterion = find_col(
            df_emp,
            ["معيار الترتيب", "معيار"],
            None,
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
                df_emp[col_granted_inst] = pd.Series([""] * len(df_emp), dtype=object)

        choice_cols = find_choice_cols(
            df_emp,
            exclude_cols={c for c in [col_curr_inst, col_granted_inst] if c},
            max_choices=5,
        )
        col_decision = find_col(df_emp, ["القرار", "الملاحظة"], None)

        summary["total_emp"] = len(df_emp)

        # الفرز حسب معيار الترتيب فقط (من الأعلى إلى الأدنى)
        df_emp = sort_by_criterion_only(df_emp, col_criterion).astype(object)

        if inst_key is not None:
            df_inst_init = updated[inst_key].copy().astype(object)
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
                    inst_display_order.append((inorm, iname))
                has_inst_map = len(inst_pool) > 0

        n_rows = len(df_emp)
        final_granted_col: list[str] = [""] * n_rows
        moved_flags: list[bool] = [False] * n_rows
        deferred_forced_count = 0

        for idx, (_, row) in enumerate(df_emp.iterrows()):
            curr_inst = clean_str(row[col_curr_inst]) if col_curr_inst else ""
            curr_norm = (
                match_existing_institution(curr_inst, inst_pool) if has_inst_map else norm_key(curr_inst)
            ) or norm_key(curr_inst)
            post_t = row[col_post_type] if col_post_type else ""
            forced_emp = is_forced_post(post_t)
            pot_vac_emp = is_potential_vacancy_post(post_t)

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

            selected_norm = None
            requested_own_post = False

            for w_norm in valid_wishes:
                if curr_norm and w_norm == curr_norm:
                    # الموظف المجبر لا يُمنح مؤسسته إلا إذا كانت متاحة له فعلياً؛ وإن لم تتبقَّ مناصب متاحة له يُؤجَّل
                    if forced_emp:
                        if has_inst_map and try_assign_target_slot(
                            w_norm,
                            "",
                            post_t,
                            forced_emp,
                            inst_pool,
                            used_vacant_by_norm,
                            used_freed_by_norm,
                            used_forced_by_norm,
                        ):
                            requested_own_post = True
                            stay_name = inst_pool[curr_norm]["name"] if curr_norm in inst_pool else curr_inst
                            final_granted_col[idx] = stay_name if stay_name else curr_inst
                            moved_flags[idx] = False
                            break
                        continue

                    requested_own_post = True
                    stay_name = inst_pool[curr_norm]["name"] if curr_norm in inst_pool else curr_inst
                    final_granted_col[idx] = stay_name if stay_name else curr_inst
                    moved_flags[idx] = False
                    if curr_norm in inst_pool and pot_vac_emp:
                        inst_pool[curr_norm]["pot_left"] = max(
                            0, inst_pool[curr_norm]["pot_left"] - 1
                        )
                    break

                if has_inst_map and try_assign_target_slot(
                    w_norm,
                    curr_norm,
                    post_t,
                    forced_emp,
                    inst_pool,
                    used_vacant_by_norm,
                    used_freed_by_norm,
                    used_forced_by_norm,
                ):
                    selected_norm = w_norm
                    break

            if selected_norm:
                final_granted_col[idx] = inst_pool[selected_norm]["name"]
                moved_flags[idx] = True
            elif requested_own_post:
                pass
            else:
                if forced_emp:
                    final_granted_col[idx] = "يؤجل"
                    moved_flags[idx] = False
                    deferred_forced_count += 1
                else:
                    stay_name = inst_pool[curr_norm]["name"] if curr_norm in inst_pool else curr_inst
                    final_granted_col[idx] = stay_name if stay_name else curr_inst
                    moved_flags[idx] = False

        summary["deferred_forced"] = deferred_forced_count

        if col_granted_inst and len(final_granted_col) == len(df_emp):
            df_emp[col_granted_inst] = pd.Series(final_granted_col, index=df_emp.index, dtype=object)

        updated[emp_key] = sanitize_df_display(df_emp)

        for seq_idx, ((_, row), has_moved) in enumerate(zip(df_emp.iterrows(), moved_flags)):
            emp_id = clean_str(row[col_num]) if col_num else ""
            full_name = " ".join(
                p
                for p in [
                    clean_str(row[col_fname]) if col_fname else "",
                    clean_str(row[col_lname]) if col_lname else "",
                ]
                if p
            ).strip()
            if not full_name and col_lname:
                full_name = clean_str(row[col_lname])

            curr_inst = clean_str(row[col_curr_inst]) if col_curr_inst else ""
            granted_inst = clean_str(row[col_granted_inst]) if col_granted_inst else ""
            decision = clean_str(row[col_decision]) if col_decision else ""
            crit_val = clean_str(row[col_criterion]) if col_criterion else ""
            total_val = clean_str(row[col_total_score]) if col_total_score else ""
            age_val = clean_str(row[col_age]) if col_age else ""
            birth_val = clean_str(row[col_birth]) if col_birth else ""

            if not curr_inst and not granted_inst and not full_name:
                continue

            curr_norm = (
                match_existing_institution(curr_inst, inst_pool) if has_inst_map else norm_key(curr_inst)
            ) or norm_key(curr_inst)

            is_deferred = norm_key(granted_inst) == "يؤجل"
            granted_norm = (
                None
                if is_deferred
                else (
                    (match_existing_institution(granted_inst, inst_pool) if has_inst_map else norm_key(granted_inst))
                    or norm_key(granted_inst)
                )
            )

            actually_moved = bool(
                has_moved
                and not is_deferred
                and curr_norm
                and granted_norm
                and curr_norm != granted_norm
                and (not has_inst_map or granted_norm in inst_pool)
            )

            if actually_moved:
                summary["moved_emp"] += 1
                outgoing_by_norm[curr_norm] = outgoing_by_norm.get(curr_norm, 0) + 1
                incoming_by_norm[granted_norm] = incoming_by_norm.get(granted_norm, 0) + 1
                rec_status = "moved"
            elif is_deferred:
                rec_status = "deferred"
            else:
                rec_status = "stayed"

            emp_records.append(
                {
                    "name": full_name or emp_id or "موظف",
                    "curr_inst": curr_inst,
                    "curr_norm": curr_norm,
                    "granted_inst": granted_inst,
                    "granted_norm": granted_norm,
                    "status": rec_status,
                }
            )

            c_key = parse_criterion_key(row[col_criterion] if col_criterion else None)

            if curr_inst:
                if actually_moved:
                    status_curr = "مغادر / محوّل"
                    relation_info = f"الوجهة: {granted_inst}"
                elif is_deferred:
                    status_curr = "مؤجّل"
                    relation_info = "لم تتبقَّ رغبات متاحة (يؤجل)"
                else:
                    status_curr = "مثبّت / مستقر"
                    relation_info = "في منصبه الأصلي"

                reports_rows.append(
                    {
                        "المؤسسة": curr_inst,
                        "_inst_norm": curr_norm,
                        "_c_grp": c_key[0],
                        "_c_val": c_key[1],
                        "_seq": seq_idx,
                        "الرقم": emp_id,
                        "الموظف": full_name,
                        "معيار الترتيب": crit_val,
                        "المجموع": total_val,
                        "السن": age_val,
                        "تاريخ الميلاد": birth_val,
                        "الصفة في المؤسسة": status_curr,
                        "الوجهة / المصدر": relation_info,
                        "القرار": decision,
                    }
                )

            if actually_moved and granted_inst:
                reports_rows.append(
                    {
                        "المؤسسة": granted_inst,
                        "_inst_norm": granted_norm,
                        "_c_grp": c_key[0],
                        "_c_val": c_key[1],
                        "_seq": seq_idx,
                        "الرقم": emp_id,
                        "الموظف": full_name,
                        "معيار الترتيب": crit_val,
                        "المجموع": total_val,
                        "السن": age_val,
                        "تاريخ الميلاد": birth_val,
                        "الصفة في المؤسسة": "محوّل إليها حديثاً",
                        "الوجهة / المصدر": f"قادم من: {curr_inst}",
                        "القرار": decision,
                    }
                )

        if inst_key is not None:
            df_inst = updated[inst_key].copy().astype(object)
            col_inst_name = find_col(df_inst, ["المؤسسة", "المؤسسه"], 0)
            col_vacant = find_col(df_inst, ["شاغر"], 1)
            col_forced_or_res = find_col(df_inst, ["مجبر", "مجبور", "محجوز"], 2)
            col_pot_vac = find_col(df_inst, ["محتمل الشغور", "محتمل"], 3)
            col_total = find_col(df_inst, ["المجموع"], 4)
            col_trans_to = find_col(df_inst, ["المناصب المحول إليها", "المحول إليها"], 5)

            combined_col_name = "مجموع العمودين الأخيرين"
            if combined_col_name not in df_inst.columns:
                df_inst[combined_col_name] = pd.Series(
                    [0] * len(df_inst), index=df_inst.index, dtype=object
                )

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

                    vac_init = int(max(0.0, to_num(i_row[col_vacant]) if col_vac_i else 0.0))
                    forced_init = int(
                        max(0.0, to_num(i_row[col_forced_or_res]) if col_forced_or_res else 0.0)
                    )
                    pot_init = int(max(0.0, to_num(i_row[col_pot_vac]) if col_pot_vac else 0.0))

                    vac_updated = int(max(0, vac_init - used_vac + out_cnt - used_freed))
                    forced_updated = int(max(0, forced_init - used_forced))
                    pot_updated = int(max(0, pot_init - out_cnt))

                    if col_vacant:
                        df_inst.at[idx, col_vacant] = vac_updated
                    if col_forced_or_res:
                        df_inst.at[idx, col_forced_or_res] = forced_updated
                    if col_pot_vac:
                        df_inst.at[idx, col_pot_vac] = pot_updated
                    if col_trans_to:
                        df_inst.at[idx, col_trans_to] = int(in_cnt)

                    total_num = format_num(vac_updated + forced_updated + pot_updated)
                    if col_total:
                        df_inst.at[idx, col_total] = total_num

                    candidate_cols = [c for c in df_inst.columns if c != combined_col_name]
                    if len(candidate_cols) >= 2:
                        second_last_col = candidate_cols[-2]
                        last_col = candidate_cols[-1]
                        val_a = to_num(df_inst.at[idx, second_last_col])
                        val_b = to_num(df_inst.at[idx, last_col])
                        df_inst.at[idx, combined_col_name] = format_num(val_a + val_b)

            updated[inst_key] = sanitize_df_display(df_inst)

        stats_df = build_institution_stats_df(inst_pool, inst_display_order, emp_records)
        if stats_key is not None:
            updated[stats_key] = stats_df
        else:
            updated["إحصائيات_الحركة"] = stats_df

    df_reports = pd.DataFrame(reports_rows)
    if not df_reports.empty:
        df_reports = df_reports.sort_values(
            by=["_c_grp", "_c_val", "_seq"],
            ascending=[True, True, True],
            kind="mergesort",
        ).reset_index(drop=True)
        df_reports = sanitize_df_display(df_reports)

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
        loaded_sheets = {}
        for name in excel_file.sheet_names:
            if norm_key(name) == "النتائج":
                continue
            df_s = sanitize_df_display(pd.read_excel(excel_file, sheet_name=name))
            if any(
                w in norm_key(name)
                for w in ["موظف", "موظفون", "العاملون", "الاساتذه", "الأساتذة"]
            ):
                df_s = filter_non_empty_employees(df_s)
            loaded_sheets[name] = sanitize_df_display(df_s)

        st.session_state.sheets_data = loaded_sheets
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
        st.success(
            f"تم تشغيل الحركة — إجمالي الموظفين: {sm['total_emp']} | "
            f"المنتقلون: {sm['moved_emp']} | المجبرون المؤجّلون: {sm['deferred_forced']}"
        )

    sheet_names = list(st.session_state.sheets_data.keys())
    has_reports = not st.session_state.reports_df.empty
    tab_titles = sheet_names + (["تقارير المؤسسات"] if has_reports else [])

    tabs = st.tabs(tab_titles)

    for tab, name in zip(tabs[: len(sheet_names)], sheet_names):
        with tab:
            df_tab = sanitize_df_display(st.session_state.sheets_data[name])
            edited_df = st.data_editor(
                df_tab,
                num_rows="dynamic",
                use_container_width=True,
                key=f"editor_{file_id}_{name}_{st.session_state.run_count}",
            )
            st.session_state.sheets_data[name] = sanitize_df_display(edited_df)

    if has_reports:
        with tabs[-1]:
            st.subheader("تقارير المؤسسات الشاملة")
            df_rep = sanitize_df_display(st.session_state.reports_df.copy())

            inst_options = ["الكل"] + sorted(
                [x for x in df_rep["المؤسسة"].dropna().unique().tolist() if clean_str(x)]
            )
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

            view_df = sanitize_df_display(
                scoped_df.drop(
                    columns=["_inst_norm", "_c_grp", "_c_val", "_seq"],
                    errors="ignore",
                )
            )
            st.dataframe(view_df, use_container_width=True)

    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        for name, df_item in st.session_state.sheets_data.items():
            sanitize_df_display(df_item).to_excel(writer, sheet_name=name[:31], index=False)
        if has_reports:
            export_rep = sanitize_df_display(
                st.session_state.reports_df.drop(
                    columns=["_inst_norm", "_c_grp", "_c_val", "_seq"],
                    errors="ignore",
                )
            )
            export_rep.to_excel(writer, sheet_name="تقارير_المؤسسات", index=False)
    output.seek(0)

    st.download_button(
        label="تحميل ملف الإكسل بعد التعديل",
        data=output,
        file_name="الحركة_معدّل.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    def _rtl_pdf_text(text: str) -> str:
    s = "" if text is None else str(text).strip()
    if not s:
        return ""
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(s))
    except Exception:
        return s[::-1] if any("\u0600" <= ch <= "\u06FF" for ch in s) else s


def _build_styled_excel_bytes(sheets_map: dict, reports_frame: pd.DataFrame) -> bytes:
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

    buf = io.BytesIO()
    thin = Side(style="thin", color="CBD5E1")
    med = Side(style="medium", color="1E293B")
    cell_border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_border = Border(left=thin, right=thin, top=med, bottom=med)
    header_fill = PatternFill(start_color="1E293B", end_color="1E293B", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="0F172A")
    zebra_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")

    def _write_styled_sheet(ws, frame: pd.DataFrame):
        ws.sheet_view.rightToLeft = True
        cols = list(frame.columns)
        if not cols:
            return
        for c_idx, col_name in enumerate(cols, start=1):
            cell = ws.cell(row=1, column=c_idx, value=str(col_name))
            cell.fill = header_fill
            cell.font = header_font
            cell.border = header_border
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        ws.row_dimensions[1].height = 26

        for r_offset, (_, row_data) in enumerate(frame.iterrows(), start=2):
            use_zebra = (r_offset % 2 == 0)
            max_lines = 1
            for c_idx, col_name in enumerate(cols, start=1):
                raw_val = row_data[col_name]
                val = "" if raw_val is None or str(raw_val).strip().lower() in ("none", "nan", "nat") else raw_val
                cell = ws.cell(row=r_offset, column=c_idx, value=val)
                cell.font = body_font
                cell.border = cell_border
                if use_zebra:
                    cell.fill = zebra_fill
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
                lines = max(1, len(str(val)) // 26 + 1)
                if lines > max_lines:
                    max_lines = lines
            ws.row_dimensions[r_offset].height = max(20, max_lines * 16)

        for c_idx, col_name in enumerate(cols, start=1):
            col_letter = ws.cell(row=1, column=c_idx).column_letter
            longest = len(str(col_name))
            for r_idx in range(2, len(frame) + 2):
                v_str = str(ws.cell(row=r_idx, column=c_idx).value or "")
                longest = max(longest, min(len(v_str), 38))
            ws.column_dimensions[col_letter].width = max(14, longest + 5)

    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        for s_name, s_df in (sheets_map or {}).items():
            safe_name = str(s_name)[:31]
            s_df.to_excel(writer, sheet_name=safe_name, index=False)
            _write_styled_sheet(writer.book[safe_name], s_df)

        if reports_frame is not None and not reports_frame.empty:
            rep_clean = reports_frame.drop(
                columns=["_inst_norm", "_c_grp", "_c_val", "_seq"],
                errors="ignore",
            )
            rep_name = "تقارير_المؤسسات"[:31]
            rep_clean.to_excel(writer, sheet_name=rep_name, index=False)
            _write_styled_sheet(writer.book[rep_name], rep_clean)

    buf.seek(0)
    return buf.getvalue()


def _build_a4_pdf_bytes(sheets_map: dict, reports_frame: pd.DataFrame) -> bytes | None:
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import mm
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
    except Exception:
        return None

    font_name = "Helvetica"
    font_candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
        "C:\\Windows\\Fonts\\tahoma.ttf",
    ]
    for fp in font_candidates:
        if os.path.exists(fp):
            try:
                pdfmetrics.registerFont(TTFont("AppArabicFont", fp))
                font_name = "AppArabicFont"
                break
            except Exception:
                pass

    buf = io.BytesIO()
    page_size = landscape(A4)
    doc = SimpleDocTemplate(
        buf,
        pagesize=page_size,
        rightMargin=12 * mm,
        leftMargin=12 * mm,
        topMargin=12 * mm,
        bottomMargin=12 * mm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ArabicTitle",
        parent=styles["Heading1"],
        fontName=font_name,
        fontSize=14,
        leading=20,
        alignment=1,
        textColor=colors.HexColor("#0F172A"),
    )
    cell_style = ParagraphStyle(
        "ArabicCell",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=8,
        leading=11,
        alignment=1,
        textColor=colors.HexColor("#0F172A"),
    )
    head_style = ParagraphStyle(
        "ArabicHead",
        parent=styles["Normal"],
        fontName=font_name,
        fontSize=8.5,
        leading=12,
        alignment=1,
        textColor=colors.white,
    )

    story = [Paragraph(_rtl_pdf_text("تقرير حركة الموظفين والمؤسسات"), title_style), Spacer(1, 6 * mm)]

    target_df = pd.DataFrame()
    if reports_frame is not None and not reports_frame.empty:
        target_df = reports_frame.drop(
            columns=["_inst_norm", "_c_grp", "_c_val", "_seq"],
            errors="ignore",
        )
    elif sheets_map:
        first_df = next(iter(sheets_map.values()))
        target_df = first_df.head(60)

    if not target_df.empty:
        cols = list(target_df.columns)
        table_data = [[Paragraph(_rtl_pdf_text(c), head_style) for c in cols]]
        for _, r in target_df.iterrows():
            row_cells = []
            for c in cols:
                v = r[c]
                txt = "" if v is None or str(v).strip().lower() in ("none", "nan", "nat") else str(v)
                row_cells.append(Paragraph(_rtl_pdf_text(txt), cell_style))
            table_data.append(row_cells)

        usable_w = page_size[0] - 24 * mm
        col_w = usable_w / max(1, len(cols))
        tbl = Table(table_data, colWidths=[col_w] * len(cols), repeatRows=1)
        tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E293B")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F8FAFC")]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#94A3B8")),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        story.append(tbl)

    doc.build(story)
    buf.seek(0)
    return buf.getvalue()


if "sheets_data" in st.session_state and st.session_state.sheets_data:
    _rep_data = st.session_state.get("reports_df", pd.DataFrame())
    _excel_bytes = _build_styled_excel_bytes(st.session_state.sheets_data, _rep_data)
    _pdf_bytes = _build_a4_pdf_bytes(st.session_state.sheets_data, _rep_data)

    _col_xls, _col_pdf = st.columns(2)
    with _col_xls:
        st.download_button(
            label="تحميل ملف الإكسل بعد التعديل (منسّق)",
            data=_excel_bytes,
            file_name="الحركة_معدّل_منسق.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key="export_styled_excel_btn",
            use_container_width=True,
        )
    with _col_pdf:
        if _pdf_bytes:
            st.download_button(
                label="طباعة / تحميل PDF",
                data=_pdf_bytes,
                file_name="تقرير_الحركة.pdf",
                mime="application/pdf",
                key="export_pdf_btn",
                use_container_width=True,
            )
        else:
            st.caption("لتفعيل زر PDF على الخادم ثبّت حزمة reportlab.")
