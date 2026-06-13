import pygame

BACKGROUND = (30, 30, 30)
WHITE = (255, 255, 255)
GRAY = (180, 180, 180)
LIGHT_GRAY = (80, 80, 80)
GREEN = (120, 200, 120)
RED = (220, 100, 100)
BLUE = (120, 170, 255)
DARK_PANEL = (45, 45, 45)
BAR_BG = (70, 70, 70)
HEALTH_COLOR = (210, 80, 80)
ENERGY_COLOR = (220, 190, 80)
HUNGER_COLOR = (230, 140, 60)
MORALE_COLOR = (90, 150, 220)

screen = None
title_font = None
text_font = None
small_font = None


def init(surface):
    global screen, title_font, text_font, small_font
    screen = surface
    title_font = pygame.font.SysFont("Arial", 48, bold=True)
    text_font = pygame.font.SysFont("Arial", 26)
    small_font = pygame.font.SysFont("Arial", 22)


def draw_text_wrapped(text, font, color, x, y, max_width, line_spacing=32):
    words = text.split(" ")
    line = ""

    for word in words:
        test_line = line + word + " "
        if font.size(test_line)[0] <= max_width:
            line = test_line
        else:
            screen.blit(font.render(line, True, color), (x, y))
            y += line_spacing
            line = word + " "

    if line:
        screen.blit(font.render(line, True, color), (x, y))


def draw_icon(icon, x, y, color):
    cx = x + 10
    cy = y + 10

    if icon == "health":
        pygame.draw.polygon(screen, color, [(cx, cy - 9), (cx + 9, cy), (cx, cy + 9), (cx - 9, cy)])

    elif icon == "energy":
        pygame.draw.polygon(screen, color, [
            (cx + 2, cy - 10),
            (cx - 5, cy + 1),
            (cx + 1, cy + 1),
            (cx - 2, cy + 10),
            (cx + 5, cy - 1),
            (cx - 1, cy - 1)
        ])

    elif icon == "hunger":
        pygame.draw.circle(screen, color, (cx, cy), 9)
        pygame.draw.circle(screen, DARK_PANEL, (cx, cy), 5)

    elif icon == "morale":
        pygame.draw.circle(screen, color, (cx, cy), 9, 2)
        pygame.draw.circle(screen, color, (cx - 3, cy - 2), 2)
        pygame.draw.circle(screen, color, (cx + 3, cy - 2), 2)
        pygame.draw.circle(screen, color, (cx - 3, cy + 3), 2)
        pygame.draw.circle(screen, color, (cx, cy + 4), 2)
        pygame.draw.circle(screen, color, (cx + 3, cy + 3), 2)


def draw_item_icon(item_name, x, y):
    cx = x + 9
    cy = y + 9

    if item_name == "Flashlight":
        pygame.draw.rect(screen, (220, 200, 80), (cx - 3, cy - 8, 6, 12))
        pygame.draw.polygon(screen, (220, 200, 80), [(cx - 6, cy + 4), (cx + 6, cy + 4), (cx + 4, cy + 10), (cx - 4, cy + 10)])

    elif item_name == "Bandages":
        pygame.draw.rect(screen, WHITE, (cx - 8, cy - 3, 16, 6))
        pygame.draw.rect(screen, WHITE, (cx - 3, cy - 8, 6, 16))

    elif item_name == "Food Rations":
        pygame.draw.circle(screen, (120, 200, 120), (cx, cy), 8)
        pygame.draw.circle(screen, (80, 150, 80), (cx, cy), 4)

    elif item_name == "Emergency Radio":
        pygame.draw.rect(screen, (120, 170, 255), (cx - 7, cy - 4, 14, 10))
        pygame.draw.circle(screen, (120, 170, 255), (cx + 4, cy - 7), 2)

    elif item_name == "Wood":
        pygame.draw.rect(screen, (160, 100, 50), (cx - 8, cy - 4, 16, 8), border_radius=2)

    elif item_name == "Radio Parts":
        pygame.draw.rect(screen, GRAY, (cx - 7, cy - 6, 14, 12))
        pygame.draw.circle(screen, BACKGROUND, (cx - 3, cy), 2)
        pygame.draw.circle(screen, BACKGROUND, (cx + 3, cy), 2)

    elif item_name == "Clean Water":
        pygame.draw.polygon(screen, (80, 180, 220), [(cx, cy - 9), (cx + 7, cy + 4), (cx - 7, cy + 4)])

    elif item_name == "Old Rope":
        pygame.draw.arc(screen, (180, 140, 80), (cx - 7, cy - 7, 14, 14), 0, 3.14, 3)
        pygame.draw.arc(screen, (180, 140, 80), (cx - 4, cy - 3, 10, 10), 3.14, 6.28, 3)

    elif item_name == "Map Fragment":
        pygame.draw.rect(screen, (220, 190, 130), (cx - 7, cy - 8, 14, 16))
        pygame.draw.line(screen, (160, 130, 80), (cx - 4, cy - 3), (cx + 4, cy - 3), 1)
        pygame.draw.line(screen, (160, 130, 80), (cx - 4, cy + 2), (cx + 4, cy + 2), 1)

    elif item_name == "Research Notes":
        pygame.draw.rect(screen, WHITE, (cx - 6, cy - 8, 12, 16))
        pygame.draw.line(screen, BACKGROUND, (cx - 3, cy - 4), (cx + 3, cy - 4), 1)
        pygame.draw.line(screen, BACKGROUND, (cx - 3, cy), (cx + 3, cy), 1)
        pygame.draw.line(screen, BACKGROUND, (cx - 3, cy + 4), (cx + 3, cy + 4), 1)

    elif item_name == "Signal Data":
        pygame.draw.arc(screen, (90, 150, 220), (cx - 8, cy - 8, 16, 16), 0.5, 2.6, 2)
        pygame.draw.arc(screen, (90, 150, 220), (cx - 5, cy - 5, 10, 10), 0.5, 2.6, 2)
        pygame.draw.circle(screen, (90, 150, 220), (cx, cy + 3), 2)

    else:
        pygame.draw.rect(screen, GRAY, (cx - 6, cy - 6, 12, 12))


def draw_stat_bar(label, value, max_value, x, y, color, icon):
    draw_icon(icon, x, y, color)

    label_text = small_font.render(f"{label}: {value}/{max_value}", True, WHITE)
    screen.blit(label_text, (x + 28, y))

    bar_x = x
    bar_y = y + 28
    bar_width = 260
    bar_height = 18

    pygame.draw.rect(screen, BAR_BG, (bar_x, bar_y, bar_width, bar_height), border_radius=5)

    fill_width = int((value / max_value) * bar_width)
    pygame.draw.rect(screen, color, (bar_x, bar_y, fill_width, bar_height), border_radius=5)

    pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2, border_radius=5)
