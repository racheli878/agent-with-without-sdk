# agent_adk.py
# גרסה עם SDK: Google Agent Development Kit (ADK).
# ADK עושה לבד את מה שכתבנו ידנית ב-agent_raw.py: הגדרת הכלים מתוך הפונקציות,
# לולאת הכלים, ניהול ההיסטוריה (Session) ואכיפת פלט JSON (output_schema).
from google.adk.agents import LlmAgent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
import uuid
from google.genai import types
import common as C

USER = "user"


def _agent(name, instruction, model, temperature, **kw) -> LlmAgent:
    """יוצר סוכן ADK. ההוראה מועברת כפונקציה, כדי ש-ADK לא ינסה להחליף סוגריים מסולסלים בהוראה במשתני מצב."""
    return LlmAgent(name=name, model=model, instruction=lambda ctx: instruction,
                    generate_content_config=C.gen_config(temperature), **kw)


def _runner(agent: LlmAgent) -> Runner:
    """Runner מריץ סוכן ומנהל את הסשנים שלו בזיכרון. auto_create_session: סשן נוצר לבד בפעם הראשונה."""
    return Runner(agent=agent, app_name=agent.name, session_service=InMemorySessionService(), auto_create_session=True)


def _run(runner: Runner, session_id: str, parts: list) -> tuple[str, dict]:
    """שולח הודעה לסוכן. ADK מריץ בעצמו את כל סבבי הכלים בדרך.
    מחזיר את התשובה הסופית ואת השינויים במצב (state), שם נשמר פלט ה-JSON של סוכני העזר."""
    final, state = "", {}
    for event in runner.run(user_id=USER, session_id=session_id, new_message=types.Content(role="user", parts=parts)):
        state.update(event.actions.state_delta)
        if event.is_final_response() and event.content and event.content.parts:
            final = "".join(p.text or "" for p in event.content.parts)
    return final, state


class AdkEngine:
    """מנוע הסוכן עם ADK. אותו ממשק כמו RawEngine: start, send, finish."""

    def __init__(self):
        # כל סוכן עזר הוא LlmAgent עם output_schema: ADK אוכף את הסכמה ושומר את התוצאה במצב (state)
        self.helpers = {}
        for name, (instruction, schema, temperature, model) in C.HELPERS.items():
            agent = _agent(name, instruction, model, temperature, output_schema=schema, output_key="result")
            self.helpers[name] = _runner(agent)

    def _helper(self, name, prompt, image=None):
        """מפעיל סוכן עזר בסשן חדש, וקורא את התוצאה המובנית מתוך מצב הסשן."""
        parts = [types.Part(text=prompt)] + ([types.Part.from_bytes(data=image[0], mime_type=image[1])] if image else [])
        _, state = _run(self.helpers[name], str(uuid.uuid4()), parts)  # סשן חדש לכל קריאה
        result = state.get("result")
        return C.HELPERS[name][1].model_validate(result) if result else None

    # ---------- הממשק לאפליקציה ----------
    def start(self, user_info: dict, images: dict) -> C.Reply:
        """מאתחל סשן, מנתח תמונות ומחזיר את ההודעה הראשונה."""
        self.session = s = C.Session(user_info, self._helper)
        s.analyze_images(images)
        # הכלים הם פונקציות פייתון רגילות: ADK בונה את ההגדרות שלהן מהחתימה ומה-docstring,
        # ומריץ אותן לבד כשהמודל מבקש (במקום הלולאה הידנית)
        interviewer = _agent("interviewer", s.interviewer_prompt(), C.MODEL, C.INTERVIEWER_TEMPERATURE,
                             tools=[s.next_slot, s.save_answer, s.create_thinking_question, s.progress])
        self.runner, self.sid = _runner(interviewer), str(uuid.uuid4())  # ההיסטוריה נשמרת בסשן של ADK
        return s.reply(_run(self.runner, self.sid, [types.Part(text=C.START_MESSAGE)])[0])

    def send(self, text: str, response_seconds: float) -> C.Reply:
        """מקבל תשובת משתמש ומחזיר את ההודעה הבאה."""
        self.session.add_user_text(text, response_seconds)
        return self.session.reply(_run(self.runner, self.sid, [types.Part(text=text)])[0])

    def finish(self) -> C.Summary:
        return self.session.build_summary()
