# app.py
# ממשק Streamlit משותף לשתי הגרסאות. הממשק לא יודע באיזה מנוע מדובר:
# הוא קורא רק ל-start, send ו-finish. הפעלה: streamlit run app.py
import time, html, re, base64
from datetime import date
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go
import common as C
import dimensions as D
from agent_raw import RawEngine
from agent_adk import AdkEngine

ENGINES = {"בלי SDK (google-genai)": RawEngine, "עם SDK (Google ADK)": AdkEngine}
HERE = Path(__file__).parent
KIND_LABELS = {"quick": "בחירה מהירה", "projective": "שאלה השלכתית", "rating": "שאלון קצר",
               "open": "שאלה אישית", "situational": "שאלת מצב", "thinking": "שאלת חשיבה",
               "task": "משימה מעשית", "memory_show": "משימת זיכרון", "memory_recall": "משימת זיכרון",
               "distinguish": "שאלה ממוקדת"}
STAGES = ["חטיבת ביניים", "תיכון", "אחרי תיכון", "סטודנט", "עובד", "אחר"]
NAVY, GOLD, INK = "#14213D", "#B8975A", "#2B2B30"

# סמל המכון (SVG קטן), מופיע בראש כל מסך
EMBLEM = """<svg viewBox="0 0 48 48" class="emblem"><circle cx="24" cy="24" r="22" fill="none" stroke="currentColor" stroke-width="1"/>
<circle cx="24" cy="24" r="17" fill="none" stroke="currentColor" stroke-width=".6" opacity=".6"/>
<path d="M24 11 L33 24 L24 37 L15 24 Z" fill="none" stroke="currentColor" stroke-width="1.2"/><circle cx="24" cy="24" r="2.2" fill="currentColor"/></svg>"""
# אייקונים דקים לשלבי התהליך ולסעיפי הסיכום
ICON = {k: f'<svg viewBox="0 0 24 24" class="ico">{p}</svg>' for k, p in {
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
    "chat": '<path d="M4 5h16v10H9l-5 4z"/><path d="M8 9h8M8 12h5"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "brain": '<path d="M9 4a3 3 0 0 0-3 3 3 3 0 0 0-2 5 3 3 0 0 0 2 5 3 3 0 0 0 3 3h1V4z"/><path d="M15 4a3 3 0 0 1 3 3 3 3 0 0 1 2 5 3 3 0 0 1-2 5 3 3 0 0 1-3 3h-1V4z"/>',
    "heart": '<path d="M12 20s-7-4.5-7-10a4 4 0 0 1 7-2.5A4 4 0 0 1 19 10c0 5.5-7 10-7 10z"/>',
    "star": '<path d="M12 3l2.6 5.6 6 .7-4.5 4.1 1.2 6L12 16.5 6.7 19.4l1.2-6L3.4 9.3l6-.7z"/>',
    "compass": '<circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/>',
    "eye": '<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "shield": '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
}.items()}

st.set_page_config(page_title="פרופיל אישיות והתאמה מקצועית", page_icon=str(HERE / "images" / "icon.png"),
                   layout="centered", initial_sidebar_state="collapsed")


@st.cache_resource
def fonts_css() -> str:
    """הגופנים (תיקיית fonts) מוטמעים בתוך ה-CSS, כך שהם עובדים גם בלי גישה לאינטרנט או עם סינון."""
    hebrew = "unicode-range: U+0590-05FF, U+200C-2010, U+20AA, U+25CC, U+FB1D-FB4F;"
    faces = []
    for f in sorted((HERE / "fonts").glob("*.woff2")):
        family, subset = f.stem.split("-")  # למשל Heebo-hebrew
        data = base64.b64encode(f.read_bytes()).decode()
        faces.append(f"@font-face {{font-family:'{family}'; font-weight:100 900; font-display:swap; "
                     f"src:url(data:font/woff2;base64,{data}) format('woff2'); {hebrew if subset == 'hebrew' else ''}}}")
    return "\n".join(faces)


st.markdown(f"<style>{fonts_css()}\n{(HERE / 'style.css').read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)
ss = st.session_state  # קיצור. ב-Streamlit הסקריפט רץ מחדש בכל לחיצה, ולכן המצב נשמר כאן
ss.setdefault("screen", "welcome")


# ---------- פונקציות עזר לתצוגה ----------
def reset():
    """מתחיל מחדש (למשל בהחלפת מנוע)."""
    for key in list(ss.keys()):
        if key != "engine_name":
            del ss[key]
    ss.screen = "welcome"


def show(markup: str):
    st.markdown(markup, unsafe_allow_html=True)


def to_html(text: str) -> str:
    """ממיר טקסט פשוט ל-HTML בטוח (פסקאות, שבירת שורות ומודגש)."""
    safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", html.escape(text or ""))
    return "<p>" + safe.replace("\n\n", "</p><p>").replace("\n", "<br>") + "</p>"


def g(male: str, female: str) -> str:
    """בוחר ניסוח לפי לשון הפנייה שנבחרה בטופס."""
    return female if ss.get("info", {}).get("gender") == "נקבה" else male


def topbar():
    """פס עליון קבוע: סמל המכון, ושם המנוע הפעיל (שימושי בהצגת המטלה)."""
    engine = ss.get("engine_name", list(ENGINES)[0]).split(" (")[0]
    show(f'<div class="topbar"><div class="brand">{EMBLEM}<span>מכון<b>פרופיל</b></span></div>'
         f'<div class="engine-pill">מנוע: {engine}</div></div>')


def call(fn, *args):
    """מריץ פעולה של המנוע עם הודעת המתנה, ומציג שגיאה ברורה אם משהו נכשל."""
    try:
        with st.spinner("רגע, מעבדים את התשובה..."):
            return fn(*args)
    except Exception as e:
        st.error(f"הייתה בעיה בפנייה למודל: {e}")
        st.stop()


# ---------- סרגל צד: בחירת מנוע ----------
with st.sidebar:
    show('<div class="side-title">מנוע הסוכן</div>')
    name = st.radio("בחירת מנוע", list(ENGINES), key="engine_name", label_visibility="collapsed")
    if ss.get("active_engine") not in (None, name):
        reset()  # החלפת מנוע מתחילה סשן חדש
    show('<p class="side-note">שתי הגרסאות מתנהגות אותו דבר. ההבדל הוא רק במנגנון הסוכן. החלפת מנוע מתחילה סשן חדש.</p>')


# ---------- מסך 1: פתיחה ----------
def welcome():
    topbar()
    show(f'''<section class="hero fade">{EMBLEM}
      <div class="eyebrow">אבחון אישי · מקצועי · מעמיק</div>
      <h1>פרופיל אישיות<br><em>והתאמה מקצועית</em></h1>
      <p class="lead">שיחה אישית ומודרכת, משימות חשיבה ומצבים מהחיים, ובסופה דוח מפורט:
      אישיות, חוזקות, ואילו כיוונים מקצועיים באמת מתאימים.</p>
      <div class="hero-meta"><span>כ-40 דקות</span><i></i><span>44 שאלות ומשימות</span><i></i><span>דוח אישי מלא</span></div>
    </section>''')
    if not C.API_KEY:
        st.warning("לא נמצא מפתח API. יש להוסיף לקובץ .env (או ל-Secrets בענן) שורה: GEMINI_API_KEY=המפתח")
    _, mid, _ = st.columns([1, 1.4, 1])
    if mid.button("התחלת האבחון", type="primary", use_container_width=True):
        ss.screen = "init"
        st.rerun()
    steps = [("01", "user", "היכרות", "כמה פרטים בסיסיים, ותמונות לפי בחירה"),
             ("02", "chat", "הסשן", "שאלות, משימות ודילמות, בקצב אישי"),
             ("03", "chart", "הדוח", "פרופיל מלא, גרפים ושלוש המלצות מנומקות")]
    show('<div class="section-title"><span>איך זה עובד</span></div><div class="steps">' + "".join(
        f'<div class="step"><div class="num">{n}</div>{ICON[i]}<h4>{t}</h4><p>{d}</p></div>' for n, i, t, d in steps) + '</div>')
    gets = [("eye", "פרופיל אישיות", "34 תכונות אופי, מנותחות מתוך התשובות"),
            ("brain", "פרופיל קוגניטיבי", "10 סוגי חשיבה, ברמת קושי מסתגלת"),
            ("target", "25 מדדי התאמה", "מעבודה טכנולוגית ועד הוראה וטיפול"),
            ("compass", "3 המלצות מקצועיות", "כל אחת מנומקת בתשובות ובמשימות")]
    show('<div class="section-title"><span>מה מקבלים בסוף</span></div><div class="gets">' + "".join(
        f'<div class="get">{ICON[i]}<div><h4>{t}</h4><p>{d}</p></div></div>' for i, t, d in gets) + '</div>')
    show('<div class="fineprint">אפשר לעצור בכל רגע ולקבל סיכום. האבחון חובבני, לשם סקרנות והנאה, ואינו מחליף אבחון מקצועי.</div>')


# ---------- מסך 2: אתחול (טופס רגיל, בלי מודל) ----------
def init_form():
    topbar()
    show('<div class="page-head fade"><div class="eyebrow">שלב 1 מתוך 3</div><h2>היכרות קצרה</h2>'
         '<p>הפרטים עוזרים להתאים את השאלות לגיל ולשלב בחיים.</p></div>')
    with st.form("init"):
        show('<div class="form-section">פרטים אישיים</div>')
        c1, c2 = st.columns([2, 1])
        name = c1.text_input("שם או כינוי (לא חובה)")
        age = c2.number_input("גיל", min_value=1, max_value=120, value=17, step=1)
        c3, c4 = st.columns([2, 1])
        stage = c3.selectbox("שלב בחיים", STAGES)
        gender = c4.radio("איך לפנות אליך?", ["בלשון זכר", "בלשון נקבה"], horizontal=True)
        occupation = st.text_area("עיסוק או לימודים היום, ומה כבר נוסה בעבר?", height=90)
        show('<div class="form-section">תמונות <small>(כל אחת לא חובה, אפשר לדלג)</small></div>')
        cols = st.columns(3)
        specs = [("face", "תמונת פנים", "קריאת תווי פנים וצורת העיניים"),
                 ("palm", "כף יד", "קריאה בכף היד וצורת האצבעות"),
                 ("handwriting", "כתב יד", "3 משפטים בכתב יד על משהו שאוהבים לעשות, מצולמים")]
        uploads = {}
        for col, (key, title, hint) in zip(cols, specs):
            col.markdown(f'<div class="upload-head"><b>{title}</b><span>{hint}</span></div>', unsafe_allow_html=True)
            uploads[key] = col.file_uploader(title, type=["png", "jpg", "jpeg"], key=f"up_{key}", label_visibility="collapsed")
        submitted = st.form_submit_button("המשך לסשן", type="primary", use_container_width=True)
    if submitted:
        if age < 12:
            st.info("תודה על ההתעניינות! הכלי מיועד מגיל 12 ומעלה.")
            return
        info = {"name": name.strip(), "age": int(age), "stage": stage, "occupation": occupation.strip(),
                "gender": gender.split()[-1]}  # "זכר" או "נקבה"
        images = {k: (f.getvalue(), f.type) for k, f in uploads.items() if f}
        ss.engine = ENGINES[ss.engine_name]()
        ss.active_engine = ss.engine_name
        ss.info = info
        show_reply(call(ss.engine.start, info, images))
        ss.screen = "session"
        st.rerun()


def show_reply(reply: C.Reply):
    """שומר את התשובה החדשה, ומאפס את שעון זמן התגובה."""
    ss.reply = reply
    ss.setdefault("history", []).append(("השאלה", reply.text))
    ss.q_start = time.time()


def answer(text: str):
    """שולח תשובה למנוע ועובר לשאלה הבאה (או לסיכום)."""
    if not text.strip():
        return
    ss.history.append(("התשובה שלך", text))
    reply = call(ss.engine.send, text, time.time() - ss.q_start)
    show_reply(reply)
    if reply.finished:
        ss.summary = call(ss.engine.finish)
        ss.screen = "summary"
    st.rerun()


# ---------- מסך 3: הסשן ----------
def session_screen():
    topbar()
    r: C.Reply = ss.reply
    pct = int(100 * r.done / max(r.total, 1))
    current = min(r.done + 1, r.total)
    show(f'<div class="progress-wrap"><div class="progress-text"><span>שאלה <b>{current}</b> מתוך {r.total}</span>'
         f'<span>{pct}%</span></div><div class="progress"><div style="width:{pct}%"></div></div></div>')
    label = KIND_LABELS.get(r.kind, "שיחה")
    show(f'<div class="question fade"><div class="tag">{label}</div><div class="q-text">{to_html(r.text)}</div></div>')
    n = len(ss.history)  # מפתח ייחודי לכל שאלה, כדי שהרכיבים יתאפסו
    if r.ui == "images":
        cols = st.columns(len(r.options) or 1)
        for col, (label, file) in zip(cols, r.options.items()):
            col.image(str(HERE / "images" / file), use_container_width=True)
            if col.button(label, key=f"img{n}{label}", use_container_width=True):
                answer(f"בחרתי: {label}")
    elif r.ui == "colors":
        with st.container(border=True):
            show('<div class="swatches">' + "".join(
                f'<div class="sw"><span style="background:{c}"></span><small>{k}</small></div>' for k, c in D.COLORS.items()) + '</div>')
            color = st.pills("בחירת צבע", list(D.COLORS), key=f"color{n}", label_visibility="collapsed")
            why = st.text_input(g("ולמה? (או כתוב צבע אחר)", "ולמה? (או כתבי צבע אחר)"), key=f"why{n}")
            if st.button("שליחה", type="primary", key=f"send{n}"):
                answer(f"הצבע שלי: {color or ''}. {why}")
    elif r.ui == "ratings":
        with st.form(f"rate{n}"):
            show('<div class="scale-legend"><span>1 · בכלל לא נכון לגביי</span><span>5 · נכון מאוד</span></div>')
            values = []
            for i, s in enumerate(r.statements):
                show(f'<div class="statement"><b>{i + 1:02d}</b>{html.escape(s)}</div>')
                values.append(st.radio(s, [1, 2, 3, 4, 5], index=2, horizontal=True, key=f"r{n}{i}", label_visibility="collapsed"))
            if st.form_submit_button("שליחה", type="primary"):
                answer("\n".join(f"{i + 1}. {s}: {v}" for i, (s, v) in enumerate(zip(r.statements, values))))
    else:  # טקסט חופשי, ובשאלת הלחץ גם טיימר
        if r.ui == "timer":
            components.html(TIMER_HTML, height=74)
        with st.form(f"ans{n}", clear_on_submit=True):
            text = st.text_area("התשובה שלך", key=f"t{n}", height=130, label_visibility="collapsed", placeholder=g("כתוב כאן את התשובה שלך...", "כתבי כאן את התשובה שלך..."))
            if st.form_submit_button("שליחה", type="primary"):
                answer(text)
    with st.expander("היסטוריית השיחה"):
        for who, text in ss.history:
            show(f'<div class="hist {"me" if who == "התשובה שלך" else ""}"><b>{who}</b>{to_html(text)}</div>')
    stop_button()


def stop_button():
    """עצירה מוקדמת, עם אישור."""
    if not ss.get("confirm_stop"):
        if st.button(g("עצור וקבל סיכום", "עצרי וקבלי סיכום"), key="stop"):
            ss.confirm_stop = True
            st.rerun()
    else:
        st.warning("לעצור עכשיו? הסיכום ייכתב לפי מה שנבדק עד כה.")
        c1, c2 = st.columns(2)
        if c1.button("כן, לסיכום", type="primary", use_container_width=True):
            ss.summary = call(ss.engine.finish)
            ss.screen = "summary"
            st.rerun()
        if c2.button("המשך בסשן", use_container_width=True):
            ss.confirm_stop = False
            st.rerun()


# טיימר של 60 שניות בשאלת הלחץ (עיגול שמתרוקן)
TIMER_HTML = """<div style="display:flex;align-items:center;justify-content:center;gap:14px;direction:rtl;font-family:Heebo,'Segoe UI',sans-serif">
<svg width="52" height="52" viewBox="0 0 52 52"><circle cx="26" cy="26" r="22" fill="none" stroke="#E8E1D4" stroke-width="3"/>
<circle id="c" cx="26" cy="26" r="22" fill="none" stroke="#B8975A" stroke-width="3" stroke-linecap="round"
 stroke-dasharray="138.2" transform="rotate(-90 26 26)"/></svg><div id="t" style="font-size:17px;color:#14213D;letter-spacing:.3px"></div></div>
<script>let s=60;const t=document.getElementById('t'),c=document.getElementById('c');
const f=()=>{t.innerHTML=s>0?'שאלה בזמן מוגבל · נותרו <b>'+s+'</b> שניות':'הזמן נגמר, אפשר לסיים לכתוב';
c.style.strokeDashoffset=138.2*(1-s/60);if(s-->0)setTimeout(f,1000)};f();</script>"""


# ---------- מסך 4: הסיכום ----------
SECTIONS = [("personality", "eye", "פרופיל אישיות"), ("cognitive", "brain", "פרופיל קוגניטיבי"),
            ("emotional_social", "heart", "אינטליגנציה רגשית וכישורים חברתיים"),
            ("strengths_weaknesses", "star", "חוזקות וחולשות"), ("values_motivation", "compass", "ערכים ומוטיבציה"),
            ("popular_methods", "user", "מה גילו השיטות הפופולריות"), ("confidence", "shield", "רמת ביטחון")]
FONT = dict(family="Heebo, 'Segoe UI', sans-serif", color=INK, size=13)


def charts(s: C.Summary):
    """גרף רדאר לקטגוריות וגרף עמודות להתאמה התעסוקתית, כל אחד בכרטיס."""
    if s.categories:  # ציון לכל קטגוריה: מד אופקי עם מספר ומילה, קל לקריאה
        level = lambda v: "גבוה" if v >= 3.7 else "בינוני" if v >= 2.6 else "נמוך"
        rows = "".join(f'<div class="meter"><div class="m-head"><span>{k}</span><b>{v:.1f}<small> / 5 · {level(v)}</small></b></div>'
                       f'<div class="m-bar"><div style="width:{(v - 1) / 4 * 100:.0f}%"></div></div></div>'
                       for k, v in sorted(s.categories.items(), key=lambda kv: -kv[1]))
        show(f'<div class="meters"><div class="card-title">ציון לפי תחום</div>'
             f'<p class="card-sub">סולם 1 עד 5. 3 הוא ממוצע; מעל 3.7 נחשב חוזקה בולטת.</p>{rows}</div>')
    if s.fits:
        fits = dict(sorted(s.fits.items(), key=lambda kv: kv[1]))
        top3 = sorted(fits.values())[-min(3, len(fits))]  # הסף של 3 המובילים (או פחות, בסשן קצר)
        colors = [GOLD if v >= top3 else NAVY for v in fits.values()]  # 3 המובילים בזהב
        bars = go.Figure(go.Bar(x=list(fits.values()), y=list(fits), orientation="h", marker=dict(color=colors),
                                text=[f"{v:.1f}" for v in fits.values()], textposition="outside", cliponaxis=False,
                                hovertext=[s.fit_notes.get(k, "") for k in fits], hoverinfo="text", name=""))
        bars.update_layout(xaxis=dict(range=[1, 5], gridcolor="#EFE9DE", zeroline=False), paper_bgcolor="rgba(0,0,0,0)",
                           plot_bgcolor="rgba(0,0,0,0)", font=FONT, bargap=.45, height=26 * len(fits) + 60,
                           margin=dict(l=190, r=10, t=10, b=30))
        with st.container(border=True):
            show('<div class="card-title">25 מדדי ההתאמה התעסוקתית</div>'
                 '<p class="card-sub">ככל שהעמודה ארוכה יותר, ההתאמה גבוהה יותר (סולם 1 עד 5). שלושת המובילים בזהב. מעבר עם העכבר מציג נימוק.</p>')
            st.plotly_chart(bars, use_container_width=True, config={"displayModeBar": False})


def summary_html(s: C.Summary) -> str:
    """הסיכום כקובץ HTML להורדה."""
    t = s.text
    parts = [f"<h1>הסיכום של {html.escape(s.name or 'המשתמש')}</h1>", f"<h2>השורה התחתונה</h2><p>{html.escape(t.bottom_line)}</p>"]
    parts.append("<h2>המלצות</h2>" + "".join(f"<h3>{html.escape(r.title)}</h3><p>{html.escape(r.reasoning)}</p><p>{html.escape(r.comparison)}</p>" for r in t.recommendations))
    parts += [f"<h2>{title}</h2><p>{html.escape(getattr(t, key))}</p>" for key, _, title in SECTIONS]
    parts.append("<h2>התאמה תעסוקתית</h2><ul>" + "".join(f"<li>{k}: {v} · {html.escape(s.fit_notes.get(k, ''))}</li>" for k, v in s.fits.items()) + "</ul>")
    parts.append(f"<p><i>{html.escape(t.closing)}</i></p>")
    return (f'<html dir="rtl"><meta charset="utf-8"><body style="font-family:Segoe UI,sans-serif;max-width:760px;'
            f'margin:40px auto;color:{INK};line-height:1.8">{"".join(parts)}</body></html>')


def summary_screen():
    topbar()
    s: C.Summary = ss.summary
    show(f'<section class="hero report fade">{EMBLEM}<div class="eyebrow">דוח אישי · {date.today():%d.%m.%Y}</div>'
         f'<h1>{html.escape(s.name or "הפרופיל האישי")}</h1><p class="lead">פרופיל אישיות והתאמה מקצועית</p></section>')
    t = s.text
    if not t:
        st.error("כתיבת הסיכום נכשלה, אבל הציונים חושבו. אפשר לנסות שוב.")
        if st.button("ניסיון נוסף"):
            ss.summary = call(ss.engine.finish)
            st.rerun()
        charts(s)
        return
    show(f'<div class="quote"><div class="q-mark">”</div><div class="eyebrow">השורה התחתונה</div>{to_html(t.bottom_line)}</div>')
    top = sorted(s.fits.items(), key=lambda kv: -kv[1])[:3]  # שלושת מדדי ההתאמה הגבוהים
    show('<div class="stats">' + "".join(f'<div class="stat"><div class="val">{v:.1f}<small>/5</small></div><div class="lbl">{k}</div></div>'
                                         for k, v in top) + '</div>')
    show('<div class="section-title"><span>המלצות למקצוע</span></div>')
    for i, r in enumerate(t.recommendations, 1):
        show(f'<div class="rec fade"><div class="rec-num">{i:02d}</div><div class="rec-body"><div class="tag">{html.escape(r.family)}</div>'
             f'<h3>{html.escape(r.title)}</h3>{to_html(r.reasoning)}<div class="compare"><b>למה דווקא זה:</b> {html.escape(r.comparison)}</div></div></div>')
    show('<div class="section-title"><span>הפרופיל במבט אחד</span></div>')
    charts(s)
    show('<div class="section-title"><span>הדוח המלא</span></div>')
    for key, icon, title in SECTIONS:
        show(f'<div class="section-card"><div class="sc-head">{ICON[icon]}<h3>{title}</h3></div>{to_html(getattr(t, key))}</div>')
    with st.expander("טבלת התאמה תעסוקתית מלאה, עם נימוקים"):
        rows = "".join(f"<tr><td>{k}</td><td class='score'>{v:.1f}</td><td>{html.escape(s.fit_notes.get(k, ''))}</td></tr>"
                       for k, v in sorted(s.fits.items(), key=lambda kv: -kv[1]))
        show(f'<table class="fit"><tr><th>מדד</th><th>ציון</th><th>נימוק</th></tr>{rows}</table>')
    show(f'<div class="fineprint">{html.escape(t.closing)}</div>')
    c1, c2 = st.columns(2)
    c1.download_button("הורדת הדוח (HTML)", summary_html(s), file_name="report.html", mime="text/html", type="primary", use_container_width=True)
    if c2.button("סשן חדש", use_container_width=True):
        reset()
        st.rerun()


{"welcome": welcome, "init": init_form, "session": session_screen, "summary": summary_screen}[ss.screen]()
