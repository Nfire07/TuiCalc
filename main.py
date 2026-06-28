"""
Author: Mele Nicolo' Emanuele
Date: 2026-06-28
License: MIT
Description: Terminal calculator built with Textual, supporting basic
arithmetic, modulo and power operations through a reorganized keypad.
"""

from textual.app import App, ComposeResult
from textual.widgets import Button, Footer, Header, Input, Static

OPERATOR_SYMBOLS = {
    "add": "+",
    "sub": "-",
    "mul": "*",
    "div": "/",
    "mod": "%",
    "pow": "^",
}

EVAL_REPLACEMENTS = {
    "^": "**",
}


class Display(Static):
    def compose(self) -> ComposeResult:
        # @desc Builds the read-only input widget used to show the current expression
        yield Input(value="0", id="display", disabled=True)


class Keypad(Static):
    def compose(self) -> ComposeResult:
        # @desc Builds and yields every keypad button in the calculator layout
        yield Button("7", id="b7")
        yield Button("8", id="b8")
        yield Button("9", id="b9")
        yield Button("/", id="div")

        yield Button("4", id="b4")
        yield Button("5", id="b5")
        yield Button("6", id="b6")
        yield Button("*", id="mul")

        yield Button("1", id="b1")
        yield Button("2", id="b2")
        yield Button("3", id="b3")
        yield Button("-", id="sub")

        yield Button("0", id="b0")
        yield Button(".", id="dot")
        yield Button("%", id="mod")
        yield Button("^", id="pow")

        yield Button("C", id="clear")
        yield Button("=", id="eq")
        yield Button("+", id="add")

    def evaluate_expression(self, raw_expression: str) -> str:
        # @param raw_expression: str - expression as typed by the user, using "^" for power
        # @return: str - evaluated result as a string, or "Error" if evaluation fails
        # @desc Converts user-facing operators into Python syntax and evaluates the result
        python_expression = raw_expression
        for symbol, replacement in EVAL_REPLACEMENTS.items():
            python_expression = python_expression.replace(symbol, replacement)

        try:
            return str(eval(python_expression))
        except Exception:
            return "Error"

    def get_last_operand(self, expression: str) -> str:
        # @param expression: str - full current expression
        # @return: str - the operand segment after the last operator in the expression
        # @desc Extracts the last numeric operand from the expression for dot validation
        last_operand = expression
        for operator_symbol in OPERATOR_SYMBOLS.values():
            last_operand = last_operand.split(operator_symbol)[-1]

        return last_operand

    def on_button_pressed(self, event: Button.Pressed) -> None:
        # @param event: Button.Pressed - the Textual event raised when a button is pressed
        # @return: None
        # @desc Handles digit, operator, dot, equals and clear button presses
        application = self.app
        display = application.query_one("#display", Input)

        button_id = event.button.id
        button_label = str(event.button.label)

        if button_id == "clear":
            application.expr = "0"
            application.just_evaluated = False
            display.value = application.expr
            return

        if button_id == "eq":
            application.expr = self.evaluate_expression(application.expr)
            application.just_evaluated = True
            display.value = application.expr
            return

        if application.expr == "Error":
            application.expr = "0"

        if button_id.startswith("b"):
            if application.just_evaluated:
                application.expr = button_label
                application.just_evaluated = False
            elif application.expr == "0":
                application.expr = button_label
            else:
                application.expr += button_label

        elif button_id == "dot":
            if application.just_evaluated:
                application.expr = "0."
                application.just_evaluated = False
            else:
                last_operand = self.get_last_operand(application.expr)
                if "." not in last_operand:
                    application.expr += "."

        elif button_id in OPERATOR_SYMBOLS:
            if application.expr[-1] not in OPERATOR_SYMBOLS.values():
                application.expr += OPERATOR_SYMBOLS[button_id]

            application.just_evaluated = False

        display.value = application.expr


class Calculator(App):
    CSS_PATH = "main.tcss"

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("c", "clear", "Clear"),
        ("backspace", "backspace", "Backspace"),
        ("e", "press('eq')", "evaluate"),
        ("=", "press('eq')", "evaluate"),
        
        ("0", "press('b0')", ""),
        ("1", "press('b1')", ""),
        ("2", "press('b2')", ""),
        ("3", "press('b3')", ""),
        ("4", "press('b4')", ""),
        ("5", "press('b5')", ""),
        ("6", "press('b6')", ""),
        ("7", "press('b7')", ""),
        ("8", "press('b8')", ""),
        ("9", "press('b9')", ""),

        (".", "press('dot')", ""),
        ("+", "press('add')", ""),
        ("-", "press('sub')", ""),
        ("*", "press('mul')", ""),
        ("/", "press('div')", ""),
        ("%", "press('mod')", ""),
        ("^", "press('pow')", ""),
        
    ]

    def __init__(self):
        # @param self: Calculator - the application instance being initialized
        # @return: None
        # @desc Initializes the current expression and the just-evaluated state flag
        super().__init__()
        self.expr = "0"
        self.just_evaluated = False

    def compose(self) -> ComposeResult:
        # @desc Builds the overall application layout with header, display, keypad and footer
        yield Header(show_clock=True)
        yield Display()
        yield Keypad()
        yield Footer()

    def action_clear(self) -> None:
        # @param self: Calculator - the application instance
        # @return: None
        # @desc Resets the current expression back to its initial state
        self.expr = "0"
        self.just_evaluated = False
        self.query_one("#display", Input).value = self.expr

    def action_backspace(self) -> None:
        # @param self: Calculator - the application instance
        # @return: None
        # @desc Removes the last character of the expression or resets after evaluation
        if self.just_evaluated:
            self.expr = "0"
            self.just_evaluated = False
        else:
            self.expr = self.expr[:-1] if len(self.expr) > 1 else "0"

        self.query_one("#display", Input).value = self.expr

    def action_press(self, button_id: str) -> None:
        # @param button_id: str - identifier of the button to simulate a press for
        # @return: None
        # @desc Simulates a button press triggered by a keyboard binding and removes focus
        button = self.query_one(f"#{button_id}", Button)

        self.query_one(Keypad).on_button_pressed(Button.Pressed(button))

        if button.has_focus:
            button.blur()


if __name__ == "__main__":
    Calculator().run()