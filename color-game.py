import pygame
import random
import sys

pygame.init()

W, H = 920, 820
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Peryahan Color Game")
clock = pygame.time.Clock()

font_title = pygame.font.SysFont("impact", 46)
font_big   = pygame.font.SysFont("impact", 28)
font_med   = pygame.font.SysFont("arial", 17, bold=True)
font_small = pygame.font.SysFont("arial", 14)
font_tiny  = pygame.font.SysFont("arial", 12)

BG        = (20, 12, 2)
GOLD      = (212, 160, 23)
GOLD_DIM  = (140, 100, 10)
WHITE     = (255, 255, 255)
DARK      = (30, 20, 5)
PANEL     = (35, 25, 8)
BORDER    = (80, 60, 15)
GREEN_WIN = (34, 197, 94)
RED_LOSE  = (239, 68, 68)
GRAY      = (100, 100, 100)

GAME_COLORS = [
    {"id": "red",    "name": "RED",    "color": (239, 68, 68),   "dark": (160, 25, 25)},
    {"id": "blue",   "name": "BLUE",   "color": (59, 130, 246),  "dark": (25, 70, 170)},
    {"id": "yellow", "name": "YELLOW", "color": (234, 179, 8),   "dark": (150, 110, 5)},
    {"id": "green",  "name": "GREEN",  "color": (34, 197, 94),   "dark": (18, 120, 55)},
    {"id": "white",  "name": "WHITE",  "color": (200, 200, 210), "dark": (120, 120, 130)},
    {"id": "pink",   "name": "PINK",   "color": (236, 72, 153),  "dark": (150, 35, 95)},
]

CHIP_VALUES = [10, 25, 50, 100, 200, 500]
RECHARGE_AMOUNT = 1000

# ── Y positions (all measured from top) ──────────────────────────
Y_TITLE      = 42
Y_SUBTITLE   = 78
Y_STATS      = 100   # stat panels
Y_COLORS     = 178   # color grid top
Y_BET_LABEL  = 390
Y_CHIPS      = 406
Y_BUTTONS    = 448
Y_DICE       = 520   # dice top
Y_RESULT     = 630   # result message
Y_PAYOUT_HDR = 650   # payout table header
Y_HISTORY    = 800   # history line  (near bottom)


def draw_rounded_rect(surface, color, rect, radius=10, border=0, border_color=None):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surface, border_color, rect, border, border_radius=radius)


def draw_text_centered(surface, text, font, color, cx, cy):
    surf = font.render(text, True, color)
    surface.blit(surf, surf.get_rect(center=(cx, cy)))


def draw_text(surface, text, font, color, x, y):
    surface.blit(font.render(text, True, color), (x, y))


class Button:
    def __init__(self, x, y, w, h, text, font, color, text_color, hover_color, radius=8):
        self.rect = pygame.Rect(x, y, w, h)
        self.text, self.font = text, font
        self.color, self.text_color = color, text_color
        self.hover_color, self.radius = hover_color, radius
        self.hovered = self.disabled = False

    def draw(self, surface):
        c  = GRAY if self.disabled else (self.hover_color if self.hovered else self.color)
        tc = (70, 70, 70) if self.disabled else self.text_color
        draw_rounded_rect(surface, c, self.rect, self.radius)
        draw_text_centered(surface, self.text, self.font, tc,
                           self.rect.centerx, self.rect.centery)

    def update(self, mx, my):
        self.hovered = self.rect.collidepoint(mx, my) and not self.disabled

    def clicked(self, event):
        return (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                and self.rect.collidepoint(event.pos) and not self.disabled)


class Dice:
    def __init__(self, x, y):
        self.x, self.y = x, y
        self.size = 80
        self.color_data = GAME_COLORS[0]
        self.spinning = self.done = self.waiting = False
        self.spin_frame = self.delay_counter = 0
        self.rope_len = self.rope_phase = 0
        self.final_color = None
        self.delay = 0

    def start_roll(self, final_color, delay_frames=0):
        self.final_color = final_color
        self.delay = delay_frames
        self.delay_counter = 0
        self.spinning = self.done = False
        self.rope_len = self.rope_phase = 0
        self.waiting = True

    def update(self):
        if self.waiting:
            self.delay_counter += 1
            if self.delay_counter >= self.delay:
                self.waiting = False
                self.rope_phase = 1
            return
        if self.rope_phase == 1:
            self.rope_len = min(50, self.rope_len + 6)
            if self.rope_len >= 50:
                self.rope_phase = 2
                self.spinning = True
                self.spin_frame = 0
            return
        if self.rope_phase == 2:
            self.rope_len = max(0, self.rope_len - 5)
            if self.rope_len <= 0:
                self.rope_phase = 0
            return
        if self.spinning:
            self.spin_frame += 1
            self.color_data = GAME_COLORS[random.randint(0, 5)]
            if self.spin_frame >= 22:
                self.spinning = False
                self.color_data = self.final_color
                self.done = True

    def draw(self, surface):
        cx = self.x + self.size // 2
        if self.rope_len > 0:
            seg = 7
            steps = int(self.rope_len // seg) + 1
            for i in range(steps):
                ry = self.y - self.rope_len + i * seg
                if ry >= self.y:
                    break
                c = (184, 134, 11) if i % 2 == 0 else (226, 192, 96)
                pygame.draw.line(surface, c, (cx, int(ry)),
                                 (cx, min(int(ry + seg), self.y)), 3)
        ox = random.randint(-2, 2) if self.spinning else 0
        oy = random.randint(-2, 2) if self.spinning else 0
        r = pygame.Rect(self.x + ox, self.y + oy, self.size, self.size)
        face = self.color_data["dark"] if self.spinning else self.color_data["color"]
        draw_rounded_rect(surface, face, r, 13)
        if not self.spinning:
            pygame.draw.rect(surface, WHITE, r, 2, border_radius=13)
        char = "?" if self.spinning else self.color_data["name"][0]
        tc = (160, 160, 160) if self.spinning else WHITE
        draw_text_centered(surface, char, font_big, tc, r.centerx, r.centery)
        if self.done:
            ns = font_tiny.render(self.color_data["name"], True, self.color_data["color"])
            surface.blit(ns, ns.get_rect(centerx=cx, top=self.y + self.size + 4))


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

        L = 55          # left margin
        BW, BH = 122, 88
        GAP = 10

        self.color_btns = []
        for i, c in enumerate(GAME_COLORS):
            col, row = i % 3, i // 3
            x = L + col * (BW + GAP)
            y = Y_COLORS + row * (BH + GAP)
            self.color_btns.append({"data": c, "rect": pygame.Rect(x, y, BW, BH)})

        self.chip_btns = []
        cw = 82
        for i, v in enumerate(CHIP_VALUES):
            x = L + i * (cw + 6)
            self.chip_btns.append(
                Button(x, Y_CHIPS, cw, 30, f"${v}", font_tiny,
                       PANEL, GOLD, GOLD_DIM, radius=15))

        self.roll_btn = Button(L, Y_BUTTONS, 370, 50,
                               "ROLL THE DICE!", font_big, GOLD, DARK, GOLD_DIM, radius=10)
        self.clear_btn = Button(L + 380, Y_BUTTONS, 110, 50,
                                "CLEAR", font_med, PANEL, GOLD, (60, 40, 10), radius=10)
        self.recharge_btn = Button(L + 500, Y_BUTTONS, 160, 50,
                                   "+ RECHARGE", font_med,
                                   (10, 60, 20), GREEN_WIN, (10, 90, 30), radius=10)

        sp = 255
        self.dice = [Dice(L + 15, Y_DICE),
                     Dice(L + 15 + sp, Y_DICE),
                     Dice(L + 15 + sp * 2, Y_DICE)]

    def available_balance(self):
        return self.balance - sum(self.bets.values())

    def total_bet(self):
        return sum(self.bets.values())

    def handle_event(self, event):
        if self.rolling:
            return
        mx, my = pygame.mouse.get_pos()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for cb in self.color_btns:
                if cb["rect"].collidepoint(event.pos):
                    cid = cb["data"]["id"]
                    if self.selected_chip > self.available_balance():
                        self.result_text = "Not enough balance!"
                        self.result_color = RED_LOSE
                    else:
                        self.bets[cid] = self.bets.get(cid, 0) + self.selected_chip
                        self.result_text = ""
        for i, btn in enumerate(self.chip_btns):
            if btn.clicked(event):
                self.selected_chip = CHIP_VALUES[i]
        if self.clear_btn.clicked(event):
            self.bets = {}
            self.result_text = "Bets cleared."
            self.result_color = GOLD
            self.payout_info = []
        if self.recharge_btn.clicked(event):
            self.balance += RECHARGE_AMOUNT
            self.result_text = f"+${RECHARGE_AMOUNT:,} recharge added!"
            self.result_color = GREEN_WIN
        if self.roll_btn.clicked(event) and self.total_bet() > 0:
            self.start_roll()

    def start_roll(self):
        self.rolling = True
        self.result_text = "Rolling..."
        self.result_color = GOLD
        self.payout_info = []
        self.balance -= self.total_bet()
        results = [random.choice(GAME_COLORS) for _ in range(3)]
        self.roll_results = results
        for i, d in enumerate(self.dice):
            d.start_roll(results[i], delay_frames=i * 10)

    def update(self):
        if not self.rolling:
            return
        for d in self.dice:
            d.update()
        if all(d.done for d in self.dice):
            self.rolling = False
            self.compute_result()

    def compute_result(self):
        counts = {}
        for c in self.roll_results:
            counts[c["id"]] = counts.get(c["id"], 0) + 1
        total_return = 0
        saved = dict(self.bets)
        self.payout_info = []
        for cid, amt in saved.items():
            hits = counts.get(cid, 0)
            ret = amt * (hits + 1) if hits > 0 else 0
            total_return += ret
            cdata = next(x for x in GAME_COLORS if x["id"] == cid)
            self.payout_info.append({
                "name": cdata["name"], "color": cdata["color"],
                "bet": amt, "hits": hits, "return": ret, "net": ret - amt})
        net = total_return - sum(saved.values())
        self.balance += total_return
        if net > 0:
            self.result_text = f"YOU WIN!  +${net:,}"
            self.result_color = GREEN_WIN
        elif net == 0:
            self.result_text = "Break even — no win, no loss."
            self.result_color = GOLD
        else:
            self.result_text = f"You lost ${-net:,}. Try again!"
            self.result_color = RED_LOSE
        self.history.insert(0, " · ".join(c["name"] for c in self.roll_results))
        if len(self.history) > 3:
            self.history.pop()
        self.bets = {}

    def draw(self):
        screen.fill(BG)
        pygame.draw.rect(screen, BORDER, (6, 6, W - 12, H - 12), 2, border_radius=16)

        draw_text_centered(screen, "PERYAHAN COLOR GAME", font_title, GOLD, W // 2, Y_TITLE)
        draw_text_centered(screen, "Pick a color  ·  Place your bet  ·  Roll the dice!",
                           font_small, GOLD_DIM, W // 2, Y_SUBTITLE)

        # Stat panels — 3 equal panels across full width
        panel_w = 258
        for i, (label, value, vc) in enumerate([
            ("BALANCE",         f"${self.balance:,}",        GOLD),
            ("AVAILABLE TO BET",f"${self.available_balance():,}",
             GOLD if self.available_balance() > 0 else RED_LOSE),
            ("TOTAL BET",       f"${self.total_bet():,}",
             GOLD if self.total_bet() > 0 else GRAY),
        ]):
            px = 55 + i * (panel_w + 10)
            draw_rounded_rect(screen, PANEL, pygame.Rect(px, Y_STATS, panel_w, 56), 10, 1, BORDER)
            draw_text(screen, label, font_tiny, GOLD_DIM, px + 14, Y_STATS + 8)
            draw_text(screen, value, font_big, vc, px + 14, Y_STATS + 24)

        # Color buttons
        mx, my = pygame.mouse.get_pos()
        for cb in self.color_btns:
            r, c = cb["rect"], cb["data"]
            cid = c["id"]
            hovered = r.collidepoint(mx, my) and not self.rolling
            picked = cid in self.bets
            draw_rounded_rect(screen, DARK, r, 10)
            pygame.draw.rect(screen, GOLD if picked else (c["color"] if hovered else BORDER),
                             r, 3 if picked else 2, border_radius=10)
            pygame.draw.circle(screen, c["color"], (r.centerx, r.y + 27), 20)
            pygame.draw.circle(screen, WHITE, (r.centerx, r.y + 27), 20, 2)
            draw_text_centered(screen, c["name"], font_tiny, WHITE, r.centerx, r.y + 58)
            if cid in self.bets:
                draw_text_centered(screen, f"${self.bets[cid]}", font_tiny, GOLD,
                                   r.centerx, r.y + 73)

        draw_text(screen, "BET AMOUNT:", font_tiny, GOLD_DIM, 55, Y_BET_LABEL)

        for i, btn in enumerate(self.chip_btns):
            btn.update(mx, my)
            is_sel = CHIP_VALUES[i] == self.selected_chip
            btn.color      = GOLD    if is_sel else PANEL
            btn.text_color = DARK    if is_sel else GOLD
            btn.hover_color= GOLD_DIM if is_sel else (60, 45, 12)
            btn.draw(screen)

        self.roll_btn.disabled = self.rolling or self.total_bet() == 0
        self.clear_btn.disabled = self.rolling or self.total_bet() == 0
        self.recharge_btn.disabled = self.rolling
        for btn in (self.roll_btn, self.clear_btn, self.recharge_btn):
            btn.update(mx, my)
            btn.draw(screen)

        for d in self.dice:
            d.draw(screen)

        # Result message
        if self.result_text:
            draw_text_centered(screen, self.result_text, font_med,
                               self.result_color, W // 2, Y_RESULT)

        # Payout table — only when there are rows
        if self.payout_info:
            px = 55
            py = Y_PAYOUT_HDR
            col_w = [90, 62, 42, 78, 82]
            headers = ["COLOR", "BET", "HITS", "RETURN", "NET"]
            xs = [px]
            for w in col_w[:-1]:
                xs.append(xs[-1] + w)
            # header row
            for h, x in zip(headers, xs):
                draw_text(screen, h, font_tiny, GOLD_DIM, x, py)
            py += 17
            # separator line
            pygame.draw.line(screen, BORDER, (px, py - 3), (px + sum(col_w), py - 3), 1)
            for p in self.payout_info:
                nc = GREEN_WIN if p["net"] > 0 else RED_LOSE if p["net"] < 0 else WHITE
                vals = [p["name"], f"${p['bet']}", f"{p['hits']}x",
                        f"${p['return']}", f"{'+' if p['net']>=0 else ''}${p['net']}"]
                for v, x in zip(vals, xs):
                    col = p["color"] if v == p["name"] else (nc if v == vals[-1] else WHITE)
                    draw_text(screen, v, font_tiny, col, x, py)
                py += 17

        # History — pinned to bottom
        if self.history:
            draw_text_centered(screen,
                               "Last rolls: " + "   |   ".join(self.history),
                               font_tiny, GOLD_DIM, W // 2, Y_HISTORY)

        pygame.display.flip()


def main():
    game = ColorGame()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.quit(); sys.exit()
            game.handle_event(event)
        game.update()
        game.draw()
        clock.tick(30)


if __name__ == "__main__":
    main()