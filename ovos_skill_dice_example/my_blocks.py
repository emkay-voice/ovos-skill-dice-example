"""Roll a dice – your own blocks, made in Emkay Blocks.

Each block is a function: `skill` is the skill (skill.speak(...), skill.settings,
skill.gui), the rest are the block's inputs. A block that gives a value returns it."""


def roll_a_dice_with(skill, sides):
    import random
    return random.randint(1, int(sides))
