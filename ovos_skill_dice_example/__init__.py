# Roll a dice – made with Emkay Blocks (https://blocks.emkay.ai).
# The blocks are in blocks.json in the repository; open it in Emkay Blocks to change them.
from . import my_blocks
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills import OVOSSkill


def _show_text(skill, value):
    """Show a text or a number, big, on the screen."""
    skill.gui.show_text(str(value))


class RollADiceSkill(OVOSSkill):
    def initialize(self):
        # the skill's variables: there between sentences while the skill runs
        self.number = None

    @intent_handler("roll_a_dice.intent")
    def handle_roll_a_dice(self, message):
        self.number = my_blocks.roll_a_dice_with(self, 6)
        self.speak_dialog("say_1", {"number": self.number})
        _show_text(self, self.number)
