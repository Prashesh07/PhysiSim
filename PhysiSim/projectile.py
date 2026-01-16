import numpy as np
from OpenGL.GL import *
from OpenGL.GLUT import glutBitmapCharacter, GLUT_BITMAP_HELVETICA_18
from pygame import K_BACKSPACE, K_RETURN


# Set from main.py
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 600
FPS = 60


# Projectile physics
G = 9.81
PROJ_DT = 1.0 / 60.0  # will be overwritten by FPS in init


# -------- UI helpers --------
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


def draw_circle(x, y, r, color, segments=36):
    """Optimized circle with configurable segments."""
    glColor3f(*color)
    glBegin(GL_TRIANGLE_FAN)
    glVertex2f(x, y)
    angle_step = 2 * np.pi / segments
    for i in range(segments + 1):
        angle = i * angle_step
        glVertex2f(x + np.cos(angle) * r, y + np.sin(angle) * r)
    glEnd()


def draw_trace_dotted(trace_points, color=(0.2, 0.6, 1.0)):
    """Draw dotted polyline trail."""
    if len(trace_points) < 2:
        return

    glColor3f(*color)
    glLineWidth(2.0)
    glEnable(GL_LINE_STIPPLE)
    glLineStipple(1, 0x0F0F)  # dotted pattern
    
    glBegin(GL_LINE_STRIP)
    for x, y in trace_points:
        glVertex2f(x, y)
    glEnd()
    
    glDisable(GL_LINE_STIPPLE)
    glLineWidth(1.0)


# -------- Enhanced Cannon Drawing --------
def draw_enhanced_cannon(x0, y0, angle_deg):
    """Draw a realistic cannon with wheels, body, and barrel."""
    
    # Cannon base platform
    glColor3f(0.25, 0.2, 0.15)
    glBegin(GL_QUADS)
    glVertex2f(x0 - 55, y0 - 25)
    glVertex2f(x0 + 55, y0 - 25)
    glVertex2f(x0 + 55, y0 - 20)
    glVertex2f(x0 - 55, y0 - 20)
    glEnd()
    
    # Wheels
    wheel_y = y0 - 35
    # Left wheel
    draw_circle(x0 - 30, wheel_y, 15, (0.15, 0.15, 0.15))
    draw_circle(x0 - 30, wheel_y, 8, (0.3, 0.3, 0.3))
    # Spokes
    glColor3f(0.4, 0.4, 0.4)
    glLineWidth(2.0)
    for spoke_angle in [0, 45, 90, 135]:
        rad = np.radians(spoke_angle)
        glBegin(GL_LINES)
        glVertex2f(x0 - 30, wheel_y)
        glVertex2f(x0 - 30 + 12 * np.cos(rad), wheel_y + 12 * np.sin(rad))
        glEnd()
    
    # Right wheel
    draw_circle(x0 + 30, wheel_y, 15, (0.15, 0.15, 0.15))
    draw_circle(x0 + 30, wheel_y, 8, (0.3, 0.3, 0.3))
    # Spokes
    for spoke_angle in [0, 45, 90, 135]:
        rad = np.radians(spoke_angle)
        glBegin(GL_LINES)
        glVertex2f(x0 + 30, wheel_y)
        glVertex2f(x0 + 30 + 12 * np.cos(rad), wheel_y + 12 * np.sin(rad))
        glEnd()
    glLineWidth(1.0)
    
    # Cannon body (trapezoid shape)
    glColor3f(0.35, 0.35, 0.35)
    glBegin(GL_POLYGON)
    glVertex2f(x0 - 45, y0 - 20)
    glVertex2f(x0 + 45, y0 - 20)
    glVertex2f(x0 + 35, y0 + 15)
    glVertex2f(x0 - 35, y0 + 15)
    glEnd()
    
    # Cannon body outline
    glColor3f(0.5, 0.5, 0.5)
    glLineWidth(2.0)
    glBegin(GL_LINE_LOOP)
    glVertex2f(x0 - 45, y0 - 20)
    glVertex2f(x0 + 45, y0 - 20)
    glVertex2f(x0 + 35, y0 + 15)
    glVertex2f(x0 - 35, y0 + 15)
    glEnd()
    glLineWidth(1.0)
    
    # Pivot point/axle
    draw_circle(x0, y0 + 5, 8, (0.2, 0.2, 0.2))
    draw_circle(x0, y0 + 5, 5, (0.4, 0.4, 0.4))
    
    # Cannon barrel
    theta = np.radians(angle_deg)
    barrel_length = 95.0
    barrel_width = 14.0
    
    # Barrel start point (from pivot)
    bx1, by1 = x0, y0 + 5
    bx2, by2 = bx1 + barrel_length * np.cos(theta), by1 + barrel_length * np.sin(theta)
    
    # Calculate perpendicular offset for barrel width
    perp_x = -barrel_width/2 * np.sin(theta)
    perp_y = barrel_width/2 * np.cos(theta)
    
    # Draw barrel as a thick rectangle
    glColor3f(0.25, 0.55, 0.65)
    glBegin(GL_QUADS)
    glVertex2f(bx1 + perp_x, by1 + perp_y)
    glVertex2f(bx1 - perp_x, by1 - perp_y)
    glVertex2f(bx2 - perp_x, by2 - perp_y)
    glVertex2f(bx2 + perp_x, by2 + perp_y)
    glEnd()
    
    # Barrel outline
    glColor3f(0.4, 0.7, 0.85)
    glLineWidth(2.5)
    glBegin(GL_LINE_LOOP)
    glVertex2f(bx1 + perp_x, by1 + perp_y)
    glVertex2f(bx1 - perp_x, by1 - perp_y)
    glVertex2f(bx2 - perp_x, by2 - perp_y)
    glVertex2f(bx2 + perp_x, by2 + perp_y)
    glEnd()
    glLineWidth(1.0)
    
    # Barrel rings (decorative)
    for dist in [0.3, 0.6, 0.85]:
        ring_x = bx1 + barrel_length * dist * np.cos(theta)
        ring_y = by1 + barrel_length * dist * np.sin(theta)
        
        glColor3f(0.15, 0.45, 0.55)
        glLineWidth(3.0)
        glBegin(GL_LINES)
        glVertex2f(ring_x + perp_x, ring_y + perp_y)
        glVertex2f(ring_x - perp_x, ring_y - perp_y)
        glEnd()
        glLineWidth(1.0)
    
    # Muzzle (end of barrel)
    draw_circle(bx2, by2, barrel_width/2 + 1, (0.15, 0.45, 0.55))
    draw_circle(bx2, by2, barrel_width/2 - 2, (0.1, 0.1, 0.1))


# -------- Projectile simulation --------
def projectile_init():
    global PROJ_DT
    PROJ_DT = 1.0 / float(FPS)

    x0, y0 = 120.0, 140.0
    init = {
        "v0": 80.0,
        "angle": 45.0,
        "x0": x0,
        "y0": y0
    }
    st = {
        "init": init,
        "paused": True,
        "edit_mode": False,
        "selected_field": None,
        "t": 0.0,
        "x": x0,
        "y": y0,
        "vx": 0.0,
        "vy": 0.0,
        "landed": False,
        "range": 0.0,
        "trace": []
    }
    projectile_apply_params(st)
    return st


def projectile_apply_params(st):
    """Apply initial parameters and reset state."""
    v0 = float(st["init"]["v0"])
    ang = float(st["init"]["angle"])
    theta = np.radians(ang)

    st["x"] = st["init"]["x0"]
    st["y"] = st["init"]["y0"]
    st["t"] = 0.0
    st["landed"] = False
    st["range"] = 0.0
    st["trace"] = [(st["x"], st["y"])]

    st["vx"] = v0 * np.cos(theta)
    st["vy"] = v0 * np.sin(theta)


def projectile_reset(st):
    st["paused"] = True
    projectile_apply_params(st)


def projectile_replay(st):
    st["paused"] = False
    projectile_apply_params(st)


def projectile_update(st):
    """Update projectile physics."""
    if st["paused"] or st["edit_mode"] or st["landed"]:
        return

    st["t"] += PROJ_DT
    st["vy"] -= G * PROJ_DT

    # Visual scaling
    scale = 2.5
    st["x"] += st["vx"] * PROJ_DT * scale
    st["y"] += st["vy"] * PROJ_DT * scale

    # Store trace point (limit to prevent memory issues)
    st["trace"].append((st["x"], st["y"]))
    if len(st["trace"]) > 2500:
        st["trace"] = st["trace"][-2500:]

    # Check landing
    if st["y"] <= st["init"]["y0"]:
        st["y"] = st["init"]["y0"]
        st["landed"] = True
        st["range"] = (st["x"] - st["init"]["x0"]) / scale
        st["trace"].append((st["x"], st["y"]))


# -------- Input field drawing --------
def draw_proj_input(x, y, w, h, name, st):
    """Draw input field with selection highlight."""
    sel = (st["selected_field"] == name)
    color = (0.35, 0.35, 0.35) if sel else (0.25, 0.25, 0.25)

    glColor3f(*color)
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()

    glColor3f(0.8, 0.8, 0.8)
    glBegin(GL_LINE_LOOP)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()

    text_key = f"{name}_text"
    display_val = st["init"].get(text_key, str(st["init"][name]))
    draw_text(x + 8, y + 10, display_val[:14])


def draw_projectile_edit_panel(st):
    """Draw parameter editing panel."""
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    # Dark overlay
    glColor4f(0, 0, 0, 0.6)
    glBegin(GL_QUADS)
    glVertex2f(0, 0)
    glVertex2f(WINDOW_WIDTH, 0)
    glVertex2f(WINDOW_WIDTH, WINDOW_HEIGHT)
    glVertex2f(0, WINDOW_HEIGHT)
    glEnd()

    # Panel background
    panel_x, panel_y = 80, 160
    panel_w, panel_h = 840, 280

    glColor3f(0.15, 0.15, 0.15)
    glBegin(GL_QUADS)
    glVertex2f(panel_x, panel_y)
    glVertex2f(panel_x + panel_w, panel_y)
    glVertex2f(panel_x + panel_w, panel_y + panel_h)
    glVertex2f(panel_x, panel_y + panel_h)
    glEnd()

    glColor3f(0.6, 0.6, 0.6)
    glBegin(GL_LINE_LOOP)
    glVertex2f(panel_x, panel_y)
    glVertex2f(panel_x + panel_w, panel_y)
    glVertex2f(panel_x + panel_w, panel_y + panel_h)
    glVertex2f(panel_x, panel_y + panel_h)
    glEnd()

    draw_text(panel_x + 20, panel_y + panel_h - 35, "Edit Projectile Parameters")
    draw_text(panel_x + 20, panel_y + panel_h - 90, "Initial Speed (V0):")
    draw_proj_input(panel_x + 220, panel_y + panel_h - 100, 160, 34, "v0", st)

    draw_text(panel_x + 20, panel_y + panel_h - 140, "Angle (deg):")
    draw_proj_input(panel_x + 220, panel_y + panel_h - 150, 160, 34, "angle", st)

    draw_button(panel_x + 520, panel_y + 40, 140, 40, "Apply", color=(0.2, 0.6, 0.2))
    draw_button(panel_x + 680, panel_y + 40, 140, 40, "Close", color=(0.6, 0.2, 0.2))

    glDisable(GL_BLEND)


# -------- Main screen rendering --------
def draw_projectile_screen(st):
    """Render the complete projectile screen."""
    glClear(GL_COLOR_BUFFER_BIT)

    # Top buttons
    draw_button(20, WINDOW_HEIGHT - 50, 80, 30, "Back", color=(0.3, 0.3, 0.3))
    draw_button(WINDOW_WIDTH - 200, WINDOW_HEIGHT - 50, 80, 30, "Play", color=(0.3, 0.3, 0.3))
    draw_button(WINDOW_WIDTH - 100, WINDOW_HEIGHT - 50, 80, 30, "Reset", color=(0.3, 0.3, 0.3))
    draw_button(WINDOW_WIDTH - 280, WINDOW_HEIGHT - 50, 70, 30, "Edit", color=(0.5, 0.3, 0.0))

    # Ground line
    glColor3f(0.4, 0.4, 0.4)
    glBegin(GL_LINES)
    glVertex2f(0, st["init"]["y0"])
    glVertex2f(WINDOW_WIDTH, st["init"]["y0"])
    glEnd()

    # Draw enhanced cannon
    draw_enhanced_cannon(st["init"]["x0"], st["init"]["y0"], st["init"]["angle"])

    # Trajectory trail
    draw_trace_dotted(st["trace"], color=(0.2, 0.6, 1.0))

    # Projectile ball
    draw_circle(st["x"], st["y"], 10, (1.0, 0.9, 0.2))

    # Info text
    draw_text(20, 20, "Projectile Motion")
    status = "Paused" if st["paused"] else "Running"
    draw_text(20, 45, f"Status: {status}")
    draw_text(20, 70, f"V0: {st['init']['v0']:.2f} m/s   Angle: {st['init']['angle']:.2f}°   Distance: {st['range']:.2f} m")

    # Edit panel overlay
    if st["edit_mode"]:
        draw_projectile_edit_panel(st)


# -------- Event handlers --------
def projectile_handle_click(pos, st):
    """Handle mouse clicks."""
    mx, my = mouse_to_gl_coords(pos)

    # Top buttons
    if inside_rect(mx, my, 20, WINDOW_HEIGHT - 50, 80, 30):
        return "back"
    if inside_rect(mx, my, WINDOW_WIDTH - 200, WINDOW_HEIGHT - 50, 80, 30):
        projectile_replay(st)
        return "handled"
    if inside_rect(mx, my, WINDOW_WIDTH - 100, WINDOW_HEIGHT - 50, 80, 30):
        projectile_reset(st)
        return "handled"
    if inside_rect(mx, my, WINDOW_WIDTH - 280, WINDOW_HEIGHT - 50, 70, 30):
        st["edit_mode"] = not st["edit_mode"]
        st["paused"] = True
        st["selected_field"] = None
        return "handled"

    if not st["edit_mode"]:
        return "handled"

    # Edit panel interactions
    panel_x, panel_y = 80, 160
    panel_w, panel_h = 840, 280

    if inside_rect(mx, my, panel_x + 220, panel_y + panel_h - 100, 160, 34):
        st["selected_field"] = "v0"
        return "handled"

    if inside_rect(mx, my, panel_x + 220, panel_y + panel_h - 150, 160, 34):
        st["selected_field"] = "angle"
        return "handled"

    if inside_rect(mx, my, panel_x + 520, panel_y + 40, 140, 40):
        try:
            st["init"]["v0"] = float(st["init"].get("v0_text", st["init"]["v0"]))
            st["init"]["angle"] = float(st["init"].get("angle_text", st["init"]["angle"]))
            st["init"].pop("v0_text", None)
            st["init"].pop("angle_text", None)
            projectile_apply_params(st)
            st["edit_mode"] = False
            st["selected_field"] = None
        except ValueError:
            pass
        return "handled"

    if inside_rect(mx, my, panel_x + 680, panel_y + 40, 140, 40):
        st["edit_mode"] = False
        st["selected_field"] = None
        return "handled"

    return "handled"


def handle_keydown(event, st):
    """Handle keyboard input for text fields."""
    if not st["edit_mode"]:
        return
    
    field = st["selected_field"]
    if not field:
        return

    text_key = f"{field}_text"

    if event.key == K_BACKSPACE:
        st["init"][text_key] = st["init"].get(text_key, "")[:-1]

    elif event.key == K_RETURN:
        try:
            val = float(st["init"].get(text_key, st["init"][field]))
            st["init"][field] = val
            st["init"].pop(text_key, None)

            # Tab to next field
            fields = ["v0", "angle"]
            idx = fields.index(field)
            st["selected_field"] = fields[(idx + 1) % len(fields)]
        except ValueError:
            pass

    elif event.unicode and event.unicode.isprintable():
        current = st["init"].get(text_key, "")
        st["init"][text_key] = current + event.unicode