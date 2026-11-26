# dimensions.py
# נתונים בלבד, בלי לוגיקה: קטגוריות, תכונות, משבצות הסוללה, נוסחאות התאמה,
# רשימת מקצועות ובנק גיבוי לשאלות חשיבה. שתי גרסאות הסוכן משתמשות באותו קובץ.

AGE_GROUPS = ["12-14", "15-18", "19-25", "26+"]

# ---------- תכונות: מזהה אחד לכל תכונה (גם אם היא מופיעה בכמה קטגוריות) ----------
TRAITS = {
    # א. התאמה תעסוקתית (מחושבות בנוסחאות, חלקן נבדקות גם ישירות)
    "fit_tech": "התאמה לעבודה טכנולוגית", "fit_manage": "התאמה לניהול",
    "fit_solo": "התאמה לעבודה עצמאית", "fit_team": "התאמה לעבודה בצוות",
    "fit_people": "התאמה לעבודה עם אנשים", "fit_data": "התאמה לעבודה עם נתונים",
    "fit_creative": "התאמה לעבודה יצירתית", "fit_research": "התאמה למחקר",
    "fit_teaching": "התאמה להוראה", "fit_entrepreneur": "התאמה ליזמות",
    "fit_projects": "יכולת ניהול פרויקטים", "fit_leadership": "כישורי מנהיגות",
    "fit_pressure": "יכולת עבודה תחת לחץ", "fit_multitask": "יכולת ריבוי משימות",
    "fit_precision": "נטייה לדיוק ולפרטים", "fit_long_solo": "עבודה עצמאית לאורך זמן",
    "fit_routine": "סובלנות לשגרה", "fit_variety": "העדפה לגיוון",
    "fit_stability": "העדפה ליציבות תעסוקתית", "fit_challenge": "העדפה לאתגרים מקצועיים",
    "fit_children": "התאמה לעבודה עם ילדים", "fit_care": "התאמה לעבודה טיפולית וסיוע",
    "fit_physical": "התאמה לפעילות גופנית ותנועה", "fit_visual": "חשיבה חזותית ועיצוב",
    "fit_music": "שמיעה ומוזיקליות",
    # ג. משימות ומבחנים מעשיים
    "task_logic": "פתרון חידה לוגית", "task_complex": "פתרון בעיה מורכבת",
    "task_creative": "משימת יצירתיות", "task_plan": "תכנון פרויקט",
    "task_time": "ניהול זמן", "task_strategy": "משחק אסטרטגיה",
    "task_memory": "משימת זיכרון", "task_case": "ניתוח מקרה",
    "task_conflict": "סימולציית קונפליקט", "task_stress": "סימולציית מצב לחץ",
    "task_leadership": "משימת מנהיגות", "task_decision": "קבלת החלטות במשימה",
    "task_pitch": "הצגת רעיון בפני קהל", "task_priority": "משימת תעדוף",
    "task_partial": "משימה עם מידע חלקי", "task_self_learn": "למידה עצמאית",
    # ד. אישיות ותכונות אופי
    "extraversion": "מוחצנות (מול מופנמות)", "openness": "פתיחות לחוויות חדשות",
    "conscientiousness": "מצפוניות וסדר", "agreeableness": "נעימות ושיתוף פעולה",
    "emotional_stability": "יציבות רגשית", "assertiveness": "אסרטיביות",
    "self_confidence": "ביטחון עצמי", "independence": "עצמאות",
    "ambition": "שאפתנות", "perfectionism": "פרפקציוניזם",
    "spontaneity": "ספונטניות", "patience": "סבלנות", "persistence": "התמדה",
    "responsibility": "אחריות אישית", "mental_flexibility": "גמישות מחשבתית",
    "curiosity": "סקרנות", "creativity": "יצירתיות", "need_control": "צורך בשליטה",
    "risk_taking": "נטייה להסתכן", "caution": "זהירות", "criticality": "ביקורתיות",
    "suspicion": "חשדנות", "optimism": "אופטימיות (מול פסימיות)",
    "need_recognition": "צורך בהכרה חיצונית", "need_privacy": "צורך בפרטיות",
    "lead_tendency": "נטייה להנהיג", "people_pleasing": "נטייה לרצות אחרים",
    "accept_criticism": "יכולת לקבל ביקורת", "admit_mistakes": "יכולת להודות בטעויות",
    "authenticity": "אותנטיות", "competitiveness": "תחרותיות",
    "cooperation": "שיתוף פעולה", "adaptability": "יכולת הסתגלות", "resilience": "חוסן נפשי",
    # ה. אינטליגנציה ויכולות קוגניטיביות
    "general_intel": "אינטליגנציה כללית", "verbal": "אינטליגנציה מילולית",
    "logical": "אינטליגנציה לוגית", "math": "חשיבה מתמטית", "abstract": "חשיבה מופשטת",
    "analytical": "חשיבה אנליטית", "critical_thinking": "חשיבה ביקורתית",
    "creative_thinking": "חשיבה יצירתית", "spatial": "חשיבה מרחבית",
    "patterns": "זיהוי תבניות", "inference": "הסקת מסקנות",
    "problem_solving": "פתרון בעיות", "processing_speed": "מהירות עיבוד מידע",
    "short_memory": "זיכרון לטווח קצר", "working_memory": "זיכרון עבודה",
    "concentration": "ריכוז (חלקי)", "learning": "יכולת למידה", "reading": "הבנת הנקרא",
    "expression": "יכולת ניסוח", "instructions": "הבנת הוראות", "planning": "תכנון",
    "info_org": "ארגון מידע", "cognitive_flex": "גמישות קוגניטיבית",
    "task_switching": "מעבר בין משימות", "decision_making": "קבלת החלטות",
    "learn_experience": "למידה מניסיון",
    # ו. חוזקות וחולשות (תכונות משותפות כבר הוגדרו למעלה)
    "leadership": "מנהיגות", "organization": "ארגון", "communication": "תקשורת",
    "empathy": "אמפתיה", "initiative": "יוזמה", "strategic": "חשיבה אסטרטגית",
    "precision": "דיוק", "execution": "יכולת ביצוע", "teaching_skill": "יכולת הוראה",
    "influence": "יכולת השפעה", "crisis": "התמודדות עם משברים",
    "opportunities": "ראיית הזדמנויות",
    # ז. כישורים חברתיים
    "new_connections": "יצירת קשרים חדשים", "keep_connections": "שימור קשרים",
    "conversation": "ניהול שיחה", "active_listening": "הקשבה פעילה",
    "social_cues": "הבנת רמזים חברתיים", "persuasion": "שכנוע",
    "negotiation": "משא ומתן", "teamwork": "עבודה בצוות",
    "conflict_resolution": "פתרון קונפליקטים", "join_group": "השתלבות בקבוצה חדשה",
    "sensitivity": "רגישות לצרכי אחרים", "boundaries": "הצבת גבולות",
    "ask_help": "בקשת עזרה", "give_feedback": "מתן משוב",
    "rejection": "התמודדות עם דחייה", "diverse_communication": "תקשורת עם אנשים שונים",
    # תוספת: תכונות לנושאים הכלליים 4 (אינטליגנציה רגשית) ו-7 (ערכים)
    "self_awareness": "מודעות עצמית", "anger_control": "שליטה בכעס",
    "frustration_tolerance": "התמודדות עם תסכול", "integrity": "יושרה וכנות",
    "loyalty": "נאמנות", "fairness": "הגינות", "independent_thinking": "עצמאות מחשבתית",
}

# ---------- קטגוריות: שם, משקל חשיבות (3 = הכי חשוב, 2 = גם חשוב), תכונות ----------
_ids = lambda prefix: [t for t in TRAITS if t.startswith(prefix)]
CATEGORIES = {
    "occupational": {"name": "אבחון תעסוקתי והתאמה מקצועית", "weight": 3, "traits": _ids("fit_")},
    "popular": {"name": "שיטות פופולריות", "weight": 3, "traits": []},  # מקורות ראיות, לא תכונות
    "tasks": {"name": "משימות ומבחנים מעשיים", "weight": 3, "traits": _ids("task_")},
    "personality": {"name": "אישיות ותכונות אופי", "weight": 3, "traits": [
        "extraversion", "openness", "conscientiousness", "agreeableness", "emotional_stability",
        "assertiveness", "self_confidence", "independence", "ambition", "perfectionism",
        "spontaneity", "patience", "persistence", "responsibility", "mental_flexibility",
        "curiosity", "creativity", "need_control", "risk_taking", "caution", "criticality",
        "suspicion", "optimism", "need_recognition", "need_privacy", "lead_tendency",
        "people_pleasing", "accept_criticism", "admit_mistakes", "authenticity",
        "competitiveness", "cooperation", "adaptability", "resilience"]},
    "cognitive": {"name": "אינטליגנציה ויכולות קוגניטיביות", "weight": 3, "traits": [
        "general_intel", "verbal", "logical", "math", "abstract", "analytical",
        "critical_thinking", "creative_thinking", "spatial", "patterns", "inference",
        "problem_solving", "processing_speed", "short_memory", "working_memory",
        "concentration", "learning", "reading", "expression", "instructions", "planning",
        "info_org", "cognitive_flex", "task_switching", "decision_making", "learn_experience"]},
    "strengths": {"name": "חוזקות וחולשות", "weight": 2, "traits": [
        "leadership", "creativity", "persistence", "curiosity", "responsibility", "learning",
        "organization", "planning", "communication", "empathy", "initiative", "strategic",
        "precision", "execution", "mental_flexibility", "problem_solving", "teaching_skill",
        "influence", "crisis", "opportunities"]},
    "social": {"name": "כישורים חברתיים ובין-אישיים", "weight": 2, "traits": [
        "new_connections", "keep_connections", "conversation", "active_listening",
        "social_cues", "persuasion", "negotiation", "assertiveness", "teamwork",
        "conflict_resolution", "cooperation", "leadership", "join_group", "sensitivity",
        "boundaries", "ask_help", "give_feedback", "accept_criticism", "rejection",
        "diverse_communication"]},
}
# לא נכללו (לפי התוכנית): ציור חופשי, משימה קבוצתית, זיכרון לטווח ארוך, קשב מתמשך.

# השיטות הפופולריות (קטגוריה ב): שם השיטה -> מזהי המשבצות או התמונות שמזינות אותה
POPULAR_METHODS = {
    "גרפולוגיה": ["img_handwriting"], "כירולוגיה (כף יד)": ["img_palm"],
    "צורת האצבעות": ["img_palm"], "קריאת תווי פנים": ["img_face"],
    "צורת העיניים": ["img_face"], "בחירת צבע": ["q_color"], "בחירת חיה": ["q_animal"],
    "בחירת תמונה": ["q_picture"], "אסוציאציות": ["p_assoc"], "השלמת משפטים": ["p_sentences"],
    "בחירת דמות": ["q_character"], "סביבה מועדפת": ["q_environment"],
    "בחירות במשחק": ["t_strategy"], "ניתוח מטאפורות": ["p_metaphor"],
    "סגנון כתיבה": ["writing_style"],
}

# 12 הנושאים הכלליים, למעקב כיסוי
GENERAL_TOPICS = {
    1: "אישיות ואופי", 2: "מאפיינים פיזיים", 3: "אינטליגנציה ויכולות קוגניטיביות",
    4: "אינטליגנציה רגשית", 5: "התנהגות", 6: "כישורים חברתיים", 7: "ערכים ואמונות",
    8: "מוטיבציה", 9: "סגנון חשיבה", 10: "חוזקות וחולשות", 11: "התאמה תעסוקתית",
    12: "חוסן נפשי והתמודדות",
}

# ---------- נוסחאות התאמה תעסוקתית (טיוטה לאישור) ----------
# משקל שלילי = התכונה פועלת הפוך (נמוך בה מעלה את ההתאמה)
FIT_FORMULAS = {
    "fit_tech": {"analytical": .25, "logical": .25, "curiosity": .2, "problem_solving": .3},
    "fit_manage": {"lead_tendency": .25, "planning": .25, "decision_making": .2, "responsibility": .15, "communication": .15},
    "fit_solo": {"independence": .35, "need_privacy": .2, "persistence": .2, "extraversion": -.25},
    "fit_team": {"teamwork": .3, "cooperation": .3, "agreeableness": .2, "communication": .2},
    "fit_people": {"extraversion": .25, "empathy": .25, "conversation": .2, "new_connections": .15, "social_cues": .15},
    "fit_data": {"math": .3, "analytical": .3, "precision": .2, "patterns": .2},
    "fit_creative": {"creativity": .35, "openness": .25, "creative_thinking": .25, "spontaneity": .15},
    "fit_research": {"analytical": .3, "curiosity": .3, "persistence": .2, "independence": .2},
    "fit_teaching": {"communication": .25, "patience": .25, "teaching_skill": .25, "empathy": .15, "expression": .1},
    "fit_entrepreneur": {"initiative": .25, "risk_taking": .25, "ambition": .2, "opportunities": .15, "self_confidence": .15},
    "fit_projects": {"planning": .3, "organization": .25, "task_priority": .2, "execution": .25},
    "fit_leadership": {"leadership": .3, "assertiveness": .2, "influence": .2, "task_leadership": .15, "self_confidence": .15},
    "fit_pressure": {"emotional_stability": .3, "resilience": .3, "task_stress": .25, "crisis": .15},
    "fit_multitask": {"task_switching": .35, "working_memory": .25, "task_time": .2, "organization": .2},
    "fit_precision": {"precision": .4, "conscientiousness": .3, "perfectionism": .3},
    "fit_long_solo": {"persistence": .35, "independence": .3, "concentration": .2, "patience": .15},
    "fit_routine": {"patience": .4, "caution": .3, "spontaneity": -.3},
    "fit_variety": {"openness": .35, "spontaneity": .25, "adaptability": .2, "curiosity": .2},
    "fit_stability": {"caution": .5, "risk_taking": -.5},
    "fit_challenge": {"ambition": .35, "persistence": .25, "curiosity": .2, "self_confidence": .2},
    "fit_children": {"patience": .35, "empathy": .25, "communication": .2, "optimism": .2},
    "fit_care": {"empathy": .35, "sensitivity": .25, "active_listening": .25, "patience": .15},
    "fit_physical": {"persistence": .3, "spontaneity": .3, "extraversion": .2, "competitiveness": .2},
    "fit_visual": {"spatial": .4, "creativity": .3, "precision": .3},
    "fit_music": {"creativity": .4, "patterns": .3, "concentration": .3},
}

# ---------- מקצועות נפוצים בקהל היעד (רשימת עדיפות) ----------
PROFESSIONS = {
    "הוראה וחינוך": ["הוראה", "הוראת מתמטיקה", "הוראת אנגלית", 'הוראת תנ"ך',
                     "הוראה לתיכונים", "גננות", "חינוך מיוחד", "הוראה מתקנת"],
    "טיפול וסיוע": ["טיפול רגשי", "קלינאות תקשורת", "ניתוח התנהגות", "ספורט טיפולי"],
    "מספרים וכספים": ["ראיית חשבון", "הנהלת חשבונות", "ייעוץ מס", "חשבות שכר"],
    "טכנולוגיה": ["תכנות", "דבאופס", "תקשוב", "הנדסת חשמל"],
    "אחרים": ["אדריכלות", "סאונד", "ניהול פרויקטים", "התעמלות"],
}
ALL_PROFESSIONS = [p for family in PROFESSIONS.values() for p in family]

# ---------- נתונים לממשק ----------
COLORS = {"אדום": "#C0392B", "כתום": "#E67E22", "צהוב": "#F1C40F", "ירוק": "#27AE60",
          "טורקיז": "#1ABC9C", "כחול": "#2E86C1", "סגול": "#8E44AD", "ורוד": "#E91E63",
          "חום": "#8B5A2B", "אפור": "#7F8C8D", "שחור": "#222222", "לבן": "#F5F5F5"}
ENV_IMAGES = {"מעבדה": "lab.png", "סטודיו": "studio.png", "טבע": "nature.png", "משרד הומה": "office.png"}
WALL_IMAGES = {"נוף הררי": "mountains.png", "עיר בלילה": "city.png", "ציור מופשט": "abstract.png", "שקיעה בים": "sea.png"}
MEMORY_WORDS = ["מגדלור", "תפוז", "מטריה", "פסנתר", "ענן", "מפתח", "צב"]

# שאלון דירוג: (היגד, תכונה, הפוך?). {place} מוחלף לפי גיל: בבית הספר / בלימודים / בעבודה
RATINGS = {
    "r_rate1": [
        ("נוח לי להכיר אנשים חדשים", "extraversion", False),
        ("ערב שקט לבד עדיף לי על מפגש עם הרבה אנשים", "extraversion", True),
        ("חשוב לי לסדר את הדברים שלי ולתכנן מראש", "conscientiousness", False),
        ("גם כשמשהו משתבש, קל לי לשמור על רוגע", "emotional_stability", False),
        ("כיף לי לנסות דברים שעוד לא עשיתי", "openness", False),
        ("קשה לי לומר 'לא' כשמבקשים ממני משהו", "boundaries", True),
        ("חשוב לי לסיים כל דבר שהתחלתי, גם כשקשה", "persistence", False),
        ("חשוב לי שאחרים יעריכו את מה שאני עושה", "need_recognition", False),
        ("שווה לי לקחת סיכון כדי להשיג משהו גדול", "risk_taking", False),
        ("חשוב לי לבדוק כל פרט שוב ושוב עד שהוא מושלם", "perfectionism", False)],
    "r_rate2": [
        ("משימות קבועות, שיודעים בדיוק מה מצפה בהן, מתאימות לי", "fit_routine", False),
        ("משעמם לי כשאין גיוון {place}", "fit_variety", False),
        ("חשובים לי יציבות וביטחון לטווח ארוך", "fit_stability", False),
        ("משימות קשות ומאתגרות {place} מושכות אותי", "fit_challenge", False),
        ("קל לי יותר לעבוד לבד מאשר בקבוצה", "fit_solo", False),
        ("כיף לי להסביר לאחרים דברים שהם לא מבינים", "fit_teaching", False),
        ("עבודה עם מספרים וטבלאות מעניינת אותי", "fit_data", False),
        ("קל לי לעבוד על כמה דברים במקביל", "fit_multitask", False),
        ("מעניין אותי לפרק ולהבין איך מכשירים עובדים", "fit_tech", False),
        ("קשה לי לשבת הרבה זמן בלי לזוז", "fit_physical", False)],
}
PLACE_BY_AGE = {"12-14": "בבית הספר", "15-18": "בבית הספר", "19-25": "בלימודים או בעבודה", "26+": "בעבודה"}

# ---------- שאלות חשיבה ----------
THINKING_KINDS = {  # סוג -> שם ותכונות שהוא מזין
    "verbal": ("מילולית", ["verbal", "expression"]),
    "logical": ("לוגית", ["logical", "task_logic", "problem_solving"]),
    "math": ("מתמטית", ["math"]),
    "abstract": ("מופשטת", ["abstract", "cognitive_flex"]),
    "analytical": ("אנליטית", ["analytical", "task_complex", "info_org"]),
    "critical": ("ביקורתית", ["critical_thinking"]),
    "spatial": ("מרחבית (בתיאור)", ["spatial"]),
    "patterns": ("זיהוי תבניות", ["patterns"]),
    "inference": ("הסקת מסקנות", ["inference"]),
    "reading": ("הבנת הנקרא והוראות", ["reading", "instructions"]),
}

# בנק גיבוי: (סוג, רמה, שאלה, תשובה מצופה, קריטריונים). משמש אם הייצור נכשל פעמיים.
BACKUP_QUESTIONS = [
    ("verbal", 2, "איזו מילה לא שייכת לקבוצה: תפוח, בננה, גזר, ענבים? ולמה?", "גזר, כי הוא ירק והשאר פירות", ["זיהוי גזר", "נימוק נכון"]),
    ("verbal", 4, "מה משלים את האנלוגיה: ספר הוא לספרייה כמו עץ הוא ל...?", "יער", ["תשובה יער או מקבילה", "הבנת היחס פרט-אוסף"]),
    ("logical", 2, "דני גבוה מיוסי, ויוסי גבוה ממשה. מי הנמוך ביותר?", "משה", ["תשובה משה"]),
    ("logical", 4, "יש 3 קופסאות: 'תפוחים', 'תפוזים', 'מעורב'. כל התוויות שגויות. מותר להוציא פרי אחד מקופסה אחת בלבד. מאיזו קופסה כדאי להוציא כדי לדעת מה יש בכל אחת, ולמה?", "מהקופסה 'מעורב'. מה שיוצא ממנה הוא תוכנה האמיתי, ומשם אפשר להסיק את השאר", ["בחירה בקופסת 'מעורב'", "הסבר ההסקה לשאר הקופסאות"]),
    ("math", 2, "חולצה עולה 80 ש\"ח ויש עליה הנחה של 25%. כמה משלמים?", "60 ש\"ח", ["תשובה 60"]),
    ("math", 4, "3 פועלים בונים קיר ב-6 שעות. כמה זמן ייקח ל-9 פועלים באותו קצב?", "שעתיים", ["תשובה 2 שעות", "הבנת יחס הפוך"]),
    ("abstract", 3, "מה משותף לשעון, לנהר ולשיחה?", "כולם 'זורמים' ומתקדמים לאורך זמן", ["מציאת מכנה משותף מופשט", "הסבר"]),
    ("abstract", 4, "בשפה מומצאת: 'בה-לו' = כדור אדום, 'בה-מי' = כדור כחול, 'קי-לו' = קובייה אדומה. איך יאמרו 'קובייה כחולה'?", "קי-מי", ["תשובה קי-מי", "זיהוי חוק ההרכבה"]),
    ("analytical", 3, "חנות מכרה 100 פריטים בינואר, 120 בפברואר ו-90 במרץ. באיזה חודש הייתה הירידה הגדולה ביותר ביחס לחודש הקודם, ובכמה אחוזים?", "במרץ, ירידה של 30 פריטים שהם 25%", ["זיהוי מרץ", "חישוב 25%"]),
    ("analytical", 4, "בכיתה א' 20 תלמידים עם ממוצע 80, ובכיתה ב' 30 תלמידים עם ממוצע 90. מה הממוצע של כל התלמידים יחד?", "86", ["תשובה 86", "שקלול לפי מספר התלמידים"]),
    ("critical", 3, "פרסומת אומרת: '9 מתוך 10 רופאי שיניים ממליצים על המסטיק שלנו'. מה כדאי לדעת לפני שמאמינים לזה?", "כמה רופאים נשאלו, מי מימן את הסקר, מה בדיוק נשאל, ובהשוואה למה", ["לפחות שתי שאלות מהותיות על המדגם או השיטה"]),
    ("critical", 4, "'בכל פעם שאני לוקח מטריה לא יורד גשם, לכן המטריה מונעת גשם'. מה הבעיה בטיעון?", "בלבול בין מתאם לסיבתיות; ייתכן שלוקחים מטריה כשיש תחזית, או שזה מקרי", ["זיהוי מתאם מול סיבה", "הסבר חלופי"]),
    ("spatial", 2, "עומדים כשהפנים לצפון. פונים ימינה, שוב ימינה, ואז שמאלה. לאיזה כיוון הפנים עכשיו?", "מזרח", ["תשובה מזרח"]),
    ("spatial", 4, "קובייה צבועה מכל צדדיה נחתכת ל-27 קוביות קטנות שוות. לכמה מהן יש בדיוק שתי פאות צבועות?", "12", ["תשובה 12", "הסבר: אחת באמצע כל אחת מ-12 המקצועות"]),
    ("patterns", 2, "מה המספר הבא: 2, 4, 8, 16, ?", "32", ["תשובה 32"]),
    ("patterns", 4, "מה המספר הבא: 3, 6, 11, 18, 27, ?", "38 (ההפרשים גדלים ב-2: 3,5,7,9,11)", ["תשובה 38", "זיהוי חוק ההפרשים"]),
    ("inference", 2, "אם יורד גשם, המגרש רטוב. המגרש יבש. מה אפשר להסיק?", "שלא ירד גשם", ["מסקנה: לא ירד גשם"]),
    ("inference", 4, "רק אחד משלושה דובר אמת. א': 'ב' משקר'. ב': 'ג' משקר'. ג': 'א' ו-ב' משקרים'. מי דובר אמת?", "ב'", ["תשובה ב'", "בדיקת האפשרויות"]),
    ("reading", 2, "קטע לקריאה: 'הספרייה פתוחה בימים א'-ה' 8:00-16:00, וביום ו' עד 12:00. החזרת ספרים אפשרית בכל שעה בתיבה שבכניסה'. דנה רוצה להחזיר ספר ביום שישי ב-14:00. האם אפשר, ואיך?", "כן, דרך התיבה שבכניסה", ["כן", "דרך התיבה"]),
    ("reading", 4, "מהי המילה השלישית במשפט הבא, וכמה אותיות יש בה? 'הים הגדול נוגע בחוף השקט'.", "נוגע, 4", ["המילה נוגע", "המספר 4"]),
]

# ---------- משבצות הסוללה ----------
ALL = AGE_GROUPS


def slot(id, type, topic, traits, topics, ui="text", **extra):
    """יוצר משבצת. ui = סוג רכיב התשובה בממשק. extra: variants, guide, ages, kind וכו'."""
    return {"id": id, "type": type, "topic": topic, "traits": traits,
            "general_topics": topics, "ui": ui, "ages": extra.pop("ages", ALL), **extra}


THINK = lambda kind, timed=False: slot(
    f"th_{kind}", "thinking", f"שאלת חשיבה {THINKING_KINDS[kind][0]}",
    THINKING_KINDS[kind][1], [3, 9] + ([12] if timed else []),
    ui="timer" if timed else "text", kind=kind, timed=timed)

SLOTS = [
    # א. בחירות מהירות
    slot("q_color", "quick", "צבע אהוב", ["emotional_stability", "extraversion", "openness"], [1], ui="colors",
         guide="בקש לבחור צבע אהוב מהפלטה או לכתוב, ולמה."),
    slot("q_animal", "quick", "חיה אהובה", ["independence", "agreeableness", "lead_tendency"], [1],
         guide="שאל איזו חיה הוא אוהב או היה רוצה להיות, ולמה, במשפט."),
    slot("q_environment", "quick", "סביבה מועדפת", ["fit_research", "fit_creative", "fit_physical", "fit_people"], [11], ui="images",
         options=ENV_IMAGES, guide="בקש לבחור באיזו מ-4 הסביבות בתמונות היה רוצה לבלות יום עבודה."),
    slot("q_character", "quick", "בחירת דמות", ["curiosity", "lead_tendency", "creativity", "empathy"], [1, 8],
         guide="תאר 4 דמויות במשפט כל אחת: חוקר, מנהיג, יוצר, מטפל. שאל לאיזו הוא הכי דומה."),
    slot("q_picture", "quick", "בחירת תמונה לחדר", ["openness", "need_privacy", "spontaneity"], [1], ui="images",
         options=WALL_IMAGES, guide="שאל איזו מ-4 התמונות היה תולה בחדר שלו."),
    # ב. שאלות השלכתיות
    slot("p_assoc", "projective", "אסוציאציות", ["optimism", "emotional_stability", "creativity", "need_control"], [1, 4],
         guide="תן 5 מילים בבת אחת (למשל: בית, עתיד, כסף, חבר, לילה). בקש מילה אחת לכל מילה."),
    slot("p_sentences", "projective", "השלמת משפטים", ["self_awareness", "ambition", "optimism", "frustration_tolerance"], [4, 8],
         guide="בקש להשלים 4 משפטים: 'הדבר שהכי מלחיץ אותי הוא...', 'אני הכי גאה כש...', 'הייתי רוצה ש...', 'כשמשהו לא מצליח לי אני...'."),
    slot("p_metaphor", "projective", "מטאפורה", ["optimism", "self_awareness", "creativity", "ambition"], [1, 9],
         guide="שאל: 'אם החיים שלך היו מסע, איזה מסע זה היה?'"),
    # ג. שאלוני דירוג (הציון מחושב בקוד, בלי מודל)
    slot("r_rate1", "rating", "שאלון דירוג: אישיות", [], [1, 6], ui="ratings",
         guide="אמור בקצרה שיופיעו 10 היגדים לדירוג 1 עד 5. אל תכתוב את ההיגדים, הממשק מציג אותם."),
    slot("r_rate2", "rating", "שאלון דירוג: העדפות עבודה", [], [8, 11], ui="ratings",
         guide="אמור בקצרה שיופיעו 10 היגדים על העדפות. אל תכתוב את ההיגדים, הממשק מציג אותם."),
    # ד. שאלות אישיות פתוחות (מותרת שאלת המשך אחת)
    slot("o_hobbies", "open", "תחביבים ומה מושך בהם", ["curiosity", "creativity", "fit_physical", "fit_music", "fit_visual"], [8, 11],
         followup=True),
    slot("o_proud", "open", "משהו שהוא גאה בו", ["ambition", "persistence", "self_confidence", "initiative"], [8, 10],
         followup=True),
    slot("o_ideal_day", "open", "יום אידיאלי", ["fit_variety", "fit_routine", "fit_people", "fit_solo", "extraversion"], [8, 11],
         followup=True, variants={"12-14": "יום חופש או לימודים אידיאלי", "15-18": "יום לימודים או חופש אידיאלי",
                                  "19-25": "יום לימודים או עבודה אידיאלי", "26+": "יום עבודה אידיאלי"}),
    # ה. שאלות מצב
    slot("s_criticism", "situational", "תגובה לביקורת או לכישלון", ["accept_criticism", "resilience", "emotional_stability", "admit_mistakes"], [5, 12],
         variants={"12-14": "מורה מעירה על עבודה שהשקעת בה", "15-18": "מורה מחזירה עבודה עם הערה שהיא שטחית",
                   "19-25": "מרצה או מנהל מבקר עבודה שהשקעת בה", "26+": "מנהל מבקר פרויקט שלך מול הצוות"}),
    slot("s_authority", "situational", "תגובה לסמכות", ["assertiveness", "independent_thinking", "agreeableness", "anger_control"], [5, 7],
         variants={"12-14": "מורה נותן הוראה שנראית לך לא הגיונית", "15-18": "מורה נותן הוראה שנראית לך לא הגיונית",
                   "19-25": "מנהל או מרצה דורש משהו שנראה לך לא הגיוני", "26+": "מנהל דורש משהו שנראה לך לא הגיוני"}),
    slot("s_change", "situational", "שינוי פתאומי בתוכניות", ["adaptability", "mental_flexibility", "frustration_tolerance", "need_control"], [5, 12]),
    slot("s_team_conflict", "situational", "קונפליקט בקבוצה", ["conflict_resolution", "teamwork", "empathy", "assertiveness"], [5, 6]),
    slot("s_values", "situational", "דילמת ערכים: יושרה ונאמנות", ["integrity", "loyalty", "fairness", "responsibility"], [7],
         guide="דילמה: חבר קרוב עשה משהו לא הוגן ומבקש שלא תספר. מה תעשה?"),
    slot("s_motivation", "situational", "מוטיבציה", ["ambition", "need_recognition", "curiosity", "fit_challenge"], [8],
         guide="שאל: 'מה יגרום לך לעבוד על משהו עד מאוחר בלילה?'"),
    # ו. שאלות חשיבה (10, אחת בלחץ זמן)
    *[THINK(k) for k in THINKING_KINDS if k != "logical"], THINK("logical", timed=True),
    # ז. משימות מעשיות
    slot("t_creative_uses", "task", "כמה שיותר שימושים לחפץ פשוט", ["creativity", "creative_thinking", "task_creative", "fit_creative"], [9],
         guide="בקש כמה שיותר שימושים לאטב משרדי או ללבנה, תוך דקה."),
    slot("t_priority", "task", "תעדוף וניהול זמן", ["task_priority", "task_time", "planning", "organization", "decision_making"], [9, 10],
         guide="תן 6 משימות מותאמות גיל עם זמנים שונים, ובקש לסדר לפי עדיפות עם נימוק קצר."),
    slot("t_plan_project", "task", "תכנון פרויקט קטן", ["task_plan", "planning", "info_org", "fit_projects", "fit_manage"], [9, 11],
         variants={"12-14": "אירוע כיתתי", "15-18": "אירוע שכבתי", "19-25": "השקת מיזם קטן", "26+": "השקת מוצר קטן"}),
    slot("t_case_partial", "task", "ניתוח מקרה עם מידע חלקי וקבלת החלטה", ["task_case", "task_partial", "task_decision", "decision_making", "caution"], [9, 3],
         guide="תאר מקרה קצר עם מידע חסר (למשל שני ספקים, נתונים חלקיים). בקש החלטה ומה עוד היה רוצה לדעת."),
    slot("t_conflict_sim", "task", "סימולציית קונפליקט", ["task_conflict", "task_leadership", "assertiveness", "empathy", "boundaries", "anger_control"], [4, 5, 6],
         rounds=3, guide="שחק דמות כועסת (חבר לכיתה או עמית לפי הגיל) שמאשימה אותו שלא עשה את חלקו. 3 סבבים, ואז שמור."),
    slot("t_pitch", "task", "הצגת רעיון: שכנע אותי", ["task_pitch", "persuasion", "expression", "self_confidence", "influence"], [6, 10],
         guide="בקש לשכנע אותך בשלושה משפטים במשהו מותאם גיל (למשל שכדאי להאריך את ההפסקה)."),
    slot("t_self_learn", "task", "למידה עצמאית: כלל חדש ויישומו", ["task_self_learn", "learning", "instructions", "learn_experience"], [3],
         guide="הסבר כלל מומצא בשתי שורות (למשל: בכל מילה מחליפים את האות הראשונה באות שאחריה באלף-בית), ובקש ליישם על 2 מילים."),
    slot("t_memory_show", "memory_show", "זיכרון: הצגת מילים", [], [3],
         guide="הצג את 7 המילים שבשדה words, ובקש לזכור אותן להמשך. אין צורך שיענה דבר מלבד 'מוכן'."),
    slot("t_memory_recall", "memory_recall", "זיכרון: שחזור המילים", ["short_memory", "working_memory", "task_memory"], [3],
         guide="בקש לכתוב את כל המילים שהוא זוכר מרשימת המילים שהוצגה קודם. אל תזכיר את המילים עצמן!"),
    slot("t_strategy", "task", "דילמת משחק אסטרטגיה: סיכון מול ביטחון", ["task_strategy", "strategic", "risk_taking", "caution"], [9],
         guide="משחק: אפשר לקבל 50 נקודות בטוחות, או להטיל מטבע: 120 נקודות או כלום. מה תבחר ולמה? אחר כך: ואם זה הסיבוב האחרון ואתה מפגר?"),
    # ח. משבצות מבחינות בין מקצועות קרובים
    slot("d_children", "distinguish", "סבלנות לילדים מול מבוגרים", ["fit_children", "patience", "fit_teaching"], [11],
         guide="שאל עם מי היה מעדיף לעבוד: ילדים קטנים, בני נוער או מבוגרים, ותן מצב קטן עם ילד שמתעקש."),
    slot("d_numbers", "distinguish", "דיוק מספרי", ["precision", "fit_precision", "fit_data", "math"], [3, 11],
         guide="תן רשימה קצרה של 5 סכומים עם טעות אחת מוסתרת, ובקש למצוא אותה."),
    slot("d_tech", "distinguish", "סקרנות טכנית", ["fit_tech", "problem_solving", "curiosity"], [11],
         guide="שאל: 'משהו בבית הפסיק לעבוד (למשל הראוטר), מה אתה עושה?'"),
    slot("d_others_difficulty", "distinguish", "תגובה לקושי של אדם אחר", ["fit_care", "fit_teaching", "empathy", "sensitivity", "active_listening"], [4, 11],
         guide="תאר מישהו קרוב שמתקשה ומתוסכל. מה תעשה? (בודק אם נוטה ללמד ולהסביר או להקשיב ולתמוך)"),
    slot("d_movement_senses", "distinguish", "תנועה מול ישיבה, רגישות לצלילים ולמראה", ["fit_physical", "fit_music", "fit_visual"], [2, 11],
         guide="שאל אם מעדיף לזוז או לשבת, ואם שם לב לצלילים (מנגינה, רעש) או לעיצוב של מקומות."),
]

# תכונות לניתוח סגנון כתיבה (אוטומטי מכל התשובות, בסיום)
WRITING_STYLE_TRAITS = ["expression", "verbal", "conscientiousness", "extraversion", "authenticity", "self_confidence"]
# תכונות לניתוח תמונות לפי סוג
IMAGE_TRAITS = {
    "face": ["extraversion", "self_confidence", "optimism", "agreeableness", "caution"],
    "palm": ["creativity", "persistence", "fit_physical", "emotional_stability", "independence"],
    "handwriting": ["conscientiousness", "precision", "creativity", "extraversion", "patience"],
}
