import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import gluOrtho2D
from OpenGL.GLUT import glutInit

import collision
import projectile

# -------------------- Config --------------------
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 600
FPS = 60

# -------------------- Globals / UI State --------------------
screen_state = "home"   # "home", "collision", "projectile"
buttons = []            # list of (x,y,w,h,label) for current screen

collision_state = None
projectile_state = None


def mouse_to_gl_coords(pos):
    mx, my = pos
    return mx, WINDOW_HEIGHT - my


def inside_rect(mx, my, x, y, w, h):
    return (x <= mx <= x + w) and (y <= my <= y + h)


def draw_home_screen():
    glClear(GL_COLOR_BUFFER_BIT)

    title = "Physics Visualizer"
    title_x = WINDOW_WIDTH // 2 - (len(title) * 9) // 2
    collision.draw_text(title_x, WINDOW_HEIGHT // 2 + 120, title)

    buttons.clear()
    w, h = 220, 40
    start_y = WINDOW_HEIGHT // 2 + 30
    labels = ["Collision", "Projectile"]

    for i, label in enumerate(labels):
        x = WINDOW_WIDTH // 2 - w // 2
        y = start_y - i * 70
        buttons.append((x, y, w, h, label))
        collision.draw_button(x, y, w, h, label)

    pygame.display.flip()


def home_button_clicked(pos):
    mx, my = mouse_to_gl_coords(pos)
    for idx, (bx, by, bw, bh, _) in enumerate(buttons):
        if inside_rect(mx, my, bx, by, bw, bh):
            return idx
    return None


def main():
    global screen_state, collision_state, projectile_state

    pygame.init()
    glutInit()
    pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), DOUBLEBUF | OPENGL)
    pygame.display.set_caption("Physics Visualizer")

    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)
    glClearColor(0, 0, 0, 1)

    # Give modules access to shared window constants (no logic change)
    collision.WINDOW_WIDTH = WINDOW_WIDTH
    collision.WINDOW_HEIGHT = WINDOW_HEIGHT

    projectile.WINDOW_WIDTH = WINDOW_WIDTH
    projectile.WINDOW_HEIGHT = WINDOW_HEIGHT
    projectile.FPS = FPS

    clock = pygame.time.Clock()
    running = True

    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == QUIT:
                running = False

            # Route typing to the active module
            elif event.type == KEYDOWN:
                if screen_state == "collision" and collision_state:
                    collision.handle_keydown(event, collision_state)
                elif screen_state == "projectile" and projectile_state:
                    projectile.handle_keydown(event, projectile_state)

            elif event.type == MOUSEBUTTONDOWN and event.button == 1:
                pos = pygame.mouse.get_pos()

                if screen_state == "home":
                    idx = home_button_clicked(pos)
                    if idx == 0:
                        collision_state = collision.collision_init()
                        screen_state = "collision"
                    elif idx == 1:
                        projectile_state = projectile.projectile_init()
                        screen_state = "projectile"

                elif screen_state == "collision" and collision_state:
                    action = collision.collision_handle_click(pos, collision_state)
                    if action == "back":
                        screen_state = "home"

                elif screen_state == "projectile" and projectile_state:
                    action = projectile.projectile_handle_click(pos, projectile_state)
                    if action == "back":
                        screen_state = "home"

        # Render/update per screen
        if screen_state == "home":
            draw_home_screen()

        elif screen_state == "collision" and collision_state:
            collision.collision_update(collision_state)
            collision.draw_collision_screen(collision_state)
            pygame.display.flip()

        elif screen_state == "projectile" and projectile_state:
            projectile.projectile_update(projectile_state)
            projectile.draw_projectile_screen(projectile_state)
            pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
