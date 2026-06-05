import pygame
import random
import sys
import math

pygame.init()

W, H = 800, 700
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Peryahan Color Game")
clock = pygame.time.Clock()

# Fonts
font_title  = pygame.font.SysFont("impact", 52)
font_big    = pygame.font.SysFont("impact", 32)
font_med    = pygame.font.SysFont("arial", 20, bold=True)
font_small  = pygame.font.SysFont("arial", 16)
font_tiny   = pygame.font.SysFont("arial", 13)

# Colors
BG         = (20, 12, 2)
GOLD       = (212, 160, 23)
GOLD_DIM   = (140, 100, 10)
WHITE      = (255, 255, 255)
DARK       = (30, 20, 5)
PANEL      = (35, 25, 8)
BORDER     = (80, 60, 15)
GREEN_WIN  = (34, 197, 94)
RED_LOSE   = (239, 68, 68)
GRAY       = (100, 100, 100)

GAME_COLORS = [
    {"id": "pula",  "name": "PULA",  "color": (239, 68, 68),   "dark": (180, 30, 30)},
    {"id": "asul",  "name": "ASUL",  "color": (59, 130, 246),  "dark": (30, 80, 180)},
    {"id": "dilaw", "name": "DILAW", "color": (234, 179, 8),   "dark": (160, 120, 5)},
    {"id": "berde", "name": "BERDE", "color": (34, 197, 94),   "dark": (20, 130, 60)},
    {"id": "puti",  "name": "PUTI",  "color": (200, 200, 210), "dark": (130, 130, 140)},
    {"id": "rosas", "name": "ROSAS", "color": (236, 72, 153),  "dark": (160, 40, 100)},
]

CHIP_VALUES = [10, 25, 50, 100, 200, 500]


def draw_rounded_rect(surface, color, rect, radius=10, border=0, border_color=None):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surface, border_color, rect, border, border_radius=radius)


def draw_text_centered(surface, text, font, color, cx, cy):
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(cx, cy))
    surface.blit(surf, rect)


def draw_text(surface, text, font, color, x, y):
    surf = font.render(text, True, color)
    surface.blit(surf, (x, y))


class Button:
    def __init__(self, x, y, w, h, text, font, color, text_color, hover_color, radius=8):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.font = font
        self.color = color
        self.text_color = text_color
        self.hover_color = hover_color
        self.radius = radius
        self.hovered = False
        self.disabled = False

    def draw(self, surface):
        c = GRAY if self.disabled else (self.hover_color if self.hovered else self.color)
        draw_rounded_rect(surface, c, self.rect, self.radius)
        tc = (80, 80, 80) if self.disabled else self.text_color
        draw_text_centered(surface, self.text, self.font, tc, self.rect.centerx, self.rect.centery)

    def update(self, mx, my):
        self.hovered = self.rect.collidepoint(mx, my) and not self.disabled

    def clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.rect.collidepoint(event.pos) and not self.disabled)


class Dice:
    def __init__(self, x, y, idx):
        self.x = x
        self.y = y
        self.idx = idx
        self.size = 80
        self.color_data = GAME_COLORS[0]
        self.spinning = False
        self.spin_frame = 0
        self.spin_total = 0
        self.final_color = None
        self.rope_len = 0
        self.rope_animating = False
        self.rope_phase = 0  # 0=grow,1=shrink
        self.rope_timer = 0
        self.done = False

    def start_roll(self, final_color, delay_frames=0):
        self.final_color = final_color
        self.delay = delay_frames
        self.delay_counter = 0
        self.spinning = False
        self.rope_animating = False
        self.rope_len = 0
        self.rope_phase = 0
        self.rope_timer = 0
        self.done = False
        self.waiting = True

    def update(self):
        if hasattr(self, 'waiting') and self.waiting:
            self.delay_counter += 1
            if self.delay_counter >= self.delay:
                self.waiting = False
                self.rope_animating = True
                self.rope_phase = 0
                self.rope_timer = 0
            return

        if self.rope_animating:
            self.rope_timer += 1
            if self.rope_phase == 0:
                self.rope_len = min(50, self.rope_len + 5)
                if self.rope_len >= 50:
                    self.rope_phase = 1
                    self.spinning = True
                    self.spin_frame = 0
                    self.spin_total = 18
            elif self.rope_phase == 1:
                self.rope_len = max(0, self.rope_len - 4)
                if self.rope_len <= 0:
                    self.rope_animating = False
            return

        if self.spinning:
            self.spin_frame += 1
            self.color_data = GAME_COLORS[random.randint(0, 5)]
            if self.spin_frame >= self.spin_total:
                self.spinning = False
                self.color_data = self.final_color
                self.done = True

    def draw(self, surface):
        cx = self.x + self.size // 2
        # Draw rope
        if self.rope_len > 0:
            rope_x = cx
            rope_top = self.y - self.rope_len
            seg_h = 6
            for i in range(int(self.rope_len // seg_h) + 1):
                ry = rope_top + i * seg_h
                if ry >= self.y:
                    break
                c1 = (184, 134, 11) if i % 2 == 0 else (226, 192, 96)
                pygame.draw.line(surface, c1, (rope_x, ry), (rope_x, min(ry + seg_h, self.y)), 3)

        # Dice shake during spin
        ox, oy = 0, 0
        if self.spinning:
            ox = random.randint(-2, 2)
            oy = random.randint(-2, 2)

        r = pygame.Rect(self.x + ox, self.y + oy, self.size, self.size)

        # Draw shadow
        shadow_r = pygame.Rect(self.x + 4, self.y + 4, self.size, self.size)
        pygame.draw.rect(surface, (0, 0, 0, 80), shadow_r, border_radius=14)

        # Draw die face
        face_color = self.color_data["dark"] if self.spinning else self.color_data["color"]
        draw_rounded_rect(surface, face_color, r, 14, 3, (255, 255, 255, 100) if not self.spinning else None)

        if not self.spinning:
            pygame.draw.rect(surface, WHITE, r, 2, border_radius=14)

        # Draw symbol
        if self.spinning:
            char = "?"
            surf = font_big.render(char, True, (255, 255, 255, 180))
        else:
            char = self.color_data["name"][:1]
            surf = font_big.render(char, True, WHITE)
        cr = surf.get_rect(center=r.center)
        surface.blit(surf, cr)

        # Name label below
        if self.done:
            name_surf = font_tiny.render(self.color_data["name"], True, self.color_data["color"])
            nr = name_surf.get_rect(centerx=cx, top=self.y + self.size + 4)
            surface.blit(name_surf, nr)


class ColorGame:
    def __init__(self):
        self.balance = 1000
        self.bets = {}
        self.selected_chip = 50
        self.rolling = False
        self.result_text = ""
        self.result_color = WHITE
        self.payout_info = []
        self.history = []
        self.net_last = None
        self.state = "betting"  # betting | rolling | result
        self.result_timer = 0

        # Color buttons (2 rows x 3)
        self.color_btns = []
        cx_start = 60
        cy_start = 175
        bw, bh = 108, 90
        gap = 10
        for i, c in enumerate(GAME_COLORS):
            col = i % 3
            row = i // 3
            x = cx_start + col * (bw + gap)
            y = cy_start + row * (bh + gap)
            self.color_btns.append({"data": c, "rect": pygame.Rect(x, y, bw, bh)})

        # Chip buttons
        self.chip_btns = []
        cw = 75
        for i, v in enumerate(CHIP_VALUES):
            x = 60 + i * (cw + 6)
            self.chip_btns.append(Button(x, 390, cw, 32, f"P{v}", font_tiny,
                                         PANEL, GOLD, GOLD_DIM, radius=16))

        # Roll button
        self.roll_btn = Button(60, 440, 360, 52, "ITAPON ANG DICE!", font_big,
                               GOLD, DARK, GOLD_DIM, radius=10)

        # Clear button
        self.clear_btn = Button(435, 440, 110, 52, "I-CLEAR", font_med,
                                PANEL, GOLD, (60, 40, 10), radius=10)

        # Dice
        d_y = 510
        self.dice = [
            Dice(120, d_y, 0),
            Dice(340, d_y, 1),
            Dice(560, d_y, 2),
        ]

    def total_bet(self):
        return sum(self.bets.values())

    def handle_event(self, event):
        if self.rolling:
            return
        mx, my = pygame.mouse.get_pos()

        # Color buttons
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for cb in self.color_btns:
                if cb["rect"].collidepoint(event.pos):
                    cid = cb["data"]["id"]
                    if (self.bets.get(cid, 0) + self.selected_chip) > self.balance:
                        self.result_text = "Hindi sapat ang pera!"
                        self.result_color = RED_LOSE
                    else:
                        self.bets[cid] = self.bets.get(cid, 0) + self.selected_chip
                        self.result_text = ""

        # Chip buttons
        for i, btn in enumerate(self.chip_btns):
            if btn.clicked(event):
                self.selected_chip = CHIP_VALUES[i]

        # Clear button
        if self.clear_btn.clicked(event):
            self.bets = {}
            self.result_text = "Cleared!"
            self.result_color = GOLD
            self.payout_info = []
            self.net_last = None

        # Roll button
        if self.roll_btn.clicked(event) and self.total_bet() > 0:
            self.start_roll()

    def start_roll(self):
        self.rolling = True
        self.state = "rolling"
        self.result_text = "Inihahanda ang dice..."
        self.result_color = GOLD
        self.payout_info = []

        tot = self.total_bet()
        self.balance -= tot

        results = [random.choice(GAME_COLORS) for _ in range(3)]
        self.roll_results = results

        for i, d in enumerate(self.dice):
            d.start_roll(results[i], delay_frames=i * 12)

    def update(self):
        if not self.rolling:
            return

        all_done = True
        for d in self.dice:
            d.update()
            if not d.done:
                all_done = False

        if all_done and self.state == "rolling":
            self.state = "result"
            self.compute_result()

    def compute_result(self):
        results = self.roll_results
        counts = {}
        for c in results:
            counts[c["id"]] = counts.get(c["id"], 0) + 1

        total_return = 0
        self.payout_info = []
        for cid, amt in self.bets.items():
            hits = counts.get(cid, 0)
            ret = amt * (hits + 1) if hits > 0 else 0
            total_return += ret
            cdata = next(x for x in GAME_COLORS if x["id"] == cid)
            self.payout_info.append({
                "name": cdata["name"], "color": cdata["color"],
                "taya": amt, "hits": hits, "ret": ret, "net": ret - amt
            })

        tot = sum(self.bets.values())
        net = total_return - tot
        self.net_last = net
        self.balance += total_return

        if net > 0:
            self.result_text = f"PANALO! +P{net:,}"
            self.result_color = GREEN_WIN
        elif net == 0:
            self.result_text = "Buwis-buhay! Wala kang natalo."
            self.result_color = GOLD
        else:
            self.result_text = f"Natalo ng P{-net:,}. Subukan ulit!"
            self.result_color = RED_LOSE

        names = [c["name"] for c in results]
        self.history.insert(0, " · ".join(names))
        if len(self.history) > 3:
            self.history.pop()

        self.bets = {}
        self.rolling = False

    def draw(self):
        screen.fill(BG)

        # Decorative border
        pygame.draw.rect(screen, BORDER, (8, 8, W - 16, H - 16), 2, border_radius=16)

        # Title
        draw_text_centered(screen, "PERYAHAN COLOR GAME", font_title, GOLD, W // 2, 48)

        # Subtitle
        draw_text_centered(screen, "Pumili ng kulay · Magtaya · Itapon ang dice!",
                           font_small, GOLD_DIM, W // 2, 85)

        # Balance bar
        bal_rect = pygame.Rect(60, 100, 320, 58)
        draw_rounded_rect(screen, PANEL, bal_rect, 10, 1, BORDER)
        draw_text(screen, "IYONG PERA", font_tiny, GOLD_DIM, 76, 107)
        draw_text(screen, f"P{self.balance:,}", font_big, GOLD, 76, 123)

        # Total bet
        tb_rect = pygame.Rect(420, 100, 320, 58)
        draw_rounded_rect(screen, PANEL, tb_rect, 10, 1, BORDER)
        draw_text(screen, "KABUUANG TAYA", font_tiny, GOLD_DIM, 436, 107)
        draw_text(screen, f"P{self.total_bet():,}", font_big,
                  GOLD if self.total_bet() > 0 else GRAY, 436, 123)

        # Color buttons
        mx, my = pygame.mouse.get_pos()
        for cb in self.color_btns:
            r = cb["rect"]
            c = cb["data"]
            cid = c["id"]
            hovered = r.collidepoint(mx, my) and not self.rolling
            picked = cid in self.bets

            border_c = GOLD if picked else (c["color"] if hovered else BORDER)
            bw = 3 if picked else 2
            draw_rounded_rect(screen, PANEL, r, 10)
            draw_rounded_rect(screen, DARK, r, 10)
            pygame.draw.rect(screen, border_c, r, bw, border_radius=10)

            circ_r = pygame.Rect(r.centerx - 20, r.y + 8, 40, 40)
            pygame.draw.circle(screen, c["color"], circ_r.center, 20)
            pygame.draw.circle(screen, WHITE, circ_r.center, 20, 2)

            draw_text_centered(screen, c["name"], font_tiny, WHITE, r.centerx, r.y + 62)
            if cid in self.bets:
                draw_text_centered(screen, f"P{self.bets[cid]}", font_tiny, GOLD,
                                   r.centerx, r.y + 76)

        # Section label
        draw_text(screen, "HALAGA NG TAYA:", font_tiny, GOLD_DIM, 60, 378)

        # Chip buttons
        for i, btn in enumerate(self.chip_btns):
            btn.update(mx, my)
            is_sel = CHIP_VALUES[i] == self.selected_chip
            btn.color = GOLD if is_sel else PANEL
            btn.text_color = DARK if is_sel else GOLD
            btn.hover_color = GOLD_DIM if is_sel else (60, 45, 12)
            btn.draw(screen)

        # Roll and Clear buttons
        self.roll_btn.disabled = self.rolling or self.total_bet() == 0
        self.roll_btn.update(mx, my)
        self.roll_btn.draw(screen)

        self.clear_btn.disabled = self.rolling
        self.clear_btn.update(mx, my)
        self.clear_btn.draw(screen)

        # Dice
        for d in self.dice:
            d.draw(screen)

        # Result text
        if self.result_text:
            draw_text_centered(screen, self.result_text, font_med,
                               self.result_color, W // 2, 628)

        # Payout table
        if self.payout_info:
            px = 60
            py = 645
            cols = [80, 55, 35, 65, 70]
            headers = ["KULAY", "TAYA", "HITS", "KITA", "NET"]
            row_h = 17
            x_offsets = [px]
            for c in cols[:-1]:
                x_offsets.append(x_offsets[-1] + c)

            for i, (h, xo) in enumerate(zip(headers, x_offsets)):
                draw_text(screen, h, font_tiny, GOLD_DIM, xo, py)
            py += row_h

            for p in self.payout_info:
                nc = GREEN_WIN if p["net"] > 0 else RED_LOSE if p["net"] < 0 else WHITE
                vals = [p["name"], f"P{p['taya']}", f"{p['hits']}x",
                        f"P{p['ret']}", f"{'+' if p['net']>=0 else ''}P{p['net']}"]
                for v, xo in zip(vals, x_offsets):
                    col = p["color"] if v == p["name"] else (nc if v == vals[-1] else WHITE)
                    draw_text(screen, v, font_tiny, col, xo, py)
                py += row_h

        # History
        if self.history:
            hist_y = H - 22
            draw_text_centered(screen, "Nakaraang rolls: " + "  |  ".join(self.history),
                               font_tiny, GOLD_DIM, W // 2, hist_y)

        pygame.display.flip()


def main():
    game = ColorGame()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            game.handle_event(event)

        game.update()
        game.draw()
        clock.tick(30)


if __name__ == "__main__":
    main()