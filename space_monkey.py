from brus16 import *
import random

random.seed(42)

rm = RECT_MEM

BGCOL = rgb(0x000010); WHITE = rgb(0xFFFFFF); RED = rgb(0xFF0000)
ORANGE = rgb(0xFFAA00); GRAY = rgb(0xAAAAAA); GREEN = rgb(0x00FF00); YELL = rgb(0xFFFF00)

SHIP_HULL     = 6
PLAYER_BULLETS = [42, 48, 54]
ENEMY_BASE    = [60 + k * 18 for k in range(5)]
EXPLOSION     = 150
POWERUP       = 156
DIGIT_BASE    = [162, 180, 198]
HEART_BASE    = 216
ENEMY_BULLETS = [234 + k * 6 for k in range(5)]
STAR_BASE     = 264
SCORE_X       = [290, 310, 330]

EST = [120, 150, 180, 210, 240]
EMULT = [73, 53, 37, 41, 47]; EYADD = [0, 100, 50, 150, 200]; ECLAMP = [100, 200, 150, 250, 300]
HITS = [5, 3, 0]
TIER = [(5, 2, 4, 90), (10, 3, 5, 80), (15, 4, 6, 70), (20, 5, 7, 60)]
PUPS = [(5, 150, 0), (15, 300, 0), (30, 100, 0), (50, 200, 0), (10, 250, 1), (40, 350, 1)]
DBL_SHOT = 300
HOLES = [((5, 5, 5, 15), (-1000, -1000, 1, 1)), ((0, 5, 5, 15), (10, 0, 5, 20)),
         ((0, 5, 10, 5), (5, 15, 10, 5)), ((0, 5, 10, 5), (0, 15, 10, 5)),
         ((5, 0, 5, 10), (0, 15, 10, 10)), ((5, 5, 10, 5), (0, 15, 10, 5)),
         ((5, 5, 10, 5), (5, 15, 5, 5)), ((5, 5, 5, 5), (0, 10, 10, 15)),
         ((5, 5, 5, 5), (5, 15, 5, 5)), ((5, 5, 5, 5), (0, 15, 10, 5))]

BG = [1, 0, 0, SCREEN_W, SCREEN_H, BGCOL]

SHIP_DATA = [
    1, 60, 228, 24, 12, rgb(0x808080),
    0, 24,   2,  6,  8, rgb(0xFF0000),
    0,  8, -14, 12, 12, rgb(0x8C4A00),
    0, 12, -10,  8,  6, rgb(0xFFE0C0),
    0,  4, -12,  4,  6, rgb(0x8C4A00),
    0, -10,  2, 10,  8, rgb(0xFFAA00),
]

ENEMY_DATA = [
    1, -1000, 0, 28, 6, GRAY,
    0,    6, -6, 16, 8, GREEN,
    0,   12, -2,  4, 2, RED,
]

HEARTS = [1, 580, 10, 12, 12, RED,
          1, 600, 10, 12, 12, RED,
          1, 620, 10, 12, 12, RED]

def digit_block(d):
    a, b = HOLES[d]
    return [1, 0, 8, 15, 25, WHITE,
            0, a[0], a[1], a[2], a[3], BGCOL,
            0, b[0], b[1], b[2], b[3], BGCOL]

DIGITS = [v for d in range(10) for v in digit_block(d)]

def sq(b, x, y, w, h, col):
    return f"sq({b}, {x}, {y}, {w}, {h}, {col})"

def off(b):
    return f"off({b})"

stars_init, stars_func, star_vars = "", "def stars():", ""
for i in range(10):
    b = STAR_BASE + i * 6
    w, h, col = (2, 2, WHITE) if i % 3 == 0 else (1, 1, GRAY)
    stars_init += f"\n    sq({b}, {random.randint(0, 640)}, {random.randint(0, 460)}, {w}, {h}, {col})"
    star_vars += f"sx{i} = 0; sy{i} = 0; "
    stars_func += f"""
    sx{i} -= {random.randint(1, 3)}
    if sx{i} < -3: rnd_seed ^= rnd_seed << 7; rnd_seed ^= rnd_seed >> 9; rnd_seed ^= rnd_seed << 8; sx{i} = 640 + (rnd_seed & 31); sy{i} = (rnd_seed >> 4) & 460
    poke({rm} + {b + 1}, sx{i})"""

FONT = {
    'G': [".XXXX", "X....", "X..XX", "X...X", ".XXX."],
    'A': [".XXX.", "X...X", "XXXXX", "X...X", "X...X"],
    'M': ["X...X", "XX.XX", "X.X.X", "X...X", "X...X"],
    'E': ["XXXXX", "X....", "XXXX.", "X....", "XXXXX"],
    'O': [".XXX.", "X...X", "X...X", "X...X", ".XXX."],
    'V': ["X...X", "X...X", "X...X", "X...X", ".XXX."],
    'R': ["XXXX.", "X...X", "XXXX.", "X..X.", "X...X"],
}
GO_TEXT = "GAME OVER"

def letter_rects(rows):
    h, w = len(rows), len(rows[0])
    used = [[False] * w for _ in range(h)]
    out = []
    for r in range(h):
        for c in range(w):
            if rows[r][c] == 'X' and not used[r][c]:
                ww = 1
                while c + ww < w and rows[r][c + ww] == 'X' and not used[r][c + ww]:
                    ww += 1
                hh = 1
                while r + hh < h and all(rows[r + hh][c + i] == 'X' and not used[r + hh][c + i] for i in range(ww)):
                    hh += 1
                for rr in range(r, r + hh):
                    for cc in range(c, c + ww):
                        used[rr][cc] = True
                out.append((c, r, ww, hh))
    return out

go_scene = {}
go_scene[6] = [1, 0, 180, 640, 120, WHITE]
slot = 12
gx = (640 - (8 * 40 + 7 * 8 + 16)) // 2
for ch in GO_TEXT:
    if ch == ' ':
        gx += 16
        continue
    for c, r, ww, hh in letter_rects(FONT[ch]):
        go_scene[slot] = [1, gx + c * 8, 220 + r * 8, ww * 8, hh * 8, RED]
        slot += 6
    gx += 48
assert slot <= 324, f"буквам не хватает слотов: нужно до {slot}"

go_text = "\n    ".join(
    sq(b, r[1], r[2], r[3], r[4], r[5]) if r else off(b)
    for b in range(6, 324, 6)
    for r in [go_scene.get(b)]
)

ub = "def update_bullets():"
for k, b in enumerate(PLAYER_BULLETS):
    ub += f"""
    if ba{k} == 1:
        bx{k} += 12
        if bx{k} > 640: ba{k} = 0; off({b})
        else: poke({rm} + {b + 1}, bx{k})"""

eb = "def update_enemy_bullets():"
for k, b in enumerate(ENEMY_BULLETS):
    eb += f"""
    if eb{k}a == 1:
        eb{k}c += eb{k}v * 5
        while eb{k}c >= eb{k}d:
            eb{k}c -= eb{k}d
            if eb{k}s > 0: eb{k}y += 1
            else: eb{k}y -= 1
        eb{k}x -= 5
        poke({rm} + {b + 1}, eb{k}x)
        poke({rm} + {b + 2}, eb{k}y)
        if (eb{k}x + 6 > 60) & (eb{k}x < 84) & (eb{k}y + 6 > player_y - 4) & (eb{k}y < player_y + 22): eb{k}a = 0; poke({rm} + {b}, 0); lives -= 1; player_y = 228
        if (eb{k}x < -10) | (eb{k}y < -10) | (eb{k}y > 490): eb{k}a = 0; off({b})"""

ai = "def update_enemies():"
for k in range(5):
    b = ENEMY_BASE[k]
    eb_ = ENEMY_BULLETS[k]
    ai += f"""
    if ea{k} == 1:
        ex{k} += ev{k}x; ey{k} += ev{k}y; est{k} -= 1
        if ex{k} < 200: ev{k}x = enemy_speed
        if ex{k} > 580: ev{k}x = -enemy_speed
        if ey{k} < 10: ev{k}y = 2
        if ey{k} > 430: ev{k}y = -2
        if est{k} <= 0:
            est{k} = {EST[k]}; r = frame_count & 3
            if r == 0: ev{k}x = -enemy_speed; ev{k}y = -2
            elif (r == 1) | (r == 2): ev{k}x = enemy_speed; ev{k}y = 2
            else: ev{k}x = enemy_speed; ev{k}y = -2
            if eb{k}a == 0:
                eb{k}a = 1
                eb{k}x = ex{k}
                eb{k}y = ey{k} + 8
                sq({eb_}, eb{k}x, eb{k}y, 6, 6, ORANGE)
                dy = player_y + 9 - ey{k} - 8
                eb{k}s = 1
                if dy < 0: eb{k}s = -1
                eb{k}v = dy
                if eb{k}v < 0: eb{k}v = 0 - eb{k}v
                eb{k}d = ex{k} - 70
                if eb{k}d < 5: eb{k}d = 5
                eb{k}c = 0
        poke({rm} + {b + 1}, ex{k})
        poke({rm} + {b + 2}, ey{k} + 6)"""

sp = "    if spawn_timer >= spawn_threshold:\n        spawn_timer = 0"
for k in range(5):
    b = ENEMY_BASE[k]
    kw = "if" if k == 0 else "elif"
    yexpr = f"(frame_count * {EMULT[k]}) & 380" + (f" + {EYADD[k]}" if EYADD[k] else "")
    guard = f"if ey{k} < 10: ey{k} = {ECLAMP[k]}" if k == 0 else f"if ey{k} > 380: ey{k} = {ECLAMP[k]}"
    sp += f"""
        {kw} (ea{k} == 0) & (num_enemies >= {k + 1}):
            ea{k} = 1; ex{k} = 580; ey{k} = {yexpr}; ev{k}x = -enemy_speed; ev{k}y = 0; est{k} = {EST[k]}
            {guard}
            copy(enemy_data, {rm} + {b}, 18)
            poke({rm} + {b + 1}, ex{k})
            poke({rm} + {b + 2}, ey{k} + 6)"""

col = ""
for bi in range(3):
    for ei in range(HITS[bi]):
        col += f"""
    if (ba{bi} == 1) & (ea{ei} == 1):
        if (bx{bi} < ex{ei} + 28) & (bx{bi} + 12 > ex{ei}) & (by{bi} < ey{ei} + 16) & (by{bi} + 4 > ey{ei}): ba{bi} = 0; off({PLAYER_BULLETS[bi]}); ea{ei} = 0; off({ENEMY_BASE[ei]}); off({ENEMY_BASE[ei] + 6}); off({ENEMY_BASE[ei] + 12}); score += 1; expl_x = ex{ei} + 14; expl_y = ey{ei} + 8; expl_timer = 10"""

tier = "".join(f"    if score == {sc}: num_enemies = {n}; enemy_speed = {v}; spawn_threshold = {t}\n"
               for sc, n, v, t in TIER)

pu = "".join(
    f"    if (score >= {t}) & (pu_used_{'y' if tp == 0 else 'r'} < {t}) & (pu_active == 0) & (pu_cd == 0): "
    f"pu_prev = pu_used_{'y' if tp == 0 else 'r'}; pu_used_{'y' if tp == 0 else 'r'} = {t}; "
    f"pu_active = 1; pu_type = {tp}; pu_x = 640; pu_y = {y}; "
    + sq(POWERUP, "pu_x", "pu_y", 16, 16, YELL if tp == 0 else RED) + "\n"
    for t, y, tp in PUPS)

eb_off_text = "".join(off(b) + "\n    " for b in ENEMY_BULLETS)
enemy_off_text = "".join(f"{off(b)}; {off(b + 6)}; {off(b + 12)};\n    " for b in ENEMY_BASE)

enemy_vars = "".join(f"ea{k} = 0; ex{k} = 0; ey{k} = 0; ev{k}x = 0; ev{k}y = 0; est{k} = 0; " for k in range(5))
eb_vars = "".join(f"eb{k}a = 0; eb{k}x = 0; eb{k}y = 0; eb{k}s = 1; eb{k}v = 0; eb{k}d = 1; eb{k}c = 0; " for k in range(5))

game_logic = f'''
player_y = 228; player_speed = 5; game_over = 0; lives = 3; score = 0; double_shot_timer = 0
pu_active = 0; pu_x = 0; pu_y = 0; pu_type = 0; pu_used_y = -1; pu_used_r = -1
pu_prev = -1; pu_cd = 0
expl_timer = 0; expl_x = 0; expl_y = 0
enemy_speed = 3; spawn_threshold = 100; num_enemies = 1; rnd_seed = 1
hundreds = 0; tens = 0; ones = 0
ba0 = 0; bx0 = 0; by0 = 0; ba1 = 0; bx1 = 0; by1 = 0; ba2 = 0; bx2 = 0; by2 = 0
{enemy_vars}
{eb_vars}
{star_vars}
spawn_timer = 0; shoot_timer = 0; frame_count = 0
WHITE = {WHITE}; BGCOL = {BGCOL}; RED = {RED}; ORANGE = {ORANGE}

def main():
    setup()
    while 1:
        frame()
        wait()

def copy(src, dst, size):
    end = src + size
    while src < end:
        dst[0] = src[0]
        src += 1
        dst += 1

def sq(b, x, y, w, h, c):
    poke({rm} + b, 1); poke({rm} + b + 1, x); poke({rm} + b + 2, y); poke({rm} + b + 3, w); poke({rm} + b + 4, h); poke({rm} + b + 5, c)

def off(b):
    poke({rm} + b, 0); poke({rm} + b + 1, -1000)

def setup():
    copy(bg, {rm}, 6)
    copy(ship_data, {rm} + {SHIP_HULL}, 36)
    copy(hearts, {rm} + {HEART_BASE}, 18)
    {stars_init}
    {off(42)}
    {off(48)}
    {off(54)}
    {off(150)}
    {off(156)}
    {eb_off_text}
    {enemy_off_text}

def draw_go():
    {go_text}

def update_score():
    hundreds = 0; tens = 0; ones = score
    while ones >= 10: ones -= 10; tens += 1
    while tens >= 10: tens -= 10; hundreds += 1

def draw_score():
    copy(digits + hundreds * 18, {rm} + {DIGIT_BASE[0]}, 18)
    poke({rm} + {DIGIT_BASE[0] + 1}, {SCORE_X[0]})
    poke({rm} + {DIGIT_BASE[0] + 2}, 8)
    copy(digits + tens * 18, {rm} + {DIGIT_BASE[1]}, 18)
    poke({rm} + {DIGIT_BASE[1] + 1}, {SCORE_X[1]})
    poke({rm} + {DIGIT_BASE[1] + 2}, 8)
    copy(digits + ones * 18, {rm} + {DIGIT_BASE[2]}, 18)
    poke({rm} + {DIGIT_BASE[2] + 1}, {SCORE_X[2]})
    poke({rm} + {DIGIT_BASE[2] + 2}, 8)

{ub}
{eb}
{ai}
{stars_func}

def frame():
    if game_over:
        if peek({KEY_MEM} + {KEY_A}):
            lives = 3; score = 0; game_over = 0
            double_shot_timer = 0; pu_active = 0; pu_type = 0
            pu_used_y = -1; pu_used_r = -1; pu_prev = -1; pu_cd = 0
            expl_timer = 0
            shoot_timer = 0; spawn_timer = 0
            player_y = 228
            enemy_speed = 3; spawn_threshold = 100; num_enemies = 1
            ba0 = 0; ba1 = 0; ba2 = 0
            ea0 = 0; ea1 = 0; ea2 = 0; ea3 = 0; ea4 = 0
            eb0a = 0; eb1a = 0; eb2a = 0; eb3a = 0; eb4a = 0
            setup()
        return
    frame_count += 1; spawn_timer += 1
    if shoot_timer > 0: shoot_timer -= 1
    if double_shot_timer > 0: double_shot_timer -= 1
    if pu_cd > 0: pu_cd -= 1
    if peek({KEY_MEM} + {KEY_UP}): player_y -= player_speed
    if peek({KEY_MEM} + {KEY_DOWN}): player_y += player_speed
    if player_y < 0: player_y = 0
    if player_y > 450: player_y = 450

    poke({rm} + {SHIP_HULL + 2}, player_y + 10)

    stars()

    if expl_timer > 0: expl_timer -= 1; sq({EXPLOSION}, expl_x, expl_y, 24, 24, ORANGE)
    else: off({EXPLOSION})

    if pu_active == 1:
        pu_x -= 3
        if pu_x < -10:
            pu_active = 0
            off({POWERUP})
            if pu_type == 0: pu_used_y = pu_prev
            else: pu_used_r = pu_prev
            pu_cd = 90
        else:
            poke({rm} + {POWERUP + 1}, pu_x)
            if (pu_x + 16 > 50) & (pu_x < 90) & (player_y + 22 > pu_y) & (player_y - 4 < pu_y + 16):
                pu_active = 0; off({POWERUP}); shoot_timer = 0
                if pu_type == 0:
                    double_shot_timer = {DBL_SHOT}
                    ba0 = 0; off({PLAYER_BULLETS[0]})
                    ba1 = 0; off({PLAYER_BULLETS[1]})
                elif lives < 3: lives += 1
    else: off({POWERUP})

    if peek({KEY_MEM} + {KEY_A}):
        if shoot_timer == 0:
            if double_shot_timer > 0:
                if (ba0 == 0) | (ba1 == 0):
                    if ba0 == 0: ba0 = 1; bx0 = 100; by0 = player_y + 4; sq({PLAYER_BULLETS[0]}, bx0, by0, 12, 4, RED)
                    if ba1 == 0: ba1 = 1; bx1 = 100; by1 = player_y + 16; sq({PLAYER_BULLETS[1]}, bx1, by1, 12, 4, RED)
                    shoot_timer = 8
            else:
                if ba0 == 0: ba0 = 1; bx0 = 100; by0 = player_y + 10; sq({PLAYER_BULLETS[0]}, bx0, by0, 12, 4, RED); shoot_timer = 10
                elif ba1 == 0: ba1 = 1; bx1 = 100; by1 = player_y + 10; sq({PLAYER_BULLETS[1]}, bx1, by1, 12, 4, RED); shoot_timer = 10
                elif ba2 == 0: ba2 = 1; bx2 = 100; by2 = player_y + 10; sq({PLAYER_BULLETS[2]}, bx2, by2, 12, 4, RED); shoot_timer = 10

    update_bullets()

{sp}

    update_enemies()
    update_enemy_bullets()
{col}
{tier}
{pu}
    update_score()
    draw_score()

    if lives >= 3: poke({rm} + 216, 1); poke({rm} + 222, 1); poke({rm} + 228, 1)
    elif lives == 2: poke({rm} + 216, 1); poke({rm} + 222, 1); poke({rm} + 228, 0)
    elif lives == 1: poke({rm} + 216, 1); poke({rm} + 222, 0); poke({rm} + 228, 0)
    else: poke({rm} + 216, 0); poke({rm} + 222, 0); poke({rm} + 228, 0); draw_go(); game_over = 1

bg = {BG}
ship_data = {SHIP_DATA}
enemy_data = {ENEMY_DATA}
hearts = {HEARTS}
digits = {DIGITS}
'''

save_game('space_monkey.bin', game_logic)
