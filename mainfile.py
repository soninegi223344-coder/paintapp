from tkinter import *
from tkinter import colorchooser, filedialog

from PIL import Image, ImageTk, ImageDraw
import os
os.environ["PATH"] += os.pathsep + r"C:\Program Files\gs\gs10.08.0\bin"

root = Tk()
root.title("Sujal Paint")
root.geometry("1100x600")

# ---------------------------------------------------------------- Images

pencilimage = ImageTk.PhotoImage(Image.open("pencil.png"))
erasor_image = ImageTk.PhotoImage(Image.open("eraser.png"))
square_image = ImageTk.PhotoImage(Image.open("square.png"))
trinage_image = ImageTk.PhotoImage(Image.open("triangle.png"))
circle_image = ImageTk.PhotoImage(Image.open("circle.png"))
cuboid_image = ImageTk.PhotoImage(Image.open("cuboid.png"))
color_image = ImageTk.PhotoImage(Image.open("color.png"))
bucket_image = ImageTk.PhotoImage(Image.open("paint.png"))
line_image = ImageTk.PhotoImage(Image.open("remove.png"))
rombus_image = ImageTk.PhotoImage(Image.open("dots.png"))
Curve_line = ImageTk.PhotoImage(Image.open("curve_line.png"))


# ---------------------------------------------------------------- Frames
frame1 = Frame(root, height=150, width=1100, bg="white")
frame1.pack(fill="x")

frame2 = Frame(root)
frame2.pack(fill="both", expand=True)

canvas = Canvas(frame2, bg="white")
canvas.pack(fill="both", expand=True)

# for the bucket setup
text_frame = Frame(frame1)

text_entry = Entry(text_frame, font=("Arial", 12), width=25)
text_frame.grid(row=0, column=4, columnspan=3, padx=20)
text_entry.grid(row=0, column=0, padx=20)

control_frame = Frame(frame1)
control_frame.grid(row=0, column=8, padx=20)

# ------------------------------------------------------------- Variables
prevx = None
prevy = None
prev_draw = []
curr_draw = []

px = None
py = None
shape_item = None

draw_color = "black"
width = 2

shape_item1 = None
shape_item2 = None
lines = []

redo = []

selectedarea = None
coords1x = None
coords1y = None
coords2x = None
coords2y = None
items = []
last_x = last_y = 0
is_moving = False

# --------------------------------------------------------------- Helpers
def clear_redo():
    """Clear redo history."""
    redo.clear()


def width_of_tool(value):
    global width
    width = float(value)


def colorchose():
    """Choose outline color."""
    global draw_color

    color = colorchooser.askcolor(
        title="Choose the color for OUTLINE",
        initialcolor=draw_color
    )

    if color[1] is not None:
        draw_color = color[1]


def reset_selection():
    """Remove dashed selection box when switching tools or saving."""
    global selectedarea, items, is_moving
    if selectedarea is not None:
        canvas.delete(selectedarea)
        selectedarea = None
    items = []
    is_moving = False


def reset_bindings():
    """Cleanly clear old mouse bindings and selection box."""
    reset_selection()
    canvas.unbind("<Button-1>")
    canvas.unbind("<B1-Motion>")
    canvas.unbind("<ButtonRelease-1>")


# ------------------------------------------------------------ Undo / Redo
def undofunction(event=None):
    reset_selection()
    if prev_draw:
        last_draw = prev_draw.pop()
        redo.append(last_draw)

        for item in last_draw:
            canvas.itemconfig(item, state="hidden")


def redofunction(event=None):
    reset_selection()
    if redo:
        recall = redo.pop()
        prev_draw.append(recall)

        for item in recall:
            canvas.itemconfig(item, state="normal")


# ---------------------------------------------------------------- Pencil
def pencil():
    reset_bindings()

    def paint(event):
        global prevx, prevy

        x, y = event.x, event.y

        if prevx is None and prevy is None:
            clear_redo()

            item = canvas.create_oval(
                x - width / 2, y - width / 2,
                x + width / 2, y + width / 2,
                fill=draw_color,
                outline=draw_color,
                width=width
            )
        else:
            item = canvas.create_line(
                prevx, prevy, x, y,
                width=width,
                fill=draw_color,
                capstyle=ROUND,
                smooth=True
            )

        curr_draw.append(item)
        prevx, prevy = x, y

    def stop_paint(event):
        global prevx, prevy

        prevx = prevy = None

        if curr_draw:
            prev_draw.append(curr_draw.copy())
            curr_draw.clear()

    canvas.config(cursor="pencil")
    canvas.bind("<Button-1>", paint)
    canvas.bind("<B1-Motion>", paint)
    canvas.bind("<ButtonRelease-1>", stop_paint)


# ---------------------------------------------------------------- Eraser
def eraser():
    reset_bindings()

    def erase(event):
        global prevx, prevy

        x, y = event.x, event.y

        if prevx is None and prevy is None:
            clear_redo()

            item = canvas.create_rectangle(
                x - width / 2, y - width / 2,
                x + width / 2, y + width / 2,
                fill="white",
                outline="white"
            )
        else:
            item = canvas.create_line(
                prevx, prevy, x, y,
                width=width,
                fill="white",
                capstyle=ROUND,
                smooth=True
            )

        curr_draw.append(item)
        prevx, prevy = x, y

    def erase_off(event):
        global prevx, prevy

        prevx = prevy = None

        if curr_draw:
            prev_draw.append(curr_draw.copy())
            curr_draw.clear()

    canvas.config(cursor="dotbox")
    canvas.bind("<Button-1>", erase)
    canvas.bind("<B1-Motion>", erase)
    canvas.bind("<ButtonRelease-1>", erase_off)


# ------------------------------------------------------------- Rectangle
def rectangle_shape():
    reset_bindings()

    def start_location(event):
        global px, py, shape_item

        clear_redo()

        px, py = event.x, event.y

        shape_item = canvas.create_rectangle(
            px, py, px, py,
            fill="",
            outline=draw_color,
            width=width
        )

    def draw_rectangle(event):
        if shape_item is not None:
            canvas.coords(shape_item, px, py, event.x, event.y)

    def stop_location(event):
        global px, py, shape_item

        if shape_item is not None:
            prev_draw.append([shape_item])

        px = py = shape_item = None

    canvas.config(cursor="cross")
    canvas.bind("<Button-1>", start_location)
    canvas.bind("<B1-Motion>", draw_rectangle)
    canvas.bind("<ButtonRelease-1>", stop_location)


# -------------------------------------------------------------- Triangle
def triangle():
    reset_bindings()

    def start_location(event):
        global px, py, shape_item

        clear_redo()

        px, py = event.x, event.y

        shape_item = canvas.create_polygon(
            px, py, px, py, px, py,
            fill="",
            outline=draw_color,
            width=width
        )

    def draw_triangle(event):
        x, y = event.x, event.y

        if shape_item is not None:
            canvas.coords(
                shape_item,
                px, py,
                x, y,
                2 * px - x, y
            )

    def stop_location(event):
        global px, py, shape_item

        if shape_item is not None:
            prev_draw.append([shape_item])

        px = py = shape_item = None

    canvas.config(cursor="cross")
    canvas.bind("<Button-1>", start_location)
    canvas.bind("<B1-Motion>", draw_triangle)
    canvas.bind("<ButtonRelease-1>", stop_location)


# ---------------------------------------------------------------- Circle
def circle():
    reset_bindings()

    def start_location(event):
        global px, py, shape_item

        clear_redo()

        px, py = event.x, event.y

        shape_item = canvas.create_oval(
            px, py, px, py,
            fill="",
            outline=draw_color,
            width=width
        )

    def draw_circle(event):
        if shape_item is not None:
            canvas.coords(shape_item, px, py, event.x, event.y)

    def stop_location(event):
        global px, py, shape_item

        if shape_item is not None:
            prev_draw.append([shape_item])

        shape_item = None
        px = py = None

    canvas.config(cursor="cross")
    canvas.bind("<Button-1>", start_location)
    canvas.bind("<B1-Motion>", draw_circle)
    canvas.bind("<ButtonRelease-1>", stop_location)


# ---------------------------------------------------------------- Cuboid
def cuboid():
    global px, py, shape_item1, shape_item2, lines
    reset_bindings()

    def start_point(event):
        global px, py, shape_item1, shape_item2, lines

        clear_redo()

        px, py = event.x, event.y

        shape_item1 = canvas.create_rectangle(
            px, py, px, py,
            fill="",
            outline=draw_color,
            width=width
        )

        shape_item2 = canvas.create_rectangle(
            px, py, px, py,
            fill="",
            outline=draw_color,
            width=width
        )

        lines = [
            canvas.create_line(px, py, px, py, fill=draw_color, width=width),
            canvas.create_line(px, py, px, py, fill=draw_color, width=width),
            canvas.create_line(px, py, px, py, fill=draw_color, width=width),
            canvas.create_line(px, py, px, py, fill=draw_color, width=width)
        ]

    def cuboid_in_motion(event):
        x, y = event.x, event.y

        canvas.coords(shape_item1, px, py, x, y)

        canvas.coords(
            shape_item2,
            px - (x - px) / 2,
            py + (py - y) / 2,
            px + (x - px) / 2,
            y + (py - y) / 2
        )

        canvas.coords(
            lines[0],
            x, py,
            px + (x - px) / 2,
            py + (py - y) / 2
        )

        canvas.coords(
            lines[1],
            px - (x - px) / 2,
            py + (py - y) / 2,
            px, py
        )

        canvas.coords(
            lines[2],
            px - (x - px) / 2,
            y + (py - y) / 2,
            px, y
        )

        canvas.coords(
            lines[3],
            px + (x - px) / 2,
            y + (py - y) / 2,
            x, y
        )

    def stop_location(event):
        global px, py, shape_item1, shape_item2, lines

        if shape_item1 is not None and shape_item2 is not None:
            prev_draw.append([shape_item1, shape_item2] + lines.copy())

        px = py = None
        shape_item1 = shape_item2 = None
        lines.clear()

    canvas.config(cursor="cross")
    canvas.bind("<Button-1>", start_point)
    canvas.bind("<B1-Motion>", cuboid_in_motion)
    canvas.bind("<ButtonRelease-1>", stop_location)


# ------------------------------------------------------------------ Line
def line_draw():
    global px, py, shape_item
    reset_bindings()

    def start_point(event):
        global px, py, shape_item

        clear_redo()

        px = event.x
        py = event.y

        shape_item = canvas.create_line(
            px, py, px, py,
            fill=draw_color,
            width=width
        )

    def draw_line(event):
        if shape_item is not None:
            canvas.coords(shape_item, px, py, event.x, event.y)

    def stop_location(event):
        global px, py, shape_item

        if shape_item is not None:
            prev_draw.append([shape_item])

        shape_item = None
        px = py = None

    canvas.config(cursor="cross")
    canvas.bind("<Button-1>", start_point)
    canvas.bind("<B1-Motion>", draw_line)
    canvas.bind("<ButtonRelease-1>", stop_location)


# --------------------------------------------------------------- Rombus
def rombus():
    global px, py, shape_item, lines
    reset_bindings()

    def start_point(event):
        global px, py, shape_item, lines

        clear_redo()

        px, py = event.x, event.y

        shape_item = canvas.create_rectangle(
            px, py, px, py,
            fill="",
            width=width,
            outline=""
        )

        lines = [
            canvas.create_line(px, py, px, py, fill=draw_color, width=width),
            canvas.create_line(px, py, px, py, fill=draw_color, width=width),
            canvas.create_line(px, py, px, py, fill=draw_color, width=width),
            canvas.create_line(px, py, px, py, fill=draw_color, width=width)
        ]

    def draw_rombus(event):
        x, y = event.x, event.y

        canvas.coords(shape_item, px, py, x, y)

        canvas.coords(lines[0], (x + px) / 2, py, px, (py + y) / 2)
        canvas.coords(lines[1], (x + px) / 2, y, px, (py + y) / 2)
        canvas.coords(lines[2], (x + px) / 2, y, x, (py + y) / 2)
        canvas.coords(lines[3], (x + px) / 2, py, x, (py + y) / 2)

    def stop_location(event):
        global px, py, shape_item, lines

        if shape_item is not None:
            prev_draw.append([shape_item] + lines.copy())

        px = py = shape_item = None
        lines.clear()

    canvas.config(cursor="cross")
    canvas.bind("<Button-1>", start_point)
    canvas.bind("<B1-Motion>", draw_rombus)
    canvas.bind("<ButtonRelease-1>", stop_location)


# ---------------------------------------------------------- Curved line
time = 0
prev1x = None
prev1y = None

def curved_Line():
    global px, py, shape_item, time, prev1x, prev1y
    reset_bindings()
    time = 0

    def start_point(event):
        global px, py, shape_item, time, prev1x, prev1y

        if time == 0:
            clear_redo()
            px = event.x
            py = event.y
            prev1x = px
            prev1y = py
            shape_item = canvas.create_line(
                px, py, px, py, px, py,
                fill=draw_color,
                width=width,
                smooth=True
            )

    def curve_moving(event):
        global time, prev1x, prev1y

        if shape_item is None:
            return

        if time == 0:
            prev1x = event.x
            prev1y = event.y
            canvas.coords(shape_item, px, py, (px + event.x) / 2, (py + event.y) / 2, event.x, event.y)
        elif time == 1:
            canvas.coords(shape_item, px, py, event.x, event.y, prev1x, prev1y)

    def stop_curve(event):
        global px, py, shape_item, time, prev1x, prev1y

        if time == 0:
            time = 1
        elif time == 1:
            if shape_item is not None:
                prev_draw.append([shape_item])

            px = py = shape_item = None
            prev1x = prev1y = None
            time = 0

    canvas.config(cursor="cross")
    canvas.bind("<Button-1>", start_point)
    canvas.bind("<B1-Motion>", curve_moving)
    canvas.bind("<ButtonRelease-1>", stop_curve)


# ------------------------------------------------------------------ Text
def text_place():
    reset_bindings()
    text_value = text_entry.get()
    if not text_value:
        return

    def create(event):
        clear_redo()
        text_item = canvas.create_text(
            event.x, event.y,
            text=text_value,
            fill=draw_color,
            font=("Arial", int(width) + 8, "bold")
        )
        prev_draw.append([text_item])

    canvas.config(cursor="xterm")
    canvas.bind("<Button-1>", create)


# ------------------------------------------------------------------ Save
def save_image():
    reset_selection()
    path = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")]
    )
    if path:
        canvas.postscript(file='temp.ps', colormode="color")
        with Image.open('temp.ps') as img:
            img.convert("RGB").save(path)
        if os.path.exists('temp.ps'):
            os.remove('temp.ps')


Button_save = Button(control_frame, text="Save", command=save_image)
Button_save.grid(row=0, column=0, padx=20, pady=20)


# --------------------------------------------------------- Select & Move
def select():
    global coords1x, coords1y, coords2x, coords2y, selectedarea, items, is_moving
    reset_bindings()

    def dragingstart(event1):
        global coords1x, coords1y, coords2x, coords2y, selectedarea, last_x, last_y, is_moving

        # If clicking inside an existing selection box, start moving
        if selectedarea is not None:
            box = canvas.coords(selectedarea)
            if box and box[0] <= event1.x <= box[2] and box[1] <= event1.y <= box[3]:
                is_moving = True
                last_x, last_y = event1.x, event1.y
                canvas.config(cursor="fleur")
                return

        # Otherwise clear previous selection and draw a new box
        reset_selection()
        canvas.config(cursor="cross")
        selectedarea = canvas.create_rectangle(
            event1.x, event1.y, event1.x, event1.y,
            dash=(1, 4), width=3, outline='black'
        )
        coords1x = event1.x
        coords1y = event1.y

    def dragingcontinue(event):
        global coords1x, coords1y, coords2x, coords2y, last_x, last_y

        if is_moving:
            dx = event.x - last_x
            dy = event.y - last_y
            for item in items:
                canvas.move(item, dx, dy)
            if selectedarea is not None:
                canvas.move(selectedarea, dx, dy)
            last_x, last_y = event.x, event.y
        elif selectedarea is not None:
            canvas.coords(selectedarea, coords1x, coords1y, event.x, event.y)
            coords2x = event.x
            coords2y = event.y

    def dragingrelease(event):
        global coords1x, coords1y, coords2x, coords2y, items, selectedarea, is_moving

        if is_moving:
            is_moving = False
            canvas.config(cursor="arrow")
            return

        if coords1x is not None and coords2x is not None:
            x1, x2 = min(coords1x, coords2x), max(coords1x, coords2x)
            y1, y2 = min(coords1y, coords2y), max(coords1y, coords2y)

            canvas.coords(selectedarea, x1, y1, x2, y2)

            raw_items = canvas.find_overlapping(x1, y1, x2, y2)
            items = [item for item in raw_items if item != selectedarea]
            if not items:
                reset_selection()

    canvas.config(cursor="arrow")
    canvas.bind("<Button-1>", dragingstart)
    canvas.bind("<B1-Motion>", dragingcontinue)
    canvas.bind("<ButtonRelease-1>", dragingrelease)


# --------------------------------------------------------------- Toolbar

tool_frame = Frame(
    frame1,
    bg="white",
    borderwidth=3,
    relief=SOLID
)
tool_frame.grid(row=0, column=0, padx=20, pady=20)

shape_frame = Frame(
    frame1,
    bg="white",
    borderwidth=3,
    relief=SOLID
)
shape_frame.grid(row=0, column=1, padx=20, pady=20)


# Tool buttons
pencil_button = Button(
    tool_frame,
    image=pencilimage,
    command=pencil,
    bg="white"
)
pencil_button.grid(row=0, column=0)

eraser_button = Button(
    tool_frame,
    image=erasor_image,
    command=eraser,
    bg="white"
)
eraser_button.grid(row=1, column=0)

color_button = Button(
    tool_frame,
    image=color_image,
    command=colorchose
)
color_button.grid(row=0, column=2)

bucket_button = Button(
    tool_frame,
    image=bucket_image
)
bucket_button.grid(row=1, column=2)


# Shape buttons
rectangle_button = Button(
    shape_frame,
    image=square_image,
    command=rectangle_shape
)
rectangle_button.grid(row=0, column=0)

triangle_button = Button(
    shape_frame,
    image=trinage_image,
    command=triangle
)
triangle_button.grid(row=1, column=0)

circle_button = Button(
    shape_frame,
    image=circle_image,
    command=circle
)
circle_button.grid(row=0, column=1)

cuboid_button = Button(
    shape_frame,
    image=cuboid_image,
    command=cuboid
)
cuboid_button.grid(row=1, column=1)

line_button = Button(
    shape_frame,
    image=line_image,
    command=line_draw
)
line_button.grid(row=0, column=2)

rombus_button = Button(
    shape_frame,
    image=rombus_image,
    command=rombus
)
rombus_button.grid(row=1, column=2)


# Width slider
var = DoubleVar(value=2)
s = Scale(
    frame1,
    orient=HORIZONTAL,
    from_=1,
    to=20,
    label="Width",
    bg="white",
    variable=var,
    command=width_of_tool
)
s.grid(row=0, column=3, padx=20, pady=20)


curved_line_button = Button(shape_frame, image=Curve_line, command=curved_Line)
curved_line_button.grid(row=0, column=4)
Put_button = Button(text_frame, text="Text-It", command=text_place)
Put_button.grid(row=0, column=2)
selectbutton = Button(control_frame, text='select', command=select)
selectbutton.grid(row=0, column=2)

# ---------------------------------------------------- Keyboard shortcuts

root.bind("<Control-z>", undofunction)
root.bind("<Control-r>", redofunction)
root.resizable(width=True, height=True)
root.mainloop()