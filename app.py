entered_password = st.text_input("أدخل الرقم السري للدخول", type="password").strip()

# جرّب التحقق من st.secrets بأمان دون كسر الكود إذا كان المفتاح ناقصاً أو مختلف الاسم
expected_password = st.secrets.get("app_password") or st.secrets.get("password") or ""

if not entered_password:
    st.warning("يرجى إدخال الرقم السري الصحيح للوصول إلى التطبيق.")
    st.stop()

if expected_password and entered_password != str(expected_password).strip():
    st.error("الرقم السري غير صحيح.")
    st.stop()
