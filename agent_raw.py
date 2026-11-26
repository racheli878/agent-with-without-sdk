# agent_raw.py
# גרסה בלי SDK: משתמשת רק בספרייה הבסיסית google-genai.
# כל מה שסוכן צריך כתבנו כאן ידנית: הגדרת הכלים, לולאת הכלים, ניהול ההיסטוריה,
# הפעלת סוכני העזר והפיכת הפלט שלהם לאובייקטים.
from google import genai
from google.genai import types
import common as C


# ---------- הגדרת הכלים ידנית ----------
# ב-ADK הגדרות אלה נוצרות אוטומטית מחתימת הפונקציה ומה-docstring. כאן כותבים אותן ביד.
def _tool(name, description, **params):
    """יוצר הגדרת כלי (FunctionDeclaration). params: שם פרמטר -> (סוג, תיאור)."""
    props = {p: types.Schema(type=t, description=d) for p, (t, d) in params.items()}
    return types.FunctionDeclaration(
        name=name, description=description,
        parameters=types.Schema(type="OBJECT", properties=props, required=list(params)) if params else None)


TOOLS = types.Tool(function_declarations=[
    _tool("next_slot", "מחזיר את המשבצת הבאה בסוללה: נושא, גרסת גיל והנחיות לניסוח השאלה."),
    _tool("save_answer", "שומר את תשובת המשתמש למשבצת הנוכחית: מפעיל את מחלץ הראיות או את המדרג.",
          slot_id=("STRING", "מזהה המשבצת הנוכחית")),
    _tool("create_thinking_question", "מייצר שאלת חשיבה חדשה לפי סוג ורמת קושי. מחזיר רק את השאלה, בלי התשובה.",
          kind=("STRING", "סוג שאלת החשיבה"), level=("INTEGER", "רמת קושי 1 עד 5")),
    _tool("progress", "מחזיר כמה משבצות הושלמו וכמה נשארו."),
])


class RawEngine:
    """מנוע הסוכן בלי SDK. אותו ממשק כמו AdkEngine: start, send, finish."""

    def __init__(self):
        self.client = genai.Client(api_key=C.API_KEY)  # לקוח אחד לכל הקריאות

    # ---------- סוכני עזר: קריאה בודדת עם פלט JSON אכוף ----------
    def _helper(self, name, prompt, image=None):
        """מפעיל סוכן עזר: שולח הוראה + קלט, ומקבל אובייקט pydantic לפי הסכמה."""
        instruction, schema, temperature, model = C.HELPERS[name]
        contents = [prompt] + ([types.Part.from_bytes(data=image[0], mime_type=image[1])] if image else [])
        response = self.client.models.generate_content(
            model=model, contents=contents,
            config=C.gen_config(temperature, system_instruction=instruction,
                                response_mime_type="application/json", response_schema=schema))
        return response.parsed  # הספרייה ממירה את ה-JSON לאובייקט של הסכמה

    # ---------- הממשק לאפליקציה ----------
    def start(self, user_info: dict, images: dict) -> C.Reply:
        """מאתחל סשן, מנתח תמונות ומחזיר את ההודעה הראשונה."""
        self.session = C.Session(user_info, self._helper)
        self.session.analyze_images(images)
        self.history = []  # ניהול היסטוריה ידני: רשימת כל ההודעות בשיחה
        self.config = C.gen_config(
            C.INTERVIEWER_TEMPERATURE, system_instruction=self.session.interviewer_prompt(), tools=[TOOLS],
            # חובה: מכבים את ההרצה האוטומטית של כלים, כדי לכתוב את הלולאה בעצמנו
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True))
        return self.session.reply(self._turn(C.START_MESSAGE))

    def send(self, text: str, response_seconds: float) -> C.Reply:
        """מקבל תשובת משתמש ומחזיר את ההודעה הבאה."""
        self.session.add_user_text(text, response_seconds)
        return self.session.reply(self._turn(text))

    def finish(self) -> C.Summary:
        return self.session.build_summary()

    # ---------- לולאת הכלים הידנית (את זה ADK עושה לבד) ----------
    def _turn(self, text: str) -> str:
        """שליחה -> בדיקה אם המודל ביקש כלי -> הרצה -> החזרת התוצאה -> שוב, עד שיש טקסט."""
        self.history.append(types.Content(role="user", parts=[types.Part(text=text)]))
        for _ in range(C.MAX_TOOL_STEPS):
            response = self.client.models.generate_content(model=C.MODEL, contents=self.history, config=self.config)
            content = response.candidates[0].content
            self.history.append(content)  # שומרים את תשובת המודל כמו שהיא (כולל חתימות מחשבה)
            calls = response.function_calls
            if not calls:  # אין בקשת כלי: זו התשובה למשתמש
                return response.text or ""
            # מריצים כל כלי שהמודל ביקש, ומחזירים לו את התוצאות כהודעה אחת
            results = [types.Part.from_function_response(name=c.name, response=self._run_tool(c.name, c.args or {}))
                       for c in calls]
            self.history.append(types.Content(role="user", parts=results))
        return "סליחה, משהו השתבש. אפשר לנסות לענות שוב?"

    def _run_tool(self, name: str, args: dict) -> dict:
        """מוצא את הפונקציה לפי השם שהמודל שלח ומריץ אותה."""
        tools = {"next_slot": self.session.next_slot, "save_answer": self.session.save_answer,
                 "create_thinking_question": self.session.create_thinking_question, "progress": self.session.progress}
        if name not in tools:
            return {"error": f"אין כלי בשם {name}"}
        try:
            return tools[name](**args)
        except TypeError as e:  # המודל שלח פרמטרים שגויים
            return {"error": str(e)}
