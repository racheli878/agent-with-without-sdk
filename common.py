# common.py
# כל מה שמשותף לשתי הגרסאות: הגדרות מודל, הוראות לסוכנים, סכמות JSON,
# מצב הסשן (סוללה, ראיות, פרופיל), הכלים של המראיין וחישובי הציונים.
# ההבדל היחיד בין agent_raw.py ל-agent_adk.py הוא *איך* מפעילים את המודל.
import os, re, json, random, statistics
from dataclasses import dataclass, field
from typing import Literal
from dotenv import load_dotenv
from google.genai import types
from pydantic import BaseModel
import dimensions as D

# ---------- הגדרות ----------
load_dotenv()  # טוען את GEMINI_API_KEY מקובץ .env
# בענן (Streamlit Cloud) המפתח נשמר ב-Secrets ולא בקובץ .env, אז מעתיקים אותו למשתני הסביבה
try:
    import streamlit as st
    if "GEMINI_API_KEY" in st.secrets:
        os.environ.setdefault("GEMINI_API_KEY", st.secrets["GEMINI_API_KEY"])
except Exception:
    pass  # הרצה מקומית בלי Secrets: המפתח מגיע מ-.env
API_KEY = os.getenv("GEMINI_API_KEY", "")  # שתי הספריות קוראות את המפתח מהשם הזה
os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "FALSE")  # להשתמש ב-Gemini API ולא בענן

# תיקון למחשב עם סינון אינטרנט (כמו נטפרי): מופעל רק אם ב-.env יש NETFREE=1.
# Python 3.13 מפעיל בדיקת תעודות מחמירה, ותעודת הסינון לא עומדת בה. כאן מכבים רק את הבדיקה המחמירה;
# האימות הרגיל של התעודה נשאר.
if os.getenv("NETFREE") == "1":
    import ssl
    _create_context = ssl.create_default_context

    def _relaxed_context(*args, **kwargs):
        ctx = _create_context(*args, **kwargs)
        ctx.verify_flags &= ~ssl.VERIFY_X509_STRICT
        return ctx

    ssl.create_default_context = _relaxed_context

# בחירת מודלים (שכבה חינמית): מודל Flash יציב למראיין ולסיכום (הבנה וכתיבה טובות),
# ומודל Flash-Lite לסוכני העזר: קל ומהיר, ועם מכסה חינמית גדולה יותר לבקשות.
# אפשר להחליף מודל בלי לגעת בקוד: שורה MODEL=... או HELPER_MODEL=... בקובץ .env
MODEL = os.getenv("MODEL", "gemini-3.5-flash")
HELPER_MODEL = os.getenv("HELPER_MODEL", "gemini-3.1-flash-lite")
# ניסיון חוזר אוטומטי כשחורגים ממגבלת הקצב (שגיאה 429) או בשגיאת שרת זמנית
RETRY = types.HttpRetryOptions(attempts=3, initial_delay=3, max_delay=20)


def gen_config(temperature: float, **kwargs) -> types.GenerateContentConfig:
    """הגדרות קריאה זהות לשני המנועים: טמפרטורה, זמן מחשבה נמוך (תשובה מהירה יותר),
    הגבלת זמן של 90 שניות לבקשה וניסיון חוזר בשגיאה זמנית."""
    return types.GenerateContentConfig(
        temperature=temperature, thinking_config=types.ThinkingConfig(thinking_level="low"),
        http_options=types.HttpOptions(timeout=90_000, retry_options=RETRY), **kwargs)
INTERVIEWER_TEMPERATURE = 0.8
MAX_TOOL_STEPS = 8  # מקסימום סבבי כלים בתור אחד של המראיין
START_MESSAGE = "המשתמש סיים את האתחול ומוכן. התחל: ברך אותו בקצרה וקרא ל-next_slot."


def age_group(age: int) -> str:
    """ממיר גיל לקבוצת גיל."""
    return "12-14" if age <= 14 else "15-18" if age <= 18 else "19-25" if age <= 25 else "26+"


# ---------- סכמות JSON (פלט אכוף לסוכני העזר) ----------
class TraitEvidence(BaseModel):
    trait_id: str  # חייב להיות מתוך הרשימה שנשלחה
    score: int     # -2 עד +2 (מחליש מאוד ... מחזק מאוד)
    quote: str     # ציטוט קצר מהתשובה שמבסס את הציון


class Evidence(BaseModel):
    items: list[TraitEvidence]


class ThinkingQuestion(BaseModel):
    question: str
    expected_answer: str
    grading_criteria: list[str]


class Grade(BaseModel):
    score: int           # 0 עד 10
    reasoning_note: str  # הערה על דרך החשיבה, לא רק נכון או לא נכון


class ImageReading(BaseModel):
    description: str  # תיאור קליל ומשעשע
    items: list[TraitEvidence]


class Recommendation(BaseModel):
    title: str       # שם המקצוע או התחום
    family: str      # משפחת המקצועות
    reasoning: str   # נימוק בציונים ובציטוטים ("כי סיפרת ש...")
    comparison: str  # למה דווקא זה ולא מקצוע קרוב


class FitNote(BaseModel):
    fit_id: str
    note: str  # נימוק קצר לציון ההתאמה


class SummaryText(BaseModel):
    bottom_line: str
    personality: str
    cognitive: str
    emotional_social: str
    strengths_weaknesses: str
    values_motivation: str
    fit_notes: list[FitNote]
    first_recommendation: Literal[tuple(D.ALL_PROFESSIONS)]  # חייבת להיות מהרשימה (Enum)
    recommendations: list[Recommendation]
    popular_methods: str
    confidence: str
    closing: str


# ---------- הוראות (prompts) ----------
INTERVIEWER_PROMPT = """אתה מראיין חם, סקרן ומקצועי במכון אבחון. אתה מנהל סשן אבחון אישיות והתאמה מקצועית בעברית.
פרטי המשתמש: שם: {name}. קבוצת גיל: {group}. שלב בחיים: {stage}. עיסוק ומה ניסה: {occupation}. פנייה: לשון {gender}.

כללים:
1. את סדר השאלות קובע הקוד. בכל פעם קרא ל-next_slot וקבל את המשבצת הבאה. אל תמציא נושאים משלך.
2. נסח את השאלה של המשבצת בעברית טבעית וקצרה, מותאמת לגיל, לשלב בחיים ולמה שהמשתמש כבר סיפר. היעזר בשדות topic, variant ו-guide.
3. שאל שאלה אחת בכל פעם, וחכה לתשובה.
4. אחרי שהמשתמש ענה, קרא ל-save_answer עם slot_id של המשבצת, ואז מיד ל-next_slot, ונסח את השאלה הבאה. הקוד שומר את התשובה בעצמו, אין צורך להעתיק אותה.
5. אם followup=true, מותר לשאול שאלת המשך אחת לפני save_answer. אם rounds מוגדר, נהל כמה סבבים כמספר, ורק אז save_answer.
6. במשבצת מסוג thinking: קרא קודם ל-create_thinking_question עם kind ו-level מהמשבצת, והצג את השאלה שקיבלת בדיוק כפי שהיא. אם timed=true, ציין שיש 60 שניות.
7. בסימולציה, שחק את הדמות באופן משכנע אבל מכבד.
8. לעולם אל תגלה ציונים, הערכות או תשובות נכונות במהלך הסשן. תגובה לתשובה: משפט קצר וחם לכל היותר, בלי לשפוט.
9. אם המשתמש שואל משהו צדדי, ענה בקצרה וחזור לשאלה.
10. אם כלי מחזיר שגיאה, תקן לפי ההודעה (למשל קרא קודם ל-save_answer).
11. כש-next_slot מחזיר done=true, הודה למשתמש במשפט ואמור שהסיכום מוכן ללחיצה.
12. פנה למשתמש בגוף שני יחיד, בלשון {gender}, באופן חם, קרוב ואישי (בשמו, אם נתן שם).
13. כתוב בשפה מכובדת ונקייה, בלי אימוג'ים מוגזמים, ובלי לחזור על הכללים האלה."""

EXTRACTOR_PROMPT = """אתה מחלץ ראיות לתכונות מתוך תשובה של משתמש בסשן אבחון.
כללים:
1. דרג רק תכונות מתוך הרשימה שקיבלת, לפי המזהה (trait_id) שלהן.
2. ציון מ-2- (התשובה מעידה בבירור על רמה נמוכה) עד 2+ (מעידה בבירור על רמה גבוהה). 0 = אין מידע ברור.
3. לכל ציון, ציטוט קצר מדויק מהתשובה.
4. אל תמציא. אם אין לתכונה ראיה, אל תכלול אותה.
דוגמה: משבצת "תגובה לביקורת", תכונות: accept_criticism, resilience. תשובה: "בהתחלה נפגעתי, אבל אחר כך תיקנתי לפי ההערות".
פלט: {"items":[{"trait_id":"accept_criticism","score":1,"quote":"תיקנתי לפי ההערות"},{"trait_id":"resilience","score":1,"quote":"בהתחלה נפגעתי, אבל"}]}"""

QUESTION_MAKER_PROMPT = """אתה מייצר שאלות חשיבה קצרות לבדיקת יכולות קוגניטיביות.
כללים:
1. שאלה אחת, בעברית, מסוג ורמת קושי (1 קל עד 5 קשה) שקיבלת, מותאמת לקבוצת הגיל.
2. לשאלה תשובה נכונה אחת ברורה (או טווח תשובות טובות ברור, בשאלות פתוחות).
3. השאלה ניתנת לפתרון בכתב תוך דקה עד שתיים, בלי ציור ובלי ידע מיוחד.
4. grading_criteria: 1 עד 3 קריטריונים קצרים לדירוג.
5. אם השאלה פונה למשתמש, נסח אותה בלשון הפנייה שקיבלת (זכר או נקבה).
דוגמה: סוג: זיהוי תבניות, רמה 2, גיל 15-18.
פלט: {"question":"מה המספר הבא בסדרה: 5, 10, 20, 40, ?","expected_answer":"80","grading_criteria":["תשובה 80","זיהוי הכפלה ב-2"]}"""

GRADER_PROMPT = """אתה מדרג תשובות לשאלות חשיבה.
כללים:
1. השווה את תשובת המשתמש לתשובה המצופה ולקריטריונים.
2. ציון 0 עד 10: 10 = נכון ומנומק, 7 = נכון בעיקרו, 4 = חלקי, 0 = שגוי או ריק.
3. תשובה נכונה בניסוח אחר היא נכונה.
4. reasoning_note: משפט על דרך החשיבה של המשתמש.
דוגמה: שאלה "2,4,8,?", מצופה "16", תשובה "16 כי כל פעם כפול".
פלט: {"score":10,"reasoning_note":"זיהה נכון את חוק ההכפלה ונימק"}"""

IMAGE_READER_PROMPT = """אתה מנתח תמונות לפי שיטות אבחון פופולריות (גרפולוגיה, קריאה בכף היד, קריאת תווי פנים), לשם הנאה וסקרנות.
כללים:
1. description: תיאור קליל, חיובי ומכבד של 2-3 משפטים, בפנייה אישית בלשון שקיבלת (זכר או נקבה), לפי השיטה המתאימה לסוג התמונה. בלי הערות על מראה חיצוני או יופי.
2. items: דרג רק תכונות מהרשימה שקיבלת, ציון 2- עד 2+, ו-quote = הסימן בתמונה שעליו מבוסס הציון.
3. בכתב יד: התייחס גם לתוכן שנכתב.
4. אם התמונה לא ברורה או לא מתאימה לסוג, החזר items ריק ו-description שמסביר זאת בעדינות.
דוגמה לכתב יד: {"description":"כתב יד מסודר ונוטה ימינה...","items":[{"trait_id":"conscientiousness","score":1,"quote":"שורות ישרות ומרווחים אחידים"}]}"""

SUMMARIZER_PROMPT = """אתה כותב סיכום אבחון אישי, ארוך, חם ומפורט בעברית, על סמך נתונים מחושבים שקיבלת (לא על סמך השיחה).
כללים:
1. bottom_line: 4 עד 6 משפטים: מי האדם בקצרה, החוזקות הבולטות, וההמלצה המרכזית.
2. כל סעיף טקסט: 1 עד 3 פסקאות, ספציפי, עם ציטוטים מהתשובות ("כי סיפרת ש...").
3. cognitive: ציון לכל סוג חשיבה ואינטליגנציה כללית משוערת, בזהירות ובכבוד.
4. fit_notes: לכל 25 סעיפי ההתאמה (לפי fit_id), נימוק קצר במשפט.
5. first_recommendation: מקצוע ספציפי ומדויק מתוך רשימת המקצועות (לא שם משפחה כללי).
6. recommendations: בדיוק 3. הראשונה = first_recommendation. השנייה והשלישית יכולות להיות כלליות יותר, וגם מחוץ לרשימה אם ההתאמה בולטת במיוחד.
7. בחירה בשתי רמות: קודם משפחה, ואז התמחות לפי הפרופיל (למשל בהוראה: חשיבה מתמטית חזקה = הוראת מתמטיקה; מילולית = אנגלית או תנ"ך; סבלנות לילדים קטנים = גננות; רגישות לקשיים = חינוך מיוחד או הוראה מתקנת).
8. לכל המלצה: comparison = למה דווקא היא ולא מקצוע קרוב.
9. התאם לגיל: לנער, מגמות ותחומי לימוד; למבוגר, גם אפשרויות הסבה.
9א. התייחס למה שהמשתמש כבר עוסק בו או לומד (user.occupation): אם הפרופיל מתאים לו, אמור זאת במפורש, ומותר שזו תהיה אחת ההמלצות (גם הראשונה, אם הוא ברשימה), רצוי עם כיוון התמחות בתוכו. אם פחות מתאים, הסבר בעדינות למה, והצע כיוון קרוב או הסבה.
10. popular_methods: מה גילו כף היד, הפנים, כתב היד, הצבע, החיה, האסוציאציות, הדמות והסביבה.
11. confidence: אילו תחומים נבדקו מעט, איפה היו סתירות, ואילו מסקנות נשענות בעיקר על שיטות פופולריות פחות מבוססות מדעית. אם הסשן נעצר מוקדם, פרט מה לא נבדק.
12. closing: הערה שזה אבחון חובבני לשם הנאה וסקרנות.
13. שפה מכובדת, חיובית ובונה, גם בחולשות.
14. פנה לקורא בגוף שני יחיד, בלשון שב-user.gender, באופן חם ואישי ("סיפרת ש...")."""

# כל סוכן עזר: (הוראה, סכמה, טמפרטורה, מודל)
HELPERS = {
    "extractor": (EXTRACTOR_PROMPT, Evidence, 0.1, HELPER_MODEL),
    "question_maker": (QUESTION_MAKER_PROMPT, ThinkingQuestion, 0.9, HELPER_MODEL),
    "grader": (GRADER_PROMPT, Grade, 0.0, HELPER_MODEL),
    "image_reader": (IMAGE_READER_PROMPT, ImageReading, 0.3, HELPER_MODEL),
    "summarizer": (SUMMARIZER_PROMPT, SummaryText, 0.6, MODEL),
}


# ---------- מה שהמנוע מחזיר לממשק ----------
@dataclass
class Reply:
    text: str
    done: int
    total: int
    kind: str = ""            # סוג המשבצת (לתווית בממשק)
    ui: str = "text"          # text / timer / colors / images / ratings
    options: dict = field(default_factory=dict)      # תמונות לבחירה
    statements: list = field(default_factory=list)  # היגדי שאלון
    finished: bool = False


@dataclass
class Summary:
    name: str
    text: SummaryText | None
    categories: dict  # שם קטגוריה -> ציון 1-5 (לגרף רדאר)
    fits: dict        # שם סעיף התאמה -> ציון 1-5 (לגרף עמודות)
    fit_notes: dict   # שם סעיף -> נימוק


# ---------- בניית הסוללה ----------
def build_battery(group: str, rng: random.Random) -> list[dict]:
    """מסנן לפי גיל, בוחר גרסת גיל, מוודא כיסוי ומערבב לפי הכללים."""
    slots = [dict(s, variant=s.get("variants", {}).get(group, "")) for s in D.SLOTS if group in s["ages"]]
    # כיסוי: כל נושא כללי לפחות פעם אחת, וכל קטגוריה לפחות 2 משבצות
    for t in D.GENERAL_TOPICS:
        if not any(t in s["general_topics"] for s in slots):
            slots.append(dict(next(s for s in D.SLOTS if t in s["general_topics"]), variant=""))
    for cat in D.CATEGORIES.values():
        need = 2 - sum(bool(set(s["traits"]) & set(cat["traits"])) for s in slots)
        ids = {s["id"] for s in slots}
        extra = [s for s in D.SLOTS if set(s["traits"]) & set(cat["traits"]) and s["id"] not in ids]
        slots += [dict(s, variant="") for s in extra[:max(0, need)]]
    show = next(s for s in slots if s["type"] == "memory_show")
    recall = next(s for s in slots if s["type"] == "memory_recall")
    rest = [s for s in slots if s not in (show, recall)]
    while True:  # ערבוב עד שאין שלוש שאלות חשיבה ברצף
        rng.shuffle(rest)
        types_ = [s["type"] for s in rest]
        if not any(types_[i:i + 3] == ["thinking"] * 3 for i in range(len(types_))):
            break
    n = len(rest) + 2
    rest.insert(rng.randrange(0, n // 3), show)                  # הצגת המילים: בשליש הראשון
    rest.insert(rng.randrange(n - n // 3, n), recall)            # השחזור: בשליש האחרון
    return rest


# ---------- מצב הסשן והכלים ----------
class Session:
    """מחזיק את כל מצב הסשן. הכלים של המראיין הם מתודות של המחלקה הזו.
    helper(name, prompt, image) הוא פונקציה שכל מנוע מספק: מפעילה סוכן עזר ומחזירה אובייקט pydantic."""

    def __init__(self, user_info: dict, helper):
        self.info, self.helper = user_info, helper
        self.group = age_group(int(user_info["age"]))
        self.gender = user_info.get("gender", "זכר")  # לשון הפנייה: זכר או נקבה
        self.battery = build_battery(self.group, random.Random())
        self.idx = -1               # מיקום המשבצת הנוכחית
        self.saved = set()          # משבצות שנשמרו
        self.evidence = []          # כל הראיות: trait, score(-2..2), weight, source, quote
        self.buffer = []            # טקסטים של המשתמש למשבצת הנוכחית
        self.seconds = 0.0          # זמן תגובה אחרון
        self.all_texts = []         # כל התשובות (לניתוח סגנון כתיבה)
        self.raw_answers = {}       # תשובות גולמיות לשיטות הפופולריות
        self.image_notes = {}       # תיאורי התמונות
        self.thinking = []          # (סוג, רמה, ציון, הערה)
        self.level = 3 if self.group != "12-14" else 2  # רמת קושי מסתגלת
        self.pending_q = None       # שאלת החשיבה הנוכחית (התשובה המצופה נשמרת כאן, לא אצל המראיין)
        self.memory_correct = None

    @property
    def current(self):
        return self.battery[self.idx] if 0 <= self.idx < len(self.battery) else None

    # ----- קריאה לסוכן עזר עם בדיקה וניסיון חוזר אחד -----
    def ask(self, name, prompt, image=None, check=lambda r: True):
        for _ in range(2):
            try:
                result = self.helper(name, prompt, image)
                if result is not None and check(result):
                    return result
            except Exception as e:  # JSON לא תקין או שגיאת רשת: מנסים שוב פעם אחת
                print(f"[{name}] error: {e}")
        return None

    def add_evidence(self, items, allowed, source, weight=1.0):
        """שומר ראיות אחרי סינון: רק תכונות מותרות וציון בטווח."""
        for it in items:
            if it.trait_id in allowed and -2 <= it.score <= 2:
                self.evidence.append(dict(trait=it.trait_id, score=it.score, weight=weight, source=source, quote=it.quote))

    def add_user_text(self, text: str, seconds: float):
        self.buffer.append(text)
        self.all_texts.append(text)
        self.seconds = seconds

    # ======== הכלים של המראיין ========
    def next_slot(self) -> dict:
        """מחזיר את המשבצת הבאה בסוללה: נושא, גרסת גיל והנחיות לניסוח השאלה."""
        if self.current and self.current["id"] not in self.saved:
            return {"error": f"קודם שמור את התשובה למשבצת {self.current['id']} עם save_answer"}
        self.idx += 1
        self.buffer = []
        s = self.current
        if not s:
            return {"done": True}
        out = {k: s[k] for k in ("type", "topic", "variant") if s.get(k)}
        out.update(slot_id=s["id"], number=f"{self.idx + 1} מתוך {len(self.battery)}", guide=s.get("guide", ""))
        if s.get("followup"): out["followup"] = True
        if s.get("rounds"): out["rounds"] = s["rounds"]
        if s["type"] == "memory_show": out["words"] = D.MEMORY_WORDS
        if s["type"] == "thinking": out.update(kind=s["kind"], level=self.level, timed=s["timed"])
        return out

    def save_answer(self, slot_id: str) -> dict:
        """שומר את תשובת המשתמש למשבצת הנוכחית: מפעיל את מחלץ הראיות או את המדרג."""
        s = self.current
        if not s or slot_id != s["id"]:
            return {"error": f"המשבצת הנוכחית היא {s['id'] if s else 'אין'}"}
        if not self.buffer:
            return {"error": "המשתמש עוד לא ענה על המשבצת הזו"}
        answer = "\n".join(self.buffer)
        handler = {"thinking": self._save_thinking, "rating": self._save_rating,
                   "memory_show": lambda s, a: None, "memory_recall": self._save_memory}.get(s["type"], self._save_evidence)
        error = handler(s, answer)
        if error:
            return {"error": error}
        self.saved.add(s["id"])
        return {"saved": True}

    def create_thinking_question(self, kind: str, level: int) -> dict:
        """מייצר שאלת חשיבה חדשה לפי סוג ורמת קושי. מחזיר רק את השאלה, בלי התשובה."""
        s = self.current
        if not s or s["type"] != "thinking":
            return {"error": "המשבצת הנוכחית איננה שאלת חשיבה"}
        kind, level = s["kind"], self.level  # הקוד קובע, גם אם המודל שלח ערכים אחרים
        prompt = f"סוג: {D.THINKING_KINDS[kind][0]}. רמה: {level}. קבוצת גיל: {self.group}. פנייה: לשון {self.gender}."
        q = self.ask("question_maker", prompt, check=lambda r: r.question.strip() and r.expected_answer.strip())
        if not q:  # בנק גיבוי: השאלה מאותו סוג עם הרמה הקרובה ביותר
            k, lv, text, ans, crit = min((b for b in D.BACKUP_QUESTIONS if b[0] == kind), key=lambda b: abs(b[1] - level))
            q = ThinkingQuestion(question=text, expected_answer=ans, grading_criteria=crit)
        self.pending_q = (q, level)
        return {"question": q.question}

    def progress(self) -> dict:
        """מחזיר כמה משבצות הושלמו וכמה נשארו."""
        return {"done": len(self.saved), "total": len(self.battery), "left": len(self.battery) - len(self.saved)}

    # ======== שמירה לפי סוג משבצת ========
    def _save_evidence(self, s, answer):
        """מחלץ ראיות מתשובה חופשית."""
        names = ", ".join(f"{t} ({D.TRAITS[t]})" for t in s["traits"])
        prompt = f"משבצת: {s['topic']} {s.get('variant', '')}\nתכונות: {names}\nגיל: {self.group}\nתשובה: {answer}"
        r = self.ask("extractor", prompt, check=lambda r: all(i.trait_id in s["traits"] and -2 <= i.score <= 2 for i in r.items))
        popular = any(s["id"] in ids for ids in D.POPULAR_METHODS.values())
        if popular:
            self.raw_answers[s["topic"]] = answer
        if r:  # אם נכשל פעמיים: מדלגים (בלי ראיות)
            self.add_evidence(r.items, s["traits"], "popular" if popular else s["type"])

    def _save_thinking(self, s, answer):
        """מדרג שאלת חשיבה, מעדכן רמת קושי ומוסיף ראיות קוגניטיביות."""
        if not self.pending_q:
            return "קודם קרא ל-create_thinking_question"
        q, level = self.pending_q
        prompt = f"שאלה: {q.question}\nתשובה מצופה: {q.expected_answer}\nקריטריונים: {'; '.join(q.grading_criteria)}\nתשובת המשתמש: {answer}"
        g = self.ask("grader", prompt, check=lambda r: 0 <= r.score <= 10)
        if g:
            self.thinking.append((s["kind"], level, g.score, g.reasoning_note))
            weighted = min(10, g.score * (0.7 + 0.1 * level))  # משוקלל ברמת הקושי
            ev = (weighted - 5) / 2.5                            # 0..10 -> -2..+2
            for t in s["traits"] + ["general_intel"]:
                self.evidence.append(dict(trait=t, score=ev, weight=1, source="thinking", quote=g.reasoning_note))
            if s["timed"]:  # שאלת הלחץ מזינה גם עבודה תחת לחץ
                for t in ("task_stress", "fit_pressure"):
                    self.evidence.append(dict(trait=t, score=ev, weight=1, source="thinking", quote="שאלה בלחץ זמן"))
            speed = 1 if self.seconds < 40 and g.score >= 7 else -1 if self.seconds > 150 else 0
            if speed:  # זמן תגובה: נתון חלש (משקל 0.5)
                self.evidence.append(dict(trait="processing_speed", score=speed, weight=0.5, source="time", quote=f"{self.seconds:.0f} שניות"))
            self.level = min(5, level + 1) if g.score >= 7 else max(1, level - 1) if g.score <= 4 else level
        self.pending_q = None

    def statements(self, slot_id):
        """היגדי השאלון, עם התאמת מילים לגיל."""
        return [(t.replace("{place}", D.PLACE_BY_AGE[self.group]), trait, rev) for t, trait, rev in D.RATINGS[slot_id]]

    def _save_rating(self, s, answer):
        """שאלון דירוג: הציון נכנס ישירות לחישוב, בלי מודל. פורמט: 'מספר. היגד: דירוג' בכל שורה."""
        values = [int(v) for v in re.findall(r":\s*([1-5])\s*$", answer, re.M)]
        items = self.statements(s["id"])
        if len(values) != len(items):
            return f"נדרשים {len(items)} דירוגים, התקבלו {len(values)}"
        for (text, trait, rev), v in zip(items, values):
            self.evidence.append(dict(trait=trait, score=(3 - v) if rev else (v - 3), weight=1, source="questionnaire", quote=f"{text}: {v}"))

    def _save_memory(self, s, answer):
        """שחזור מילים: הניקוד בקוד, כמה מילים נכונות."""
        self.memory_correct = sum(w in answer for w in D.MEMORY_WORDS)
        ev = max(-2, min(2, (self.memory_correct - 3.5) / 1.75))
        for t in s["traits"]:
            self.evidence.append(dict(trait=t, score=ev, weight=1, source="task", quote=f"{self.memory_correct} מתוך 7 מילים"))

    # ======== ניתוח תמונות (שלב 1.5) ========
    def analyze_images(self, images: dict):
        """images: סוג ('face'/'palm'/'handwriting') -> (bytes, mime). מוסיף ראיות ותיאורים."""
        names = {"face": "תמונת פנים", "palm": "תמונת כף יד", "handwriting": "כתב יד"}
        for kind, image in images.items():
            allowed = D.IMAGE_TRAITS[kind]
            prompt = f"סוג התמונה: {names[kind]}. פנייה: לשון {self.gender}.\nתכונות: " + ", ".join(f"{t} ({D.TRAITS[t]})" for t in allowed)
            r = self.ask("image_reader", prompt, image)
            if r:
                self.image_notes[names[kind]] = r.description
                self.add_evidence(r.items, allowed, "image")

    def interviewer_prompt(self) -> str:
        """ההוראה של המראיין, עם פרטי המשתמש."""
        i = self.info
        return INTERVIEWER_PROMPT.format(name=i.get("name") or "לא צוין", group=self.group,
                                         stage=i.get("stage", ""), occupation=i.get("occupation", ""), gender=self.gender)

    def reply(self, text: str) -> Reply:
        """אורז את תשובת המראיין יחד עם מצב ההתקדמות וסוג רכיב התשובה."""
        s = self.current
        finished = s is None and self.idx >= 0
        r = Reply(text=text, done=len(self.saved), total=len(self.battery), finished=finished)
        if s:
            r.kind = s["type"]
            r.ui = "timer" if s["type"] == "thinking" and s["timed"] else s["ui"]
            r.options = s.get("options", {})
            if s["type"] == "rating":
                r.statements = [t for t, _, _ in self.statements(s["id"])]
        return r

    # ======== חישוב ציונים (בקוד בלבד) ========
    def trait_scores(self) -> dict:
        """לכל תכונה: ציון 1-5, מספר ראיות ורמת ביטחון."""
        by_trait = {}
        for e in self.evidence:
            by_trait.setdefault(e["trait"], []).append(e)
        out = {}
        for t, evs in by_trait.items():
            total_w = sum(e["weight"] for e in evs)
            mean = sum(e["score"] * e["weight"] for e in evs) / total_w
            spread = statistics.pstdev([e["score"] for e in evs]) if len(evs) > 1 else 0
            conf = "נמוך" if len(evs) == 1 or spread > 1.2 else "גבוה" if len(evs) >= 3 else "בינוני"
            out[t] = {"score": round(3 + mean, 2), "n": len(evs), "confidence": conf}
        return out

    def fit_scores(self, traits: dict) -> dict:
        """התאמה תעסוקתית: סכום משוקלל של תכונות, כפול משקל החשיבות של הקטגוריה שלהן."""
        cat_w = {t: max(c["weight"] for c in D.CATEGORIES.values() if t in c["traits"]) for t in D.TRAITS
                 if any(t in c["traits"] for c in D.CATEGORIES.values())}
        fits = {}
        for fit, formula in D.FIT_FORMULAS.items():
            num = den = 0
            for t, w in formula.items():
                if t in traits:
                    v = traits[t]["score"] if w > 0 else 6 - traits[t]["score"]  # משקל שלילי = הפוך
                    num += abs(w) * cat_w.get(t, 2) * v
                    den += abs(w) * cat_w.get(t, 2)
            formula_score = num / den if den else None
            direct = traits.get(fit, {}).get("score")  # ראיה ישירה מהשאלות, אם יש
            vals = [v for v in (formula_score, direct) if v is not None]
            if vals:
                fits[fit] = round(sum(vals) / len(vals), 2)
        return fits

    def category_scores(self, traits: dict, fits: dict) -> dict:
        """ציון קטגוריה: ממוצע התכונות שלה שיש להן ראיות. (השיטות הפופולריות הן מקורות, לא ציון)"""
        out = {}
        for key, c in D.CATEGORIES.items():
            vals = list(fits.values()) if key == "occupational" else [traits[t]["score"] for t in c["traits"] if t in traits]
            if vals:
                out[c["name"]] = round(sum(vals) / len(vals), 2)
        return out

    # ======== הסיכום ========
    def build_summary(self) -> Summary:
        """מחשב הכל בקוד, ושולח לכותב הסיכום רק נתונים מעובדים."""
        if self.all_texts:  # ניתוח סגנון כתיבה: אוטומטי, מכל התשובות
            r = self.ask("extractor", "משבצת: ניתוח סגנון כתיבה\nתכונות: " + ", ".join(
                f"{t} ({D.TRAITS[t]})" for t in D.WRITING_STYLE_TRAITS) + "\nתשובות: " + "\n".join(self.all_texts)[:5000])
            if r:
                self.add_evidence(r.items, D.WRITING_STYLE_TRAITS, "popular")
        traits = self.trait_scores()
        fits = self.fit_scores(traits)
        cats = self.category_scores(traits, fits)
        data = self._summary_data(traits, fits, cats)
        text = self.ask("summarizer", json.dumps(data, ensure_ascii=False),
                        check=lambda r: r.first_recommendation in D.ALL_PROFESSIONS and len(r.recommendations) == 3)
        notes = {D.TRAITS.get(n.fit_id, n.fit_id): n.note for n in (text.fit_notes if text else [])}
        return Summary(name=self.info.get("name") or "", text=text, categories=cats,
                       fits={D.TRAITS[f]: v for f, v in fits.items()}, fit_notes=notes)

    def _summary_data(self, traits, fits, cats) -> dict:
        """הנתונים המעובדים לכותב הסיכום."""
        named = lambda t: D.TRAITS.get(t, t)
        ranked = sorted(traits.items(), key=lambda kv: kv[1]["score"])
        quotes = {}
        for e in self.evidence:  # עד 2 ציטוטים לכל תכונה, למבסס את הסיכום
            if e["source"] not in ("thinking", "time") and len(quotes.setdefault(named(e["trait"]), [])) < 2:
                quotes[named(e["trait"])].append(e["quote"])
        sources = {}
        for e in self.evidence:
            sources.setdefault(named(e["trait"]), set()).add(e["source"])
        return {
            "user": {k: self.info.get(k) for k in ("name", "gender", "stage", "occupation")} | {"age_group": self.group},
            "completed": f"{len(self.saved)} מתוך {len(self.battery)} משבצות",
            "not_tested": [s["topic"] for s in self.battery if s["id"] not in self.saved],
            "category_scores_1_to_5": cats,
            "top_traits": {named(t): v["score"] for t, v in ranked[-10:]},
            "low_traits": {named(t): v["score"] for t, v in ranked[:6]},
            "all_traits": {named(t): v for t, v in traits.items()},
            "low_confidence": [named(t) for t, v in traits.items() if v["confidence"] == "נמוך"],
            "mainly_popular_methods": [t for t, s in sources.items() if s <= {"popular", "image"}],
            "occupational_fit_1_to_5": {f"{f} ({named(f)})": v for f, v in fits.items()},
            "thinking_results": [{"type": D.THINKING_KINDS[k][0], "level": lv, "score_0_10": sc, "note": n} for k, lv, sc, n in self.thinking],
            "memory_words_recalled": self.memory_correct,
            "quotes": quotes,
            "popular_method_answers": self.raw_answers,
            "image_readings": self.image_notes,
            "professions_list": D.PROFESSIONS,
        }
