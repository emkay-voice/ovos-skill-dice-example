# Roll a dice – made with Emkay Blocks (https://blocks.emkay.ai).
# The blocks are in blocks.json in the repository; open it in Emkay Blocks to change them.
from . import my_blocks
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills import OVOSSkill


def _face_expression(skill, name, seconds):
    """An expression on Emkay's face for a moment – happy, laughing, a wink … (ovos.face.expression). Inside *Emkay does these expressions* it is one of the steps."""
    from ovos_bus_client.message import Message
    step = {"name": name, "seconds": max(0.3, min(30.0, float(seconds or 2)))}
    building = getattr(skill, "_face_steps_building", None)
    if building is not None:
        building.append(step)
    else:
        skill.bus.emit(Message("ovos.face.expression", step))


def _page_add(skill, node):
    """Put a part on the page being made – or, outside *show a page*, show it on a page of its own."""
    stack = getattr(skill, "_page_stack", None)
    if stack:
        stack[-1].append(node)
    else:
        _page_show(skill, [node])


def _page_begin(skill):
    """Start a page (or a row on it): the parts after this go on it."""
    if getattr(skill, "_page_stack", None) is None:
        skill._page_stack = []
    skill._page_stack.append([])


def _page_end(skill):
    """The parts put on the page (or the row) since _page_begin."""
    stack = getattr(skill, "_page_stack", None)
    return stack.pop() if stack else []


def _page_show(skill, nodes):
    """Show a page made of blocks on the screen (ovos-page/1, as SYSTEM_page). A tap on one of its buttons is as if its words were said."""
    import time
    from ovos_bus_client.message import Message

    def tidy(parts):
        out = []
        for n in parts:
            if n.get("type") == "row":
                n = {**n, "children": tidy(n.get("children") or [])}
            if n.get("type") == "button":
                if out and out[-1].get("type") == "buttons":
                    out[-1]["children"].append(n)
                    continue
                n = {"type": "buttons", "children": [n]}
            out.append(n)
        return out

    flat = []
    for n in nodes:
        flat += (n.get("children") or []) if n.get("type") == "row" else [n]
    skill.gui["page"] = {"format": "ovos-page/1", "align": "top", "children": tidy(nodes)}
    # for a screen that doesn't know pages: the heading and the texts
    skill.gui["title"] = next((n["text"] for n in flat if n.get("type") == "heading"), "")
    skill.gui["text"] = "\n".join(n["text"] for n in flat if n.get("type") in ("text", "big", "markdown"))
    if not getattr(skill, "_page_taps", None):
        skill._page_taps = {"words": "", "at": 0.0}

        def tapped(message):
            if message.msg_type == "gui.interaction":
                if message.data.get("namespace") != skill.skill_id or message.data.get("event") != "say":
                    return
                data = message.data.get("data") or {}
            else:
                data = message.data or {}
            words = str(data.get("utterance") or "").strip()
            last = skill._page_taps
            # the same tap can come both ways (ovos-gui and GUI-1): once is enough
            if not words or (words == last["words"] and time.monotonic() - last["at"] < 1.5):
                return
            last["words"], last["at"] = words, time.monotonic()
            skill.bus.emit(Message("recognizer_loop:utterance", {"utterances": [words], "lang": skill.lang}))

        skill.add_event(f"{skill.skill_id}.say", tapped)
        skill.add_event("gui.interaction", tapped)
    skill.gui.show_page("SYSTEM_page")


class RollADiceSkill(OVOSSkill):
    def initialize(self):
        # the skill's variables: there between sentences while the skill runs
        self.number = None

    @intent_handler("roll_a_dice.intent")
    def handle_roll_a_dice(self, message):
        self.number = my_blocks.roll_a_dice_with(self, 6)
        _face_expression(self, "surprised", 1)
        self.speak_dialog("say_1", {"number": self.number})
        _page_begin(self)
        try:
            _page_add(self, {"type": "big", "text": self.load_lang(lang=self.lang).render_dialog("page_1", {"number": self.number})})
            _page_words = self.load_lang(lang=self.lang).render_dialog("page_2", None)
            _page_add(self, {"type": "button", "label": _page_words, "event": "say", "data": {"utterance": _page_words}})
        finally:
            _page_parts = _page_end(self)
        _page_show(self, _page_parts)
