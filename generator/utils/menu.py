import ast
import json


def read_menu(text):
    """The list of tabs in a stored menu.

    Menus are saved as JSON. Rows written before that may hold a Python literal
    instead (single quotes), which is all ast.literal_eval is still here for: it
    can't read JSON's true, false or null.
    """
    try:
        return json.loads(text)
    except ValueError:
        return ast.literal_eval(text)
