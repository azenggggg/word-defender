import random
import pygame
from dataclasses import dataclass
from game.settings import (
    WIDTH, HEIGHT, WHITE, MUTED, RED, GREEN, CYAN,
    START_HP, SPAWN_BASE, SPAWN_MIN, SPEED_BASE, SPEED_GROWTH,
    LEVEL_UP_EVERY, COMBO_DECAY
)
from game.words import pick_word
from game.ui import draw_panel, draw_text, draw_hp, draw_input_box, font

@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float

class FallingWord:
    def __init__(self, word: str, level: int):
        self.word = word
        self.typed = ""  # progress
        self.x = random.randint(80, WIDTH - 220)
        self.y = -30
        self.speed = SPEED_BASE + (level - 1) * SPEED_GROWTH + random.randint(-10, 25)
        self.dead = False

    def matches_prefix(self, s: str) -> bool:
        return self.word.startswith(s)

    def is_completed(self) -> bool:
        return self.typed == self.word

    def update(self, dt: float):
        self.y += self.speed * dt

    def draw(self, screen):
        base = font(28).render(self.word, True, MUTED)
        done = font(28).render(self.typed, True, CYAN)
        screen.blit(base, (self.x, self.y))
        screen.blit(done, (self.x, self.y))

class World:
    def __init__(self):
        self.words: list[FallingWord] = []
        self.particles: list[Particle] = []

        self.input_text = ""
        self.score = 0
        self.hp = START_HP
        self.max_hp = START_HP

        self.correct = 0
        self.level = 1

        self.spawn_timer = 0.0
        self.spawn_interval = SPAWN_BASE

        self.combo = 0
        self.combo_timer = 0.0

        self.game_over = False

    def _spawn(self):
        w = FallingWord(pick_word(self.level), self.level)
        self.words.append(w)

    def _level_logic(self):
        self.level = 1 + (self.correct // LEVEL_UP_EVERY)
        # spawn lebih cepat seiring level
        self.spawn_interval = max(SPAWN_MIN, SPAWN_BASE - 0.08 * (self.level - 1))

    def _explode(self, x, y):
        # partikel sederhana
        for _ in range(18):
            ang = random.random() * 6.283
            spd = random.uniform(60, 220)
            self.particles.append(Particle(
                x=x, y=y,
                vx=spd * pygame.math.Vector2(1,0).rotate_rad(ang).x,
                vy=spd * pygame.math.Vector2(1,0).rotate_rad(ang).y,
                life=random.uniform(0.25, 0.55)
            ))

    def handle_event(self, event):
        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_ESCAPE:
            # restart cepat
            self.__init__()
            return

        if self.game_over:
            if event.key == pygame.K_r:
                self.__init__()
            return

        if event.key == pygame.K_BACKSPACE:
            self.input_text = self.input_text[:-1]
            return

        if event.key == pygame.K_RETURN:
            # optional: submit manual (lebih seru auto)
            return

        ch = event.unicode
        # terima huruf/angka/dash
        if ch.isprintable() and len(ch) == 1:
            # filter whitespace
            if ch.strip() == "":
                return
            self.input_text += ch

            # cari word yang cocok prefix
            candidates = [w for w in self.words if w.matches_prefix(self.input_text)]
            if candidates:
                # pilih yang paling dekat ke bawah (bahaya)
                target = max(candidates, key=lambda w: w.y)
                target.typed = self.input_text

                if target.is_completed():
                    self.correct += 1
                    self._level_logic()

                    base_gain = 10 + (self.level - 1) * 2
                    combo_bonus = min(50, self.combo * 3)
                    self.score += base_gain + combo_bonus

                    self.combo += 1
                    self.combo_timer = COMBO_DECAY

                    self._explode(target.x + 20, target.y + 18)
                    target.dead = True
                    self.input_text = ""
            else:
                # kalau nggak cocok sama sekali, reset input biar nggak frustrasi
                self.input_text = ""
                for w in self.words:
                    w.typed = ""

    def update(self, dt: float):
        if self.game_over:
            return

        # spawn
        self.spawn_timer += dt
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0.0
            self._spawn()

        # combo decay
        if self.combo > 0:
            self.combo_timer -= dt
            if self.combo_timer <= 0:
                self.combo = 0

        # words
        for w in self.words:
            w.update(dt)
            if w.y >= HEIGHT - 80 and not w.dead:
                # kena tanah -> darah
                w.dead = True
                self.hp -= 1
                self.combo = 0
                self.input_text = ""
                for ww in self.words:
                    ww.typed = ""
                if self.hp <= 0:
                    self.game_over = True

        self.words = [w for w in self.words if not w.dead]

        # particles
        for p in self.particles:
            p.life -= dt
            p.x += p.vx * dt
            p.y += p.vy * dt
            p.vx *= (0.92 ** (dt * 60))
            p.vy *= (0.92 ** (dt * 60))
        self.particles = [p for p in self.particles if p.life > 0]

    def draw(self, screen):
        # arena border
        pygame.draw.rect(screen, (40, 52, 88), (24, 24, WIDTH-48, HEIGHT-48), 2, border_radius=18)

        # words
        for w in self.words:
            w.draw(screen)

        # particles
        for p in self.particles:
            r = max(1, int(6 * p.life))
            pygame.draw.circle(screen, (120, 210, 255), (int(p.x), int(p.y)), r)

        # UI panel
        panel = pygame.Rect(24, HEIGHT-72, WIDTH-48, 48)
        draw_panel(screen, panel)

        draw_text(screen, f"Score: {self.score}", 42, HEIGHT-60, 22, WHITE)
        draw_text(screen, f"Level: {self.level}", 210, HEIGHT-60, 22, WHITE)
        draw_text(screen, f"Combo: x{self.combo}", 330, HEIGHT-60, 22, (140,240,190) if self.combo else MUTED)

        draw_text(screen, "HP", 470, HEIGHT-60, 22, WHITE)
        draw_hp(screen, 505, HEIGHT-55, self.hp, self.max_hp)

        draw_input_box(screen, WIDTH-420, HEIGHT-66, self.input_text)

        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0,0,0,140))
            screen.blit(overlay, (0,0))

            draw_text(screen, "GAME OVER", WIDTH//2 - 130, HEIGHT//2 - 60, 48, RED)
            draw_text(screen, f"Score: {self.score}", WIDTH//2 - 78, HEIGHT//2 + 2, 26, WHITE)
            draw_text(screen, "Tekan R untuk restart • ESC untuk reset cepat", WIDTH//2 - 220, HEIGHT//2 + 44, 20, MUTED)
