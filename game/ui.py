import pygame
from game.settings import WHITE, MUTED, PANEL, GREEN, RED, YELLOW

pygame.font.init()

def font(size):
    return pygame.font.SysFont("consolas", size)

def draw_panel(screen, rect, radius=14):
    pygame.draw.rect(screen, PANEL, rect, border_radius=radius)

def draw_text(screen, text, x, y, size=22, color=WHITE):
    t = font(size).render(text, True, color)
    screen.blit(t, (x, y))
    return t.get_width(), t.get_height()

def draw_hp(screen, x, y, hp, max_hp):
    w, h = 180, 16
    pygame.draw.rect(screen, (60, 70, 95), (x, y, w, h), border_radius=8)
    ratio = 0 if max_hp == 0 else max(0, min(1, hp / max_hp))
    col = GREEN if ratio >= 0.6 else (YELLOW if ratio >= 0.3 else RED)
    pygame.draw.rect(screen, col, (x, y, int(w * ratio), h), border_radius=8)

def draw_input_box(screen, x, y, text):
    box = pygame.Rect(x, y, 360, 44)
    pygame.draw.rect(screen, (235,235,245), box, border_radius=12)
    pygame.draw.rect(screen, (110,140,220), box, 2, border_radius=12)
    draw_text(screen, text if text else "type here…", x+14, y+10, 22, (20,20,30) if text else (120,120,130))
