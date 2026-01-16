import numpy as np
from OpenGL.GL import *
from OpenGL.GLUT import glutBitmapCharacter, GLUT_BITMAP_HELVETICA_18

# Additional key constants
from pygame import K_BACKSPACE, K_RETURN

# These are set from main.py after window creation
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 600

# Velocity scale: pixels per frame (DT removed to allow direct velocity control)
VELOCITY_SCALE = 0.1


# -------------------- Text / UI helpers --------------------
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glWindowPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))


def draw_button(x, y, w, h, label, color=(0.2, 0.2, 0.2)):
    glColor3f(*color)
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()
    draw_text(x + 10, y + 10, label)


def inside_rect(mx, my, x, y, w, h):
    return (x <= mx <= x + w) and (y <= my <= y + h)


def mouse_to_gl_coords(pos):
    mx, my = pos
    return mx, WINDOW_HEIGHT - my


# -------------------- Drawing primitives --------------------
def draw_circle(x, y, r, color):
    glColor3f(*color)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(x, y)
    for a in range(0, 361, 10):
        glVertex2f(
            x + np.cos(np.radians(a)) * r,
            y + np.sin(np.radians(a)) * r
        )
    glEnd()


# -------------------- Collision logic (UNCHANGED) --------------------
class Ball:
    def __init__(self, x, v, m, r, color):
        self.x = float(x)
        self.v = float(v)
        self.m = float(m)
        self.r = float(r)
        self.color = color


def elastic_collision(b1, b2):
    u1, u2 = b1.v, b2.v
    m1, m2 = b1.m, b2.m
    b1.v = (u1 * (m1 - m2) + 2 * m2 * u2) / (m1 + m2)
    b2.v = (u2 * (m2 - m1) + 2 * m1 * u1) / (m1 + m2)


def collision_init():
    b1 = Ball(200, 40, 0.5, 35, (0.2, 0.8, 1.0))
    b2 = Ball(800, -20, 1.5, 35, (1.0, 0.2, 0.8))

    init = {
        "x1": 200.0, "x2": 800.0,
        "v1": 40.0, "v2": -20.0,
        "m1": 0.5, "m2": 1.5
    }
    state = {
        "b1": b1,
        "b2": b2,
        "init": init,
        "paused": False,
        "t": 0.0,
        "edit_mode": False,
        "selected_field": None,
        "input_text": ""
    }
    return state


def collision_reset_pause(state):
    state["b1"].x = state["init"]["x1"]
    state["b2"].x = state["init"]["x2"]
    state["b1"].v = 0.0
    state["b2"].v = 0.0
    state["b1"].m = state["init"]["m1"]
    state["b2"].m = state["init"]["m2"]
    state["t"] = 0.0
    state["paused"] = True


def collision_replay(state):
    state["b1"].x = state["init"]["x1"]
    state["b2"].x = state["init"]["x2"]
    state["b1"].v = state["init"]["v1"]
    state["b2"].v = state["init"]["v2"]
    state["b1"].m = state["init"]["m1"]
    state["b2"].m = state["init"]["m2"]
    state["t"] = 0.0
    state["paused"] = False


def collision_update(state):
    if state["paused"]:
        return

    b1, b2 = state["b1"], state["b2"]

    b1.x += b1.v * VELOCITY_SCALE
    b2.x += b2.v * VELOCITY_SCALE
    state["t"] += VELOCITY_SCALE

    if abs(b1.x - b2.x) <= (b1.r + b2.r) and (b1.v - b2.v) > 0:
        elastic_collision(b1, b2)
        mid = 0.5 * (b1.x + b2.x)
        sep = (b1.r + b2.r)
        b1.x = mid - sep / 2.0
        b2.x = mid + sep / 2.0


def draw_top_buttons():
    draw_button(20, WINDOW_HEIGHT - 50, 80, 30, "Back",  color=(0.3, 0.3, 0.3))
    draw_button(WINDOW_WIDTH - 200, WINDOW_HEIGHT - 50, 80, 30, "Play", color=(0.3, 0.3, 0.3))
    draw_button(WINDOW_WIDTH - 100, WINDOW_HEIGHT - 50, 80, 30, "Reset",  color=(0.3, 0.3, 0.3))
    draw_button(WINDOW_WIDTH - 280, WINDOW_HEIGHT - 50, 70, 30, "Edit", color=(0.5, 0.3, 0.0))


def collision_handle_click(pos, state):
    mx, my = mouse_to_gl_coords(pos)

    if inside_rect(mx, my, 20, WINDOW_HEIGHT - 50, 80, 30):
        return "back"
    if inside_rect(mx, my, WINDOW_WIDTH - 200, WINDOW_HEIGHT - 50, 80, 30):
        collision_replay(state)
        return "handled"
    if inside_rect(mx, my, WINDOW_WIDTH - 100, WINDOW_HEIGHT - 50, 80, 30):
        collision_reset_pause(state)
        return "handled"
    if inside_rect(mx, my, WINDOW_WIDTH - 280, WINDOW_HEIGHT - 50, 70, 30):
        state["edit_mode"] = not state["edit_mode"]
        state["paused"] = True
        state["selected_field"] = None
        state["input_text"] = ""
        return "handled"

    if state["edit_mode"]:
        panel_x, panel_y = 50, WINDOW_HEIGHT - 320

        if inside_rect(mx, my, panel_x + 200, panel_y + 220, 120, 30):
            state["selected_field"] = "v1"
            return "handled"
        if inside_rect(mx, my, panel_x + 200, panel_y + 170, 120, 30):
            state["selected_field"] = "m1"
            return "handled"
        if inside_rect(mx, my, panel_x + 620, panel_y + 220, 120, 30):
            state["selected_field"] = "v2"
            return "handled"
        if inside_rect(mx, my, panel_x + 620, panel_y + 170, 120, 30):
            state["selected_field"] = "m2"
            return "handled"

        if inside_rect(mx, my, panel_x + 150, panel_y + 20, 120, 35):
            try:
                state["init"]["v1"] = float(state["init"].get("v1_text", state["init"]["v1"]))
                state["init"]["v2"] = float(state["init"].get("v2_text", state["init"]["v2"]))
                state["init"]["m1"] = float(state["init"].get("m1_text", state["init"]["m1"]))
                state["init"]["m2"] = float(state["init"].get("m2_text", state["init"]["m2"]))
                state["b1"].v = state["init"]["v1"]
                state["b2"].v = state["init"]["v2"]
                state["b1"].m = state["init"]["m1"]
                state["b2"].m = state["init"]["m2"]
                state["edit_mode"] = False
                state["selected_field"] = None
            except ValueError:
                pass
            return "handled"

        if inside_rect(mx, my, panel_x + 430, panel_y + 20, 120, 35):
            state["edit_mode"] = False
            state["selected_field"] = None
            return "handled"

    return "handled"


def draw_collision_screen(state):
    glClear(GL_COLOR_BUFFER_BIT)

    draw_circle(state["b1"].x, 250, state["b1"].r, state["b1"].color)
    draw_circle(state["b2"].x, 250, state["b2"].r, state["b2"].color)

    draw_top_buttons()
    draw_text(20, 20, "Elastic Collision (1D)")

    status = "Paused" if state["paused"] else "Running"
    draw_text(20, 45, f"Status: {status}")
    draw_text(
        20, 70,
        f"V1: {state['b1'].v:.2f}   V2: {state['b2'].v:.2f}   M1: {state['b1'].m:.2f}   M2: {state['b2'].m:.2f}"
    )

    if state["edit_mode"]:
        draw_edit_panel(state)


def draw_edit_panel(state):
    # NOTE: kept as you provided (including no blending enable)
    glColor4f(0, 0, 0, 0.7)
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(WINDOW_WIDTH, 0)
    glVertex2f(WINDOW_WIDTH, WINDOW_HEIGHT)
    glVertex2f(0, WINDOW_HEIGHT)
    glEnd()

    panel_x, panel_y = 50, WINDOW_HEIGHT - 320
    panel_w, panel_h = 900, 300

    glColor3f(0.15, 0.15, 0.15)
    glBegin(GL_QUADS)
    glVertex2f(panel_x, panel_y)
    glVertex2f(panel_x + panel_w, panel_y)
    glVertex2f(panel_x + panel_w, panel_y + panel_h)
    glVertex2f(panel_x, panel_y + panel_h)
    glEnd()

    glColor3f(0.5, 0.5, 0.5)
    glBegin(GL_LINE_LOOP)
    glVertex2f(panel_x, panel_y)
    glVertex2f(panel_x + panel_w, panel_y)
    glVertex2f(panel_x + panel_w, panel_y + panel_h)
    glVertex2f(panel_x, panel_y + panel_h)
    glEnd()

    draw_text(panel_x + 20, panel_y + panel_h - 35, "Edit Collision Parameters")

    draw_text(panel_x + 20, panel_y + panel_h - 75, "Object 1 Velocity:")
    draw_input_field(panel_x + 200, panel_y + panel_h - 80, 120, 30, "v1", state)

    draw_text(panel_x + 20, panel_y + panel_h - 125, "Object 1 Mass:")
    draw_input_field(panel_x + 200, panel_y + panel_h - 130, 120, 30, "m1", state)

    draw_text(panel_x + 420, panel_y + panel_h - 75, "Object 2 Velocity:")
    draw_input_field(panel_x + 620, panel_y + panel_h - 80, 120, 30, "v2", state)

    draw_text(panel_x + 420, panel_y + panel_h - 125, "Object 2 Mass:")
    draw_input_field(panel_x + 620, panel_y + panel_h - 130, 120, 30, "m2", state)

    draw_button(panel_x + 150, panel_y + 20, 120, 35, "Apply", color=(0.2, 0.6, 0.2))
    draw_button(panel_x + 430, panel_y + 20, 120, 35, "Close", color=(0.6, 0.2, 0.2))


def draw_input_field(x, y, w, h, field_name, state):
    is_selected = state["selected_field"] == field_name
    color = (0.4, 0.4, 0.4) if is_selected else (0.25, 0.25, 0.25)

    glColor3f(*color)
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()

    glColor3f(0.7, 0.7, 0.7)
    glBegin(GL_LINE_LOOP)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()

    display_val = state["init"].get(f"{field_name}_text", str(state["init"][field_name]))
    draw_text(x + 5, y + 8, display_val[:15])


def handle_keydown(event, state):
    if not state["edit_mode"]:
        return
    field = state["selected_field"]
    if not field:
        return

    if event.key == K_BACKSPACE:
        text_key = f"{field}_text"
        state["init"][text_key] = state["init"].get(text_key, "")[:-1]

    elif event.key == K_RETURN:
        try:
            text_key = f"{field}_text"
            val = float(state["init"].get(text_key, state["init"][field]))
            state["init"][field] = val
            state["init"].pop(text_key, None)
            fields = ["v1", "v2", "m1", "m2"]
            idx = fields.index(field)
            state["selected_field"] = fields[(idx + 1) % len(fields)]
        except ValueError:
            pass

    elif event.unicode and event.unicode.isprintable():
        text_key = f"{field}_text"
        state["init"][text_key] = state["init"].get(text_key, "") + event.unicode
