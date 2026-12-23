"""郁一郁 MoveMate — Sport Participation Assistant.

A Cantonese-language Streamlit app for discovering sports activities in
Hong Kong, registering for them, and tracking participation. Signups and
activity logs are stored in SQLite; charts and the leaderboard are computed
from real records. Fitness advice is rule-based and labelled as such.
"""
import pandas as pd
import streamlit as st

from data.backend import (
    get_activity_log_rows,
    get_leaderboard,
    get_participant_id,
    get_participant_ids,
    get_signups_by_activity,
    get_totals,
    init_db,
    log_activity,
    save_signup,
)
from utils.analytics import participation_summary
from utils.google_health import build_auth_url, exchange_code, exercise_minutes, fetch_exercises
from utils.exercise_calendar import month_grid
from utils.email_verify import send_login_link
from utils.html_safety import escape_html, leaderboard_html
from utils.matching import rank_matches
from utils.receipts import award_points_for_signed_receipt
from utils.user_scope import log_dates_for_participant
from utils.virtual_booking import VirtualBookingSystem, FACILITIES as BOOKING_FACILITIES
from utils.recommendations import generate_fitness_advice
from utils.streaks import streaks, streak_message
from utils.validation import ACTIVITIES, validate_signup


def _remember_active_email(email):
    email = (email or "").strip().lower()
    if email:
        st.session_state["active_email"] = email


def _active_participant_id():
    email = st.session_state.get("active_email")
    if not email:
        try:
            if st.user.is_logged_in:
                email = st.user.get("email")
        except Exception:
            email = None
    return get_participant_id(email) if email else None


def _active_user_log_dates():
    return log_dates_for_participant(get_activity_log_rows(), _active_participant_id())

FACILITIES = pd.DataFrame(
    [
        {"name": "石硤尾公園體育館（示例）", "lat": 22.3364, "lon": 114.1745},
        {"name": "旺角花墟公園（示例）", "lat": 22.3226, "lon": 114.1688},
        {"name": "維多利亞公園（示例）", "lat": 22.2783, "lon": 114.1747},
    ]
)

ACTIVITY_CARDS = [
    ("🏀", "社區籃球比賽", "團隊競技 • 室內場地"),
    ("🌅", "晨跑小組", "清晨有氧 • 適合新手"),
    ("🧘", "瑜伽體驗班", "伸展放鬆 • 減壓"),
    ("🏸", "羽毛球友誼賽", "雙打友誼賽 • 輕鬆玩"),
    ("🚴", "戶外單車團", "週末出遊 • 欣賞風景"),
    ("🏊", "游泳訓練班", "全身運動 • 教練指導"),
    ("🥾", "登山遠足", "行山挑戰 • 親近大自然"),
]

st.set_page_config(page_title="郁一郁 MoveMate", page_icon="🏃", layout="wide")
init_db()

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+TC:wght@400;500;700;900&display=swap');
html, body, [class*="css"] { font-family: 'Noto Sans TC', sans-serif; }
.stApp { background: #fff6e5; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { max-width: 1080px; padding-top: 2rem; padding-bottom: 3rem; }
.hero { background:#ffd02e; border:3px solid #111; border-radius:24px;
  box-shadow:8px 8px 0 #111; text-align:left; color:#111; padding:2rem 2.2rem; margin-bottom:1.6rem; }
.hero .badge { display:inline-block; background:#ff5d8f; color:#fff; border:2.5px solid #111;
  box-shadow:3px 3px 0 #111; padding:.3rem .9rem; border-radius:999px; font-size:.85rem; font-weight:700; letter-spacing:.1em; }
.hero h1 { font-size:3.1rem; font-weight:900; margin:.8rem 0 .3rem; color:#111; line-height:1.15; }
.hero p { font-size:1.15rem; font-weight:500; color:#222; margin:0; }
.metric-card { background:#fff; border:3px solid #111; border-radius:18px; padding:1.1rem 1.3rem;
  box-shadow:6px 6px 0 #111; text-align:left; }
.metric-card .label { color:#111; font-size:.95rem; font-weight:700; }
.metric-card .value { color:#111; font-size:2.5rem; font-weight:900; line-height:1.2; }
.metric-card .accent { width:52px; height:10px; border:2px solid #111; border-radius:99px; margin-top:.4rem; background:#3ddc84; }
.section { margin-top:2.4rem; }
.section h2 { font-size:1.6rem; font-weight:900; color:#111; margin-bottom:.2rem; }
.section .sub { color:#444; font-weight:500; margin-bottom:1rem; }
.act-card { border:3px solid #111; border-radius:18px; padding:1.1rem 1.2rem; height:100%;
  box-shadow:6px 6px 0 #111; transition:transform .12s ease, box-shadow .12s ease; }
.act-card:hover { transform:translate(-2px,-2px); box-shadow:9px 9px 0 #111; }
.act-card .icon { font-size:1.9rem; background:#fff; border:2.5px solid #111; border-radius:12px;
  width:56px; height:56px; display:flex; align-items:center; justify-content:center; box-shadow:3px 3px 0 #111; }
.act-card .name { font-weight:900; font-size:1.12rem; color:#111; margin:.6rem 0 .15rem; }
.act-card .desc { color:#333; font-weight:500; font-size:.92rem; }
.panel { background:#fff; border:3px solid #111; border-radius:18px; padding:1.2rem 1.4rem; box-shadow:6px 6px 0 #111; }
.rank-row { display:flex; justify-content:space-between; padding:.65rem .2rem;
  border-bottom:2px solid #111; font-size:1.05rem; font-weight:600; color:#111; }
.rank-row:last-child { border-bottom:none; }
.medal { margin-right:.6rem; }
div[data-testid="stForm"] { background:#fff; border:3px solid #111; border-radius:18px;
  padding:1.4rem 1.6rem; box-shadow:6px 6px 0 #111; }
.stButton>button, div[data-testid="stFormSubmitButton"]>button {
  background:#ffd02e; color:#111; border:3px solid #111; border-radius:14px;
  box-shadow:4px 4px 0 #111; height:52px; font-weight:900; font-size:1.02rem; width:100%; }
.stButton>button:hover, div[data-testid="stFormSubmitButton"]>button:hover {
  background:#ff5d8f; color:#fff; border-color:#111; transform:translate(-1px,-1px); box-shadow:6px 6px 0 #111; }
input, div[data-baseweb="select"]>div { border:2.5px solid #111 !important; border-radius:12px !important; background:#fff !important; }
.tip { background:#c8f169; border:2.5px solid #111; border-radius:12px; box-shadow:4px 4px 0 #111;
  padding:.8rem 1.1rem; margin:.6rem 0; color:#111; font-weight:600; }

label, .stMarkdown p, div[data-testid="stWidgetLabel"] p { color:#111 !important; font-weight:700 !important; }
input { color:#111 !important; -webkit-text-fill-color:#111 !important; }
input::placeholder { color:#777 !important; -webkit-text-fill-color:#777 !important; opacity:1 !important; }
div[data-baseweb="select"] * { color:#111 !important; }
div[data-testid="stNumberInput"] input { color:#111 !important; }
.mascot { display:flex; gap:1.2rem; align-items:center; background:#fff; border:3px solid #111;
  border-radius:24px; box-shadow:8px 8px 0 #111; padding:1.2rem 1.5rem; margin-bottom:1.6rem; }
.mascot .bubble { background:#c8f169; border:3px solid #111; border-radius:18px; box-shadow:4px 4px 0 #111;
  padding:1rem 1.2rem; color:#111; font-weight:800; font-size:1.1rem; position:relative; }
.mascot .name { font-weight:900; color:#111; margin-bottom:.3rem; }
@keyframes bounce { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-8px)} }
.mascot svg { animation:bounce 1.6s ease-in-out infinite; flex:none; }
.foot { text-align:center; color:#555; font-weight:600; margin-top:3rem; font-size:.9rem; }
</style>
""",
    unsafe_allow_html=True,
)

def _secret(name):
    try:
        return st.secrets.get(name)
    except Exception:
        return None

_entered = st.session_state.get("entered")
if not _entered:
    st.markdown(
        """
    <div class="hero">
      <span class="badge">HONG KONG · SPORTS COMMUNITY</span>
      <h1>🏃 郁一郁 MoveMate</h1>
      <p>保持運動 · 享受健康生活 — 搵活動、報名、記錄，一站搞掂</p>
    </div>
    """,
    unsafe_allow_html=True,
    )



    _mascot_dates = _active_user_log_dates()
    _mascot_streak, _ = streaks(_mascot_dates)
    st.markdown(
    f"""
    <div class="mascot">
    <svg width="110" height="110" viewBox="0 0 110 110" aria-label="阿動">
      <ellipse cx="55" cy="62" rx="38" ry="36" fill="#3ddc84" stroke="#111" stroke-width="4"/>
      <ellipse cx="55" cy="76" rx="22" ry="18" fill="#fff6e5" stroke="#111" stroke-width="3"/>
      <circle cx="42" cy="52" r="9" fill="#fff" stroke="#111" stroke-width="3"/>
      <circle cx="68" cy="52" r="9" fill="#fff" stroke="#111" stroke-width="3"/>
      <circle cx="44" cy="54" r="4" fill="#111"/><circle cx="70" cy="54" r="4" fill="#111"/>
      <path d="M48 64 Q55 70 62 64" fill="none" stroke="#111" stroke-width="3.5" stroke-linecap="round"/>
      <path d="M30 34 Q55 18 80 34 L80 42 Q55 30 30 42 Z" fill="#ff5d8f" stroke="#111" stroke-width="3.5"/>
      <circle cx="55" cy="24" r="7" fill="#ffd02e" stroke="#111" stroke-width="3"/>
      <path d="M18 66 Q6 58 10 46" fill="none" stroke="#111" stroke-width="5" stroke-linecap="round"/>
      <path d="M92 66 Q104 58 100 46" fill="none" stroke="#111" stroke-width="5" stroke-linecap="round"/>
      <ellipse cx="40" cy="100" rx="10" ry="5" fill="#ffd02e" stroke="#111" stroke-width="3"/>
      <ellipse cx="70" cy="100" rx="10" ry="5" fill="#ffd02e" stroke="#111" stroke-width="3"/>
    </svg>
    <div>
      <div class="name">阿動 · 你嘅運動拍檔</div>
      <div class="bubble">{streak_message(_mascot_streak)}<br>今日郁一郁，聽日多謝自己！</div>
    </div>
    </div>
    """,
    unsafe_allow_html=True,
    )

    st.markdown('<div class="section"><h2>🔐 登入 / 連接運動記錄</h2>'
            '<div class="sub">登入後自動同步</div></div>',
            unsafe_allow_html=True)

    try:
        logged_in = st.user.is_logged_in
    except Exception:
        logged_in = False
    if logged_in:
        st.success(f"已登入：{st.user.get('name') or st.user.get('email')}")
        if st.button("登出", use_container_width=True):
            st.logout()
    else:
        login_cols = st.columns(2)
        with login_cols[0]:
            if st.button("Google 登入", use_container_width=True):
                try:
                    st.login("google")
                except Exception:
                    st.info("Google 登入即將推出")
        with login_cols[1]:
            if st.button("Microsoft 學校帳戶登入", use_container_width=True):
                try:
                    st.login("microsoft")
                except Exception:
                    st.info("Microsoft 登入即將推出")

    st.write("")
    school_email = st.text_input("電郵（學校或個人）", placeholder="例如 student@university.edu.hk")
    if st.button("寄登入連結", use_container_width=True):
        if "@" not in school_email:
            st.warning("請入正確電郵")
        else:
            sent, reason = send_login_link(school_email)
            if sent:
                st.success("登入連結已寄去你電郵，撳連結就入到")
            else:
                st.error(reason)
    if st.button("進入運動世界 →", use_container_width=True):
        st.session_state["entered"] = True
        st.rerun()
    st.stop()

connect_cols = st.columns(3)
strava_id = _secret("STRAVA_CLIENT_ID")
with connect_cols[0]:
    if strava_id:
        st.link_button(
            "Strava",
            "https://www.strava.com/oauth/authorize"
            f"?client_id={strava_id}&response_type=code&approval_prompt=auto"
            "&scope=read,activity:read_all"
            "&redirect_uri=https://luisqaqa-sport-app-app-8k8g8m.streamlit.app/",
        )
    else:
        st.button("Strava", disabled=True)
polar_id = _secret("POLAR_CLIENT_ID")
with connect_cols[1]:
    if polar_id:
        st.link_button(
            "Polar",
            "https://flow.polar.com/oauth2/authorization"
            f"?response_type=code&client_id={polar_id}&scope=accesslink.read_all",
        )
    else:
        st.button("Polar", disabled=True)
with connect_cols[2]:
    gh_id = _secret("GOOGLE_CLIENT_ID")
    gh_secret = _secret("GOOGLE_CLIENT_SECRET")
    app_url = "https://luisqaqa-sport-app-app-8k8g8m.streamlit.app/"
    if gh_id:
        st.link_button("Google Health", build_auth_url(gh_id, app_url))
    else:
        st.button("Google Health", disabled=True)
    code = st.query_params.get("code")
    if code and gh_id and gh_secret and "gh_synced" not in st.session_state:
        try:
            tokens = exchange_code(gh_id, gh_secret, app_url, code)
            points = fetch_exercises(tokens["access_token"])
            minutes = exercise_minutes(points)
            st.session_state["gh_synced"] = (len(points), minutes)
            st.query_params.clear()
            st.success(f"同步完成：{len(points)} 次運動，共 {minutes} 分鐘 🎉")
        except Exception as exc:
            st.error(f"同步失敗：{exc}")

totals = get_totals()
cols = st.columns(3)
for col, (label, value) in zip(
    cols,
    [("總報名人次", totals["signups"]), ("參加者", totals["participants"]),
     ("已記錄運動分鐘", totals["minutes"])],
):
    col.markdown(
        f'<div class="metric-card"><div class="label">{label}</div>'
        f'<div class="value">{value}</div><div class="accent"></div></div>',
        unsafe_allow_html=True,
    )

st.markdown('<div class="section"><h2>🔥 推介運動活動</h2>'
            '<div class="sub"></div></div>',
            unsafe_allow_html=True)
CARD_COLORS = ["#ffd02e", "#3ddc84", "#ff8fab", "#8ecae6", "#c8f169", "#b8a9ff", "#ffb703"]
for row_start in range(0, len(ACTIVITY_CARDS), 3):
    row = st.columns(3)
    for j, (col, (icon, name, desc)) in enumerate(zip(row, ACTIVITY_CARDS[row_start:row_start + 3])):
        color = CARD_COLORS[(row_start + j) % len(CARD_COLORS)]
        col.markdown(
            f'<div class="act-card" style="background:{color}"><div class="icon">{icon}</div>'
            f'<div class="name">{name}</div><div class="desc">{desc}</div></div>',
            unsafe_allow_html=True,
        )
    st.write("")

left, right = st.columns(2)
with left:
    st.markdown('<div class="section"><h2>📝 報名參加活動</h2>'
                '<div class="sub"></div></div>',
                unsafe_allow_html=True)
    with st.form("signup_form"):
        name = st.text_input("你的名字 *", placeholder="例如：陳小明")
        activity = st.selectbox("選擇活動 *", ACTIVITIES)
        email = st.text_input("聯絡電郵 *", placeholder="you@example.com")
        if st.form_submit_button("提交報名"):
            errors = validate_signup(name, email, activity)
            if errors:
                for e in errors:
                    st.error(e)
            elif save_signup(name, email, activity):
                _remember_active_email(email)
                st.success(f"多謝 {name.strip()}！成功報名參加 **{activity}** 🎉")
                st.rerun()
            else:
                st.warning(f"你已經報名參加咗 **{activity}**，唔使重複報名。")

with right:
    st.markdown('<div class="section"><h2>⏱️ 記錄運動</h2>'
                '<div class="sub"></div></div>',
                unsafe_allow_html=True)
    with st.form("log_form"):
        log_email = st.text_input("報名時用嘅電郵 *", placeholder="you@example.com")
        log_activity_name = st.selectbox("活動", ACTIVITIES, key="log_activity")
        minutes = st.number_input("運動分鐘數", min_value=1, max_value=1440, value=30)
        if st.form_submit_button("記錄運動"):
            if log_activity(log_email, log_activity_name, minutes):
                _remember_active_email(log_email)
                st.success(f"已記錄 {minutes} 分鐘嘅{log_activity_name}！")
                st.rerun()
            else:
                st.error("未報名呢項活動，或者電郵唔啱。請先報名。")

left, right = st.columns(2)
with left:
    st.markdown('<div class="section"><h2>📊 運動參與統計</h2>'
                '<div class="sub"></div></div>',
                unsafe_allow_html=True)
    by_activity = get_signups_by_activity()
    if by_activity:
        chart = pd.DataFrame(by_activity, columns=["活動", "報名人次"]).set_index("活動")
        st.bar_chart(chart, color="#2ec4b6")
    else:
        st.info("暫時未有報名記錄，成為第一個報名嘅人啦！")

with right:
    st.markdown('<div class="section"><h2>🏆 運動排行榜</h2>'
                '<div class="sub"></div></div>',
                unsafe_allow_html=True)
    leaderboard = get_leaderboard()
    if leaderboard:
        st.markdown(leaderboard_html(leaderboard), unsafe_allow_html=True)
    else:
        st.info("暫時未有運動記錄，記錄咗運動就會出現喺排行榜。")
    log_dates = _active_user_log_dates()
    current_streak, longest_streak = streaks(log_dates)
    st.markdown(
        f'<div class="panel"><b>{streak_message(current_streak)}</b>'
        f'<div class="sub">最長連續紀錄：{longest_streak} 日</div></div>',
        unsafe_allow_html=True,
    )

st.markdown('<div class="section"><h2>📈 參與分析</h2>'
            '<div class="sub">回頭率：至少兩個唔同日子有記錄嘅參加者比例</div></div>',
            unsafe_allow_html=True)
summary = participation_summary(get_participant_ids(), get_activity_log_rows())
if summary["active"]:
    def _pct(value):
        return f"{value:.0%}" if value is not None else "—"

    cols = st.columns(3)
    for col, (label, value) in zip(
        cols,
        [("回頭率", _pct(summary["return_rate"])),
         ("報名後有記錄", _pct(summary["activation_rate"])),
         ("每位活躍參加者分鐘", f"{summary['minutes_per_active']:.0f}")],
    ):
        col.markdown(
            f'<div class="metric-card"><div class="label">{label}</div>'
            f'<div class="value">{value}</div><div class="accent"></div></div>',
            unsafe_allow_html=True,
        )
    left, right = st.columns(2)
    with left:
        st.markdown("**每星期運動分鐘**（星期一為一星期開始）")
        weekly = pd.DataFrame(
            summary["weekly_minutes"], columns=["星期", "分鐘"]
        ).set_index("星期")
        st.bar_chart(weekly, color="#ff5d8f")
    with right:
        st.markdown("**參加者活躍程度**（按有記錄嘅日數）")
        segments = pd.DataFrame(
            summary["segments"], columns=["活躍程度", "人數"]
        ).set_index("活躍程度")
        st.bar_chart(segments, color="#3ddc84")
else:
    st.info("暫時未有運動記錄，有記錄之後就會計到回頭率同每星期趨勢。")

st.markdown('<div class="section"><h2>📍 附近運動場地</h2>'
            '<div class="sub"></div></div>', unsafe_allow_html=True)
st.map(FACILITIES, color="#ff7a45")

left, right = st.columns(2)
with left:
    st.markdown('<div class="section"><h2>🎯 個人化運動建議</h2>'
                '<div class="sub"></div></div>',
                unsafe_allow_html=True)
    fitness_level = st.slider("你而家體能有幾好？ (1-10)", 1, 10, 5)
    if st.button("獲取建議"):
        label, advice = generate_fitness_advice(fitness_level)
        st.success(f"**{label}**：{advice}")

with right:
    st.markdown('<div class="section"><h2>💡 運動小貼士</h2>'
                '<div class="sub"></div></div>', unsafe_allow_html=True)
    for tip in [
        "每星期做最少 150 分鐘中等強度運動",
        "運動前後記得做熱身同拉筋",
        "飲足夠水，保持身體水分",
        "設定目標，逐步提升運動量",
    ]:
        st.markdown(f'<div class="tip">{tip}</div>', unsafe_allow_html=True)

st.markdown('<div class="section"><h2>🗓️ 運動日曆</h2>'
            '<div class="sub">有做運動嗰日會上色</div></div>',
            unsafe_allow_html=True)
from datetime import date as _date
_today = _date.today()
_cal_dates = _active_user_log_dates()
_grid = month_grid(_today.year, _today.month, _cal_dates)
_header = "".join(f'<div style="text-align:center;font-weight:900">{d}</div>' for d in ["一","二","三","四","五","六","日"])
_cells = ""
for _week in _grid:
    for _day, _active in _week:
        if _day is None:
            _cells += '<div></div>'
        elif _active:
            _cells += f'<div style="background:#3ddc84;border:2.5px solid #111;border-radius:10px;text-align:center;padding:.5rem 0;font-weight:900;color:#111">{_day}</div>'
        else:
            _cells += f'<div style="background:#fff;border:2.5px solid #111;border-radius:10px;text-align:center;padding:.5rem 0;font-weight:700;color:#111">{_day}</div>'
st.markdown(
    f'<div class="panel"><b>{_today.year}年{_today.month}月</b>'
    f'<div style="display:grid;grid-template-columns:repeat(7,1fr);gap:.4rem;margin-top:.8rem">{_header}{_cells}</div></div>',
    unsafe_allow_html=True,
)


if "vbs" not in st.session_state:
    st.session_state["vbs"] = VirtualBookingSystem()
vbs = st.session_state["vbs"]

st.markdown('<div class="section"><h2>🧾 訂場收據換 MM Point</h2>'
            '<div class="sub">核實簽名收據後計分 · 參加者 1 分，協助或帶領 2 分 · 未核實或重複收據 0 分</div></div>',
            unsafe_allow_html=True)
with st.form("receipt_form"):
    receipt_id = st.text_input("Booking ID", placeholder="例如 12345678")
    receipt_user = st.text_input("User ID", placeholder="例如 user001")
    receipt_facility = st.text_input("Facility Name", placeholder="例如 Half Basketball Court A")
    teammates = st.text_input("一齊玩嘅同學 User ID（用逗號分開）", placeholder="例如 user002, user003")
    receipt_role = st.selectbox("你嘅角色", ["participant", "enabler", "leader"],
                                format_func=lambda r: {"participant": "參加者", "enabler": "協助", "leader": "帶領"}[r])
    receipt_submit = st.form_submit_button("提交收據")
if receipt_submit:
    claimed = st.session_state.setdefault("claimed_receipts", set())
    booking_id = receipt_id.strip()
    if not booking_id.isdigit() or not receipt_user.strip():
        st.warning("請入正確 Booking ID 同 User ID")
    elif booking_id in claimed:
        st.warning("呢張收據已經計過分，唔可以重複")
    else:
        receipt = vbs.receipts.get(booking_id)
        public_key = vbs.public_key
        pts, verified = award_points_for_signed_receipt(
            receipt,
            public_key,
            role=receipt_role,
            claimed_ids=claimed,
            expected_user_id=receipt_user,
        )
        if not verified:
            st.error("收據簽名未能核實。請先用下面嘅虛擬訂場系統產生已簽名收據，再提交同一個 Booking ID 同 User ID。")
        else:
            claimed.add(booking_id)
            team = [t.strip() for t in teammates.split(",") if t.strip()]
            facility_label = receipt_facility or (receipt or {}).get("facility") or "場地"
            st.success(f"收據已記錄：{facility_label}，加 {pts} MM Point 🎉"
                       + (f"；{len(team)} 位同學一齊計分" if team else "")
                       + "。MM Point 15–25 分可換小禮物")


st.markdown('<div class="section"><h2>🏟️ 虛擬訂場系統（模擬）</h2>'
            '<div class="sub">模擬訂場 → 簽名收據 → 每人自己簽到 → 換 MM Point（示範，非官方）</div></div>',
            unsafe_allow_html=True)
st.caption("獨立訂場系統：https://university-booking-system.streamlit.app/")
with st.form("virtual_booking"):
    vb_user = st.text_input("User ID", placeholder="例如 user001")
    vb_facility = st.selectbox("Facility Name", BOOKING_FACILITIES)
    vb_hours = st.number_input("小時", min_value=1, max_value=4, value=1)
    vb_submit = st.form_submit_button("訂場並生成收據")
if vb_submit:
    receipt = vbs.book(vb_user.strip(), "", vb_facility, hours=int(vb_hours))
    _pts, ok = award_points_for_signed_receipt(
        receipt,
        vbs.public_key,
        role="participant",
        claimed_ids=set(),
        expected_user_id=vb_user,
    )
    st.success(f"Booking ID {receipt['booking_id']} · {receipt['facility']} · "
               f"條碼 {receipt['barcode']} · 簽名核實 {'✅' if ok else '❌'} · "
               "請用上面表格提交呢張已簽名收據先會計 MM Point")


st.markdown('<div class="section"><h2>💛 大專運動交友</h2>'
            '<div class="sub">搵波友、跑友、gym 友 · 同校優先</div></div>',
            unsafe_allow_html=True)
with st.form("buddy_profile"):
    buddy_name = st.text_input("你嘅暱稱")
    buddy_uni = st.selectbox("院校", ["請選擇", "HKU", "CUHK", "HKUST", "PolyU", "CityU", "HKBU", "LingU", "EdUHK", "其他"])
    buddy_sports = st.multiselect("你玩咩運動", ["籃球", "跑步", "羽毛球", "游泳", "健身", "瑜伽", "單車", "行山"])
    buddy_level = st.slider("運動水平 (1-10)", 1, 10, 5)
    buddy_submit = st.form_submit_button("搵運動拍檔")
if buddy_submit and buddy_name.strip() and buddy_sports:
    demo_buddies = [
        {"name": "阿明", "university": "示範大學", "sports": ["籃球", "健身"], "level": 6},
        {"name": "小怡", "university": "示範大學", "sports": ["跑步", "瑜伽"], "level": 4},
        {"name": "Ken", "university": "HKU", "sports": ["籃球", "跑步"], "level": 7},
        {"name": "Mandy", "university": "CUHK", "sports": ["羽毛球", "游泳"], "level": 5},
    ]
    me = {"name": buddy_name.strip(), "university": buddy_uni,
          "sports": buddy_sports, "level": buddy_level}
    matches = rank_matches(me, demo_buddies)
    if matches:
        for buddy, score in matches:
            shared = "、".join(set(buddy_sports) & set(buddy["sports"]))
            st.markdown(
                f'<div class="panel"><b>{escape_html(buddy["name"])}</b> · {escape_html(buddy["university"])}'
                f'<div class="sub">共同運動：{escape_html(shared)} · 水平 {escape_html(buddy["level"])}/10</div>'
                f'<b>配對度 {escape_html(score)}%</b></div>',
                unsafe_allow_html=True,
            )
            st.write("")
    else:
        st.info("暫時搵唔到啱嘅拍檔，試下揀多幾樣運動。")
    st.caption("示範檔案，登入通咗之後會換成真用戶配對同聊天。")


st.markdown(
    '<div class="foot">MoveMate · Sport Participation Assistant · Built with Python & Streamlit · '
    '</div>',
    unsafe_allow_html=True,
)
