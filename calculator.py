
import tkinter as tk
from tkinter import messagebox
import ast
import operator
import re
import math

# =====================================
# SMART CALCULATOR VERSION 2.0
# =====================================

root = tk.Tk()
root.title("Sagar's Calculator")
root.geometry("460x680")
root.resizable(False, False)
root.configure(bg="#171923")

# =====================================
# COLORS
# =====================================

BG = "#171923"
DISPLAY_BG = "#252A38"
NUMBER_COLOR = "#343B4A"
OPERATOR_COLOR = "#48566B"
EQUAL_COLOR = "#2563EB"
CLEAR_COLOR = "#DC2626"
TEXT_COLOR = "#FFFFFF"

# =====================================
# DISPLAY
# =====================================

display = tk.Entry(
    root,
    font=("Arial", 25),
    bg=DISPLAY_BG,
    fg=TEXT_COLOR,
    insertbackground="white",
    justify="right",
    relief="flat",
    borderwidth=0
)

display.pack(
    fill="x",
    padx=15,
    pady=15,
    ipady=18
)

# =====================================
# HISTORY
# =====================================

history_title = tk.Label(
    root,
    text="CALCULATION HISTORY",
    bg=BG,
    fg="#A5B4FC",
    font=("Arial", 11, "bold")
)

history_title.pack(pady=(5, 5))

history = tk.Listbox(
    root,
    height=5,
    font=("Arial", 11),
    bg=DISPLAY_BG,
    fg=TEXT_COLOR,
    selectbackground=EQUAL_COLOR,
    relief="flat"
)

history.pack(fill="x", padx=15, pady=5)

# =====================================
# SAFE BODMAS CALCULATOR
# =====================================

operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


def evaluate(node):

    if isinstance(node, ast.Expression):
        return evaluate(node.body)

    elif isinstance(node, ast.Constant):

        if type(node.value) in (int, float):
            return node.value

        raise ValueError("Invalid number")

    elif isinstance(node, ast.BinOp):

        op_type = type(node.op)

        if op_type not in operators:
            raise ValueError("Invalid operator")

        left = evaluate(node.left)
        right = evaluate(node.right)

        if not math.isfinite(left) or not math.isfinite(right):
            raise ValueError("Number too large")

        if op_type == ast.Pow:
            if abs(right) > 100 or abs(left) > 1000:
                raise ValueError("Power too large")

        result = operators[op_type](left, right)

        if not math.isfinite(result):
            raise ValueError("Result too large")

        return result

    elif isinstance(node, ast.UnaryOp):

        op_type = type(node.op)

        if op_type not in operators:
            raise ValueError("Invalid operator")

        return operators[op_type](evaluate(node.operand))

    raise ValueError("Invalid expression")


# =====================================
# CALCULATION FUNCTION
# =====================================

def calculate():

    expression = display.get().strip()

    if not expression:
        return

    try:

        if len(expression) > 200:
            raise ValueError("Expression too long")

        # Convert percentage into division by 100
        expression = re.sub(
            r'(\d+(?:\.\d*)?|\.\d+)%',
            r'(\1/100)',
            expression
        )

        # Convert expression into syntax tree
        tree = ast.parse(expression, mode="eval")

        result = evaluate(tree)

        # Format result
        if isinstance(result, float):
            result = round(result, 10)

            if result == int(result):
                result = int(result)

        # Add to history
        original = display.get()

        history.insert(
            0,
            f"{original} = {result}"
        )

        # Show result
        display.delete(0, tk.END)
        display.insert(0, str(result))

    except ZeroDivisionError:
        show_error("Cannot divide by zero")

    except (ValueError, SyntaxError, OverflowError):
        show_error("Invalid expression")

    except Exception:
        show_error("Calculation error")


# =====================================
# ERROR FUNCTION
# =====================================

def show_error(message):

    display.delete(0, tk.END)
    display.insert(0, message)


# =====================================
# BUTTON FUNCTIONS
# =====================================

def click(value):

    display.insert(tk.END, value)


def clear():

    display.delete(0, tk.END)


def backspace():

    current = display.get()

    display.delete(0, tk.END)
    display.insert(0, current[:-1])


def clear_history():

    history.delete(0, tk.END)


def use_history(event):

    selected = history.curselection()

    if selected:

        item = history.get(selected[0])
        result = item.split(" = ")[-1]

        display.delete(0, tk.END)
        display.insert(0, result)


history.bind("<Double-Button-1>", use_history)


# =====================================
# BUTTON LAYOUT
# =====================================

buttons = [

    ["7", "8", "9", "/"],
    ["4", "5", "6", "*"],
    ["1", "2", "3", "-"],
    ["0", ".", "(", ")"],
    ["+", "%", "^", "⌫"]

]


for row in buttons:

    frame = tk.Frame(root, bg=BG)

    frame.pack(
        expand=True,
        fill="both",
        padx=10
    )

    for value in row:

        if value == "⌫":
            command = backspace
        elif value == "^":
            command = lambda: click("**")
        else:
            command = lambda v=value: click(v)

        color = (
            OPERATOR_COLOR
            if value in ["/", "*", "-", "+", "%", "^"]
            else NUMBER_COLOR
        )

        button = tk.Button(
            frame,
            text=value,
            font=("Arial", 19, "bold"),
            bg=color,
            fg=TEXT_COLOR,
            activebackground="#64748B",
            activeforeground="white",
            relief="flat",
            command=command,
            cursor="hand2"
        )

        button.pack(
            side="left",
            expand=True,
            fill="both",
            padx=3,
            pady=3
        )


# =====================================
# CLEAR AND EQUAL BUTTONS
# =====================================

bottom = tk.Frame(root, bg=BG)

bottom.pack(
    expand=True,
    fill="both",
    padx=10,
    pady=5
)

tk.Button(
    bottom,
    text="CLEAR",
    font=("Arial", 16, "bold"),
    bg=CLEAR_COLOR,
    fg="white",
    relief="flat",
    command=clear
).pack(
    side="left",
    expand=True,
    fill="both",
    padx=3
)

tk.Button(
    bottom,
    text="=",
    font=("Arial", 20, "bold"),
    bg=EQUAL_COLOR,
    fg="white",
    relief="flat",
    command=calculate
).pack(
    side="left",
    expand=True,
    fill="both",
    padx=3
)


# =====================================
# HISTORY CLEAR BUTTON
# =====================================

tk.Button(
    root,
    text="CLEAR HISTORY",
    font=("Arial", 10),
    bg=BG,
    fg="#A5B4FC",
    relief="flat",
    command=clear_history
).pack(pady=5)


# =====================================
# KEYBOARD SUPPORT
# =====================================

root.bind("<Return>", lambda event: calculate())
root.bind("<Escape>", lambda event: clear())

# =====================================
# RUN APPLICATION
# =====================================

root.mainloop()
