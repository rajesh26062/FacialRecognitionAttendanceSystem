"""Keep existing fixed-size panels reachable on shorter desktop windows."""
import tkinter as tk
from tkinter import ttk


def panel(root, width=1280, height=645):
    root.geometry(f"{min(width, root.winfo_screenwidth()-40)}x{min(height, root.winfo_screenheight()-100)}")
    canvas = tk.Canvas(root, highlightthickness=0, bg="#031F3C", scrollregion=(0, 0, width, height))
    horizontal = ttk.Scrollbar(root, orient="horizontal", command=canvas.xview)
    vertical = ttk.Scrollbar(root, orient="vertical", command=canvas.yview)
    canvas.configure(xscrollcommand=horizontal.set, yscrollcommand=vertical.set)
    root.grid_rowconfigure(0, weight=1)
    root.grid_columnconfigure(0, weight=1)
    canvas.grid(row=0, column=0, sticky="nsew")
    body = tk.Frame(canvas, width=width, height=height, bg="#031F3C")
    item = canvas.create_window(0, 0, window=body, anchor="nw")

    def resize(event):
        if event.width < width:
            horizontal.grid(row=1, column=0, sticky="ew")
        else:
            horizontal.grid_remove()
        if event.height < height:
            vertical.grid(row=0, column=1, sticky="ns")
        else:
            vertical.grid_remove()
        canvas.coords(item, max(0, (event.width-width)//2), max(0, (event.height-height)//2))

    def reveal(event):
        widget = event.widget
        if not str(widget).startswith(str(body) + "."):
            return
        # Scroll only the axes on which the focused control is clipped.
        for origin, extent, size, offset, viewport, total, move in (
            (widget.winfo_rootx(), widget.winfo_width(), width, body.winfo_rootx(),
             canvas.winfo_width(), canvas.canvasx(0), canvas.xview_moveto),
            (widget.winfo_rooty(), widget.winfo_height(), height, body.winfo_rooty(),
             canvas.winfo_height(), canvas.canvasy(0), canvas.yview_moveto),
        ):
            start = origin - offset
            if start < total or extent > viewport:
                move(max(0, start - 6) / size)
            elif start + extent > total + viewport:
                move((start + extent + 6 - viewport) / size)

    root.bind("<FocusIn>", reveal, add="+")
    canvas.bind("<Configure>", resize)
    return body


def toolbar(parent, actions):
    for index, (title, action) in enumerate(actions):
        parent.columnconfigure(index, weight=1, uniform="action")
        ttk.Button(parent, text=title, command=action, width=1).grid(
            column=index, row=0, padx=2, pady=3, sticky="ew")

def section(body, title, subtitle):
    """Native controls and text only. No third-party artwork."""
    tk.Frame(body, bg="#26b5a9").place(x=50, y=34, width=5, height=68)
    for text, y, font, color in ((title, 32, ("Helvetica", 29, "bold"), "#ffffff"),
                                 (subtitle, 78, ("Helvetica", 15), "#b8d9ea")):
        tk.Label(body, text=text, font=font, fg=color, bg="#031F3C").place(x=76, y=y)
    area = tk.Frame(body, bg="#eaf3f7")
    area.place(x=0, y=135, width=1280, height=510)
    return area


def action_tile(area, index, title, summary, callback):
    x, y = 48 + (index % 4) * 300, 30 + (index // 4) * 222
    card = tk.Frame(area, bg="white", highlightthickness=1, highlightbackground="#ccdce3")
    card.place(x=x, y=y, width=280, height=200)
    tk.Label(card, text=f"{index+1:02}", bg="white", fg="#086c66",
             font=("Helvetica", 17, "bold")).place(x=20, y=18)
    tk.Label(card, text=summary, bg="white", fg="#173953", justify="left", wraplength=232,
             font=("Helvetica", 15)).place(x=20, y=61)
    ttk.Button(card, text=title, command=callback).place(x=16, y=139, width=248, height=38)


def bind_record_table(table, populate):
    """Allow keyboard users to start a selection before any mouse click."""
    def start_selection(event):
        if table.focus():
            return
        rows = table.get_children()
        if rows:
            item = rows[-1] if event.keysym == "Up" else rows[0]
            table.focus(item)
            table.selection_set(item)
            table.see(item)
        return "break"

    # These are flat records. Left and Right reveal off-screen columns.
    def scroll_columns(event):
        table.xview_scroll(100 if event.keysym == "Right" else -100, "units")
        return "break"

    table.bind("<Left>", scroll_columns)
    table.bind("<Right>", scroll_columns)
    table.bind("<Down>", start_selection)
    table.bind("<Up>", start_selection)
    table.bind("<<TreeviewSelect>>", populate)
