"""School email verification via Supabase Auth email OTP."""
import os
import re
import requests

SCHOOL_DOMAINS = ("edu.hk", "edu", "ac.hk")

def is_school_email(email):
    email = (email or "").strip().lower()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return False
    domain = email.split("@")[1]
    return any(domain == d or domain.endswith("." + d) for d in SCHOOL_DOMAINS)

def _cfg():
    return os.environ.get("SUPABASE_URL", "").rstrip("/"), os.environ.get("SUPABASE_KEY", "")

def send_login_link(email):
    """Ask Supabase Auth to email a magic login link.

    Returns (ok, reason). Reason is a user-facing Cantonese message when
    sending fails, so the UI can say *why* instead of a generic retry.
    Supabase's built-in email service only delivers to project team
    addresses and is capped at 2 emails/hour for the whole project;
    both failures surface here until custom SMTP is configured.
    """
    if "@" not in (email or ""):
        return False, "請入正確電郵"
    url, key = _cfg()
    if not url or not key:
        return False, "登入服務未設定好，暫時用「進入運動世界」入去"
    try:
        r = requests.post(f"{url}/auth/v1/otp",
                          headers={"apikey": key, "Content-Type": "application/json"},
                          json={"email": email.strip().lower(), "create_user": True,
                                "options": {"emailRedirectTo": "https://luisqaqa-sport-app-app-8k8g8m.streamlit.app/"}},
                          timeout=15)
    except requests.RequestException:
        return False, "連唔到登入服務，稍後再試"
    if r.status_code in (200, 201):
        return True, ""
    body = (r.text or "").lower()
    if r.status_code == 429 or "rate limit" in body:
        return False, "寄得太密，登入電郵有上限，隔一陣先再試"
    if "email_address_not_authorized" in body or "not authorized" in body:
        return False, "呢個電郵暫時收唔到登入連結，寄信服務未開通俾所有用戶"
    return False, "寄唔到，稍後再試"

def send_code(email):
    """Backward-compatible wrapper: True only when the link was sent."""
    ok, _reason = send_login_link(email)
    return ok

def verify_code(email, code):
    """Verify the emailed code. Returns True if correct."""
    url, key = _cfg()
    if not url or not key or not str(code).strip().isdigit():
        return False
    r = requests.post(f"{url}/auth/v1/verify",
                      headers={"apikey": key, "Content-Type": "application/json"},
                      json={"email": email.strip().lower(),
                            "token": str(code).strip(), "type": "email"},
                      timeout=15)
    return r.status_code == 200
