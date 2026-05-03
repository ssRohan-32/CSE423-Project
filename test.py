from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random
import time

# =========================================================
# Required given variables
# =========================================================
camera_pos = (0, 500, 500)

fovY = 120
GRID_LENGTH = 600
rand_var = 423

LEVEL_GRIDS = {0: 600, 1: 900, 2: 800, 3: 650, 4: 600}

def current_grid():
    return LEVEL_GRIDS.get(level, 600)

# Minecraft block size
BLOCK = 40

# =========================================================
# Game variables
# =========================================================
WINDOW_W, WINDOW_H = 1000, 800

LEVEL_NAMES = [
    "Prologue: Betrayal",
    "Level 1: Village Recovery",
    "Level 2: Dungeon",
    "Level 3: Final Pursuit",
    "Epilogue: Purple Flowers"
]

level = 0
level_stage = 0
level_complete = False
game_over = False

player_x, player_y = 0, 0
player_angle = 0
player_speed = 8
hp = 100
max_hp = 100
recovery_target = 100

has_sword = True
cheat_mode = False

enemies = []
items = []
traps = []
walls = []
npcs = []
boss = None

dialogue_active = False
dialogue_lines = []
dialogue_index = 0
dialogue_after = None

objective = ""
sword_swing = 0
trap_cooldown = 0
player_moved_timer = 0
last_time = 0

camera_mode = "third"        
has_relic_in_hand = False     
transition_active = False     # fade-to-white L3→L4
transition_timer = 0.0
relic_in_hannah_hand = False  
hannah_visible = True         
sword_swinging = False        
sword_swing_t = 0.0           

boss_bullets = []             
BULLET_SPEED = 300
BULLET_MAX_DIST = 650

anim_t = 0.0
cheat_swing_cd = 0.0

# =========================================================
# FEATURE INDEX  --  Ctrl+F the [FEATURE X] tag to jump there
# ---------------------------------------------------------
#
#  [FEATURE 1] SWORD SWING
#    draw_character()     L.177   3D sword arm & swing arc
#    draw_sword_overlay() L.531   2D left-side overlay (first-person)
#    sword_attack()       L.1128  hit detection on click
#    mouseListener()      L.1467  left-click trigger
#    update_game()        L.1171  swing timer
#    update_game()        L.1180  cheat auto-swing
#
#  [FEATURE 2] PRESS F TO INTERACT
#    nearby_prompt()      L.993   shows "Press F" hint
#    try_interact()       L.1021  item pickup & NPC dialogue
#    keyboardListener()   L.1418  F key handler
#
#  [FEATURE 3] LEVEL SWITCH (Y) + AUTO TRANSITION L3->L4
#    keyboardListener()   L.1413  Y key manual switch
#    finish_dialogue()    L.645   "l3_end" tag starts the fade
#    update_game()        L.1191  3-second countdown
#    showScreen()         L.1581  fade-to-white overlay render
#
#  [FEATURE 4] CHAT BOX  (Dialogue System)
#    draw_dialogue_overlay() L.557   renders the box
#    start_dialogue()         L.603   opens a sequence
#    finish_dialogue()        L.613   closes + side-effects
#    keyboardListener()       L.1384  SPACE advances lines
#
#  [FEATURE 5] FINCH SHOOTS BULLETS
#    draw_boss_bullets()  L.347   renders projectiles
#    update_game()        L.1309  firing logic
#    update_game()        L.1333  bullet movement + hit check
#
#  [FEATURE 6] HEALTH BAR + GRADUAL MAX-HP RECOVERY
#    draw_health_bar()    L.481   renders the HP bar
#    update_game()        L.1202  max_hp rises slowly to target
#
#  [FEATURE 7] PROXIMITY DAMAGE IN CHEAT MODE
#    update_game()        L.1301  boss loses 45 HP/s when Vito moves near
#
#  [FEATURE 8] TRAP DAMAGE OVER TIME
#    draw_traps()         L.272   renders red trap tiles
#    update_game()        L.1216  10 HP per contact, 0.8 s cooldown
#
#  [FEATURE 9] ENEMY PATROL AI
#    update_game()        L.1227  random wander when player is far; chase on enter
#
# =============================================================



# =========================================================
# Text function from given structure
# =========================================================
def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()

    gluOrtho2D(0, 1000, 0, 800)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


# =========================================================
# Basic drawing helpers
# =========================================================
def draw_box(x, y, z, sx, sy, sz, color):
    glPushMatrix()
    glColor3f(color[0], color[1], color[2])
    glTranslatef(x, y, z)
    glScalef(sx, sy, sz)
    glutSolidCube(1)
    glPopMatrix()


# [FEATURE 1] 3D character model. with_sword=True attaches the sword arm;
#             swing_val (0->1->0) drives the slash arc via glRotatef.
def draw_character(x, y, angle_deg, color, scale=1.0, with_sword=False, with_relic=False, swing_val=0.0):
    """Draw a 3D Minecraft-style character. swing_val 0..1 animates the sword arm."""
    glPushMatrix()
    glTranslatef(x, y, 0)
    glRotatef(angle_deg + 90, 0, 0, 1)
    s = scale
    dark = (color[0]*0.75, color[1]*0.75, color[2]*0.75)
    head_c = (min(color[0]+0.15,1), min(color[1]+0.15,1), min(color[2]+0.15,1))

    # Left leg
    glColor3f(*dark)
    glPushMatrix(); glTranslatef(-8*s,0,12*s); glScalef(10*s,10*s,24*s); glutSolidCube(1); glPopMatrix()
    # Right leg
    glPushMatrix(); glTranslatef(8*s,0,12*s); glScalef(10*s,10*s,24*s); glutSolidCube(1); glPopMatrix()
    # Torso
    glColor3f(*color)
    glPushMatrix(); glTranslatef(0,0,38*s); glScalef(26*s,16*s,28*s); glutSolidCube(1); glPopMatrix()
    # Left arm
    glPushMatrix(); glTranslatef(-22*s,0,38*s); glScalef(8*s,8*s,28*s); glutSolidCube(1); glPopMatrix()
    # Head
    glColor3f(*head_c)
    glPushMatrix(); glTranslatef(0,0,66*s); glScalef(20*s,20*s,20*s); glutSolidCube(1); glPopMatrix()

    # [FEATURE 1] Right arm + sword. glRotatef on swing_val creates the slash arc.
    if with_sword:
        glPushMatrix()
        glTranslatef(22*s, 0, 52*s)              # shoulder pivot
        glRotatef(swing_val * -85, 0, 0, 1)      # horizontal slash arc
        glRotatef(swing_val * 30,  1, 0, 0)      # forward tilt on swing
        # Arm
        glColor3f(*color)
        glPushMatrix(); glTranslatef(0, 0, -14*s); glScalef(8*s,8*s,28*s); glutSolidCube(1); glPopMatrix()
        # Sword
        glPushMatrix()
        glTranslatef(4*s, 10*s, -24*s)
        glRotatef(-35 + swing_val * -25, 1, 0, 0)
        glColor3f(0.80, 0.80, 0.90)
        glPushMatrix(); glTranslatef(0,0,26*s); glScalef(5*s,4*s,52*s); glutSolidCube(1); glPopMatrix()
        glColor3f(0.45, 0.22, 0.08)
        glPushMatrix(); glTranslatef(0,0,0); glScalef(5*s,22*s,7*s); glutSolidCube(1); glPopMatrix()
        glColor3f(0.28, 0.14, 0.05)
        glPushMatrix(); glTranslatef(0,0,-16*s); glScalef(5*s,8*s,26*s); glutSolidCube(1); glPopMatrix()
        glPopMatrix()  # sword
        glPopMatrix()  # shoulder pivot
    else:
        # Right arm at rest
        glColor3f(*color)
        glPushMatrix(); glTranslatef(22*s,0,38*s); glScalef(8*s,8*s,28*s); glutSolidCube(1); glPopMatrix()

    # Legendary relic held in left hand
    if with_relic:
        glPushMatrix()
        glTranslatef(-26*s, 10*s, 40*s)
        glColor3f(1.0, 0.82, 0.05)
        glPushMatrix(); glScalef(13*s,13*s,13*s); glutSolidCube(1); glPopMatrix()
        glColor3f(0.10, 0.90, 1.0)
        glPushMatrix(); glScalef(7*s,7*s,7*s); glutSolidCube(1); glPopMatrix()
        glPopMatrix()

    glPopMatrix()


def draw_player():
    if camera_mode == "first":
        return
    draw_character(player_x, player_y, player_angle, (0.30, 0.55, 0.95), 1.0,
                   with_sword=has_sword, with_relic=has_relic_in_hand,
                   swing_val=sword_swing)  # only Vito's sword animates


def draw_floor():
    grid = current_grid()
    for i in range(-grid, grid, BLOCK):
        for j in range(-grid, grid, BLOCK):
            if level == 1:
                # City (south, j<0) = brown soil; Jungle (north, j>=0) = green
                if j < 0:
                    c = (0.52, 0.34, 0.16) if ((i+j)//BLOCK)%2==0 else (0.42, 0.27, 0.12)
                else:
                    c = (0.22, 0.58, 0.18) if ((i+j)//BLOCK)%2==0 else (0.18, 0.48, 0.14)
            elif level in [2, 3]:
                c = (0.32, 0.32, 0.35) if ((i+j)//BLOCK)%2==0 else (0.23, 0.23, 0.25)
            elif level == 4:
                c = (0.96, 0.96, 0.96) if ((i+j)//BLOCK)%2==0 else (0.88, 0.88, 0.95)
            else:
                c = (0.50, 0.50, 0.52) if ((i+j)//BLOCK)%2==0 else (0.42, 0.42, 0.45)
            draw_box(i + BLOCK//2, j + BLOCK//2, -2, BLOCK, BLOCK, 4, c)


def draw_walls():
    for w in walls:
        draw_box(w["x"], w["y"], 40, w["w"], w["h"], 80, (0.25, 0.25, 0.28))


# [FEATURE 8] Renders red trap tiles. Damage logic is in update_game().
def draw_traps():
    for t in traps:
        # red trap block
        draw_box(t["x"], t["y"], 5, t["size"], t["size"], 10, (0.85, 0.05, 0.05))

        # black middle warning mark
        draw_box(t["x"], t["y"], 12, t["size"] * 0.45, t["size"] * 0.45, 6, (0.05, 0.05, 0.05))


def draw_item(it):
    if it.get("taken", False):
        return
    if it.get("min_stage", 0) > level_stage:
        return

    x, y = it["x"], it["y"]
    kind = it["kind"]

    if kind == "energy":
        # blue block potion
        draw_box(x, y, 20, 20, 20, 30, (0.10, 0.45, 1.0))
        draw_box(x, y, 40, 12, 12, 8, (0.75, 0.75, 0.85))

    elif kind == "maxhp":
        # green block potion
        draw_box(x, y, 20, 20, 20, 30, (0.10, 0.90, 0.25))
        draw_box(x, y, 40, 12, 12, 8, (0.75, 0.75, 0.85))

    elif kind == "sword":
        # block sword item
        draw_box(x, y, 35, 8, 8, 55, (0.75, 0.75, 0.82))
        draw_box(x, y, 10, 34, 10, 8, (0.40, 0.22, 0.08))

    elif kind == "relic":
        bob = math.sin(anim_t * 2.0) * 8
        draw_box(x, y,  4 + bob,  8,  8,  8, (1.0, 0.82, 0.05))
        draw_box(x, y, 14 + bob, 20, 20, 10, (1.0, 0.82, 0.05))
        draw_box(x, y, 26 + bob, 32, 32, 14, (1.0, 0.95, 0.20))
        draw_box(x, y, 40 + bob, 20, 20, 10, (1.0, 0.82, 0.05))
        draw_box(x, y, 50 + bob,  8,  8,  8, (1.0, 0.82, 0.05))
        draw_box(x, y, 26 + bob, 12, 12, 12, (0.10, 0.90, 1.0))


def draw_items():
    for it in items:
        draw_item(it)


def draw_enemies():
    for e in enemies:
        if e["hp"] <= 0:
            continue
        if e.get("min_stage", 0) > level_stage:
            continue
        draw_character(e["x"], e["y"], 0, (0.75, 0.10, 0.10), 1.0, with_sword=True)


def draw_relic_at_hannah(x, y):
    bob = math.sin(anim_t * 2.0) * 5
    rz = 82 + bob
    draw_box(x + 22, y, rz,      10, 10, 10, (1.0, 0.82, 0.05))
    draw_box(x + 22, y, rz + 10,  8,  8,  8, (1.0, 0.95, 0.20))
    draw_box(x + 22, y, rz,       5,  5,  5, (0.10, 0.90, 1.0))


def draw_npcs():
    for n in npcs:
        if n.get("name") == "Hannah" and not hannah_visible:
            continue
        draw_character(n["x"], n["y"], 0, n["color"], n.get("scale", 1.0))
        if n.get("name") == "Hannah" and relic_in_hannah_hand and hannah_visible:
            draw_relic_at_hannah(n["x"], n["y"])


# [FEATURE 5] Renders Finch's bullets. Firing & movement logic is in update_game().
def draw_boss_bullets():
    """Draw Finch's projectiles as glowing red/orange cubes."""
    flicker = 0.7 + 0.3 * math.sin(anim_t * 25)
    for b in boss_bullets:
        draw_box(b["x"], b["y"], 35, 12, 12, 12, (1.0, flicker * 0.4, 0.05))
        draw_box(b["x"], b["y"], 35,  6,  6,  6, (1.0, 0.90, 0.20))


def draw_boss():
    global boss
    if boss is None or boss["hp"] <= 0:
        return
    draw_character(boss["x"], boss["y"], 0, (0.45, 0.0, 0.0), 1.8, with_sword=True)


def draw_tree(x, y):
    # block tree
    draw_box(x, y, 28, 22, 22, 56, (0.42, 0.25, 0.10))
    draw_box(x, y, 75, 60, 60, 35, (0.12, 0.55, 0.15))
    draw_box(x - 25, y, 65, 30, 30, 25, (0.15, 0.62, 0.18))
    draw_box(x + 25, y, 65, 30, 30, 25, (0.15, 0.62, 0.18))
    draw_box(x, y + 25, 65, 30, 30, 25, (0.15, 0.62, 0.18))
    draw_box(x, y - 25, 65, 30, 30, 25, (0.15, 0.62, 0.18))


def draw_house(x, y):
    # block house
    draw_box(x, y, 35, 90, 90, 70, (0.58, 0.36, 0.18))
    draw_box(x, y, 78, 105, 105, 16, (0.70, 0.15, 0.12))

    # door
    draw_box(x, y + 38, 20, 22, 8, 38, (0.25, 0.13, 0.05))

    # windows
    draw_box(x - 28, y + 40, 42, 15, 6, 15, (0.45, 0.75, 1.0))
    draw_box(x + 28, y + 40, 42, 15, 6, 15, (0.45, 0.75, 1.0))


def draw_level1_decor():
    # === CITY AREA (y < 0) - brown soil, buildings ===
    draw_house(-350, -150)
    draw_house(-150, -300)
    draw_house(200, -200)
    draw_house(400, -400)
    draw_house(-500, -450)
    draw_house(100, -550)
    # city well
    draw_box(0, -120, 28, 30, 30, 56, (0.38, 0.22, 0.10))
    draw_box(0, -120, 56, 40, 40, 8, (0.30, 0.18, 0.08))
    # soil patches
    draw_box(-250, -500, -1, 120, 120, 3, (0.38, 0.22, 0.09))
    draw_box(350, -600, -1, 100, 100, 3, (0.38, 0.22, 0.09))
    # === JUNGLE AREA (y >= 0) - dense trees ===
    draw_tree(120, 150)
    draw_tree(-200, 200)
    draw_tree(380, 280)
    draw_tree(-420, 350)
    draw_tree(50, 500)
    draw_tree(600, 120)
    draw_tree(-600, 600)
    draw_tree(300, 700)
    draw_tree(-100, 750)
    draw_tree(700, 500)


def draw_epilogue_flowers():
    flower_positions = [
        (-300, 120), (-220, 250), (-120, 150), (80, 210),
        (230, 150), (330, 280), (-350, -80), (-120, -150),
        (140, -120), (330, -60), (0, 340), (420, 40),
        (-180, 320), (60, 420), (-60, 80), (260, -100),
        (-400, 200), (480, -120), (160, 300), (-260, -250),
        (380, 180), (-80, 460), (300, 440), (-440, -200),
        (520, 300), (-520, 100), (100, -280), (-160, 380),
        (440, 380), (-340, 340), (200, -360), (-480, 400),
        (360, -300), (-200, -380), (520, -60), (-60, -400),
    ]

    for x, y in flower_positions:
        draw_box(x, y, 14, 6, 6, 28, (0.18, 0.65, 0.22))
        draw_box(x, y, 34, 18, 18, 12, (0.58, 0.18, 0.95))


def draw_scene():
    draw_floor()

    if level == 1:
        draw_level1_decor()

    if level == 4:
        draw_epilogue_flowers()

    draw_walls()
    draw_traps()
    draw_items()
    draw_enemies()
    draw_npcs()
    draw_boss()
    draw_boss_bullets()
    draw_player()


# =========================================================
# 2D HUD / Overlay
# =========================================================
def begin_2d():
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()


def end_2d():
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def draw_rect_2d(x, y, w, h, color):
    glColor3f(color[0], color[1], color[2])
    glBegin(GL_QUADS)
    glVertex3f(x,     y,     0)
    glVertex3f(x + w, y,     0)
    glVertex3f(x + w, y + h, 0)
    glVertex3f(x,     y + h, 0)
    glEnd()


# [FEATURE 6] Draws the HP bar. Gradual max-HP recovery lives in update_game().
def draw_health_bar():
    begin_2d()
    draw_rect_2d(20, 720, 260, 28, (0.12, 0.12, 0.12))  # dark border
    end_2d()
    glClear(GL_DEPTH_BUFFER_BIT)

    begin_2d()
    draw_rect_2d(24, 724, 252, 20, (0.35, 0.35, 0.35))  # gray track
    end_2d()
    glClear(GL_DEPTH_BUFFER_BIT)

    fill = 0
    if max_hp > 0:
        fill = max(0, min(252, 252 * (hp / max_hp)))

    begin_2d()
    draw_rect_2d(24, 724, fill, 20, (0.9, 0.05, 0.05))  # red health
    end_2d()
    glClear(GL_DEPTH_BUFFER_BIT)

    draw_text(30, 752, "HP")
    draw_text(20, 690, "Max HP: " + str(int(max_hp)))


def draw_boss_bar():
    if boss is None or boss["hp"] <= 0:
        return

    begin_2d()
    draw_rect_2d(350, 735, 300, 24, (0.08, 0.08, 0.08))  # background
    end_2d()
    glClear(GL_DEPTH_BUFFER_BIT)

    fill = 300 * (boss["hp"] / boss["max_hp"])
    begin_2d()
    draw_rect_2d(350, 735, fill, 24, (0.55, 0.0, 0.0))   # red fill
    end_2d()
    glClear(GL_DEPTH_BUFFER_BIT)

    draw_text(435, 765, "Finch Boss")


def draw_crosshair():
    begin_2d()
    draw_rect_2d(495, 390, 10, 2, (1, 1, 1))
    draw_rect_2d(499, 386, 2, 10, (1, 1, 1))
    end_2d()


# [FEATURE 1] 2D sword on the left in first-person. Mirrors sword_swing value.
def draw_sword_overlay():
    """2D sword overlay shown only in first-person mode (left side)."""
    if not has_sword or camera_mode != "first":
        return

    begin_2d()

    swing = sword_swing

    glPushMatrix()
    # Left-side position: mirror of right — swing pushes inward (right) and up
    glTranslatef(200 + 110 * swing, 100 + 65 * swing, 0)
    glRotatef(30 - 120 * swing, 0, 0, 1)

    # Blade (flipped: negative width to face left)
    draw_rect_2d(-16,  0,  16, 220, (0.75, 0.75, 0.85))
    draw_rect_2d(-13, 220, 10,  25, (0.85, 0.85, 0.95))
    draw_rect_2d(-40, -18, 64,  18, (0.45, 0.22, 0.08))
    draw_rect_2d(-12, -65,  8,  50, (0.25, 0.13, 0.05))

    glPopMatrix()

    end_2d()


# [FEATURE 4] Draws the dark chat box + current dialogue line.
def draw_dialogue_overlay():
    if not dialogue_active:
        return

    begin_2d()
    draw_rect_2d(100, 60, 800, 170, (0.05, 0.05, 0.10))
    draw_rect_2d(100, 60, 800,   4, (0.40, 0.20, 0.80))  # purple accent bar
    end_2d()

    # Reset depth so text (also at z=0, depth=0.5) passes GL_LESS after rects wrote 0.5
    glClear(GL_DEPTH_BUFFER_BIT)

    draw_text(130, 200, dialogue_lines[dialogue_index])
    draw_text(130, 90, "Press SPACE to continue")


def draw_hud():
    draw_health_bar()
    draw_boss_bar()
    draw_crosshair()

    draw_text(20, 660, "Level: " + LEVEL_NAMES[level])
    draw_text(20, 630, "Objective: " + objective)

    cheat_txt = "ON" if cheat_mode else "OFF"
    draw_text(20, 600, "Cheat Mode C: " + cheat_txt)

    near = nearby_prompt()
    if near != "":
        draw_text(330, 80, near)

    if level_complete and level < 4 and level != 3:
        draw_text(330, 120, "Press Y to go to next level")

    if game_over:
        draw_text(420, 400, "GAME OVER")
        draw_text(350, 360, "Press R to restart this level")

    draw_text(20, 30, "WASD move | Arrow Left/Right look | F interact | Mouse Left sword | V POV | C cheat | Y next | R restart")
    draw_sword_overlay()


# =========================================================
# Dialogue system
# =========================================================
# [FEATURE 4] Opens a dialogue sequence. after= tag fires side-effects in finish_dialogue.
def start_dialogue(lines, after=None):
    global dialogue_active, dialogue_lines, dialogue_index, dialogue_after

    dialogue_active = True
    dialogue_lines = lines
    dialogue_index = 0
    dialogue_after = after


# [FEATURE 4] Closes dialogue. [FEATURE 3] "l3_end" tag inside starts the L3->L4 fade.
def finish_dialogue():
    global dialogue_active, dialogue_after, level_complete
    global max_hp, hp, has_sword, objective, level_stage, player_speed
    global has_relic_in_hand, transition_active, transition_timer

    dialogue_active = False

    if dialogue_after == "prologue_end":
        max_hp = 60
        hp = 60
        has_sword = False
        level_complete = True
        objective = "Vito is injured. Press Y to continue to the village."

    elif dialogue_after == "l1_npc1":
        level_stage = 1
        objective = "Collect 3 blue energy potions with F."

    elif dialogue_after == "l1_npc2":
        level_stage = 2
        objective = "Go to the wilderness and retrieve the sword."

    elif dialogue_after == "l1_finish":
        level_stage = 3
        level_complete = True
        player_speed = 8
        objective = "Vito recovered movement speed. Press Y for dungeon."

    elif dialogue_after == "l2_finch":
        level_complete = True
        objective = "Finch runs deeper. Press Y for final pursuit."

    elif dialogue_after == "l3_end":  # [FEATURE 3] triggers the 3-second fade to L4
        # Vito now holds both sword and relic; start slow fade to epilogue
        has_relic_in_hand = True
        transition_active = True
        transition_timer = 3.0
        dialogue_after = None
        return

    elif dialogue_after == "epilogue_end":
        level_complete = True
        objective = "The End. Mystery remains."

    dialogue_after = None


# =========================================================
# Level setup
# =========================================================
def set_level(new_level):
    global level, level_stage, level_complete, game_over
    global player_x, player_y, player_angle, player_speed
    global hp, max_hp, recovery_target, has_sword
    global enemies, items, traps, walls, npcs, boss
    global objective, cheat_mode, sword_swing, trap_cooldown
    global has_relic_in_hand, transition_active, transition_timer
    global relic_in_hannah_hand, hannah_visible, sword_swinging, sword_swing_t

    level = new_level
    level_stage = 0
    level_complete = False
    game_over = False
    cheat_mode = False
    sword_swing = 0
    sword_swinging = False
    sword_swing_t = 0.0
    trap_cooldown = 0
    has_relic_in_hand = False
    transition_active = False
    transition_timer = 0.0
    relic_in_hannah_hand = False
    hannah_visible = True
    boss_bullets.clear()
    cheat_swing_cd = 0.0

    enemies = []
    items = []
    traps = []
    walls = []
    npcs = []
    boss = None

    if level == 0:
        player_x, player_y = -420, -420
        player_angle = 45
        player_speed = 8
        max_hp = 100
        hp = 100
        recovery_target = 100
        has_sword = True

        # Boundary walls
        walls = [
            {"x": 0,    "y": -610, "w": 1240, "h": 25},
            {"x": 0,    "y":  610, "w": 1240, "h": 25},
            {"x": -610, "y": 0,    "w": 25, "h": 1240},
            {"x":  610, "y": 0,    "w": 25, "h": 1240},
        ]

        npcs = [
            {"name": "Finch",  "x": -180, "y": -250, "color": (0.1, 0.7, 0.2)},
            {"name": "Hannah", "x": -250, "y": -180, "color": (0.55, 0.15, 0.95)}
        ]

        enemies = [
            {"x":  80, "y":  40, "hp": 50, "cd": 0, "speed": 45},
            {"x": 160, "y": 170, "hp": 50, "cd": 0, "speed": 45}
        ]

        items = [{"kind": "relic", "x": 320, "y": 320, "taken": False}]

        objective = "Tutorial: defeat enemies, then take the relic with F."

        start_dialogue([
            "Vito: Finch, Hannah, stay close. We train together today.",
            "Hannah: Use WASD to move and left mouse to swing your sword.",
            "Finch: The legendary item is ahead. Let us clear the enemies first."
        ])

    elif level == 1:
        # Grid 900: city (y<0) + jungle (y>=0)
        player_x, player_y = 0, -820
        player_angle = 90
        player_speed = 4
        max_hp = 60
        hp = 60
        recovery_target = 60
        has_sword = False

        # Boundary walls
        walls = [
            {"x": 0,    "y": -910, "w": 1840, "h": 25},
            {"x": 0,    "y":  910, "w": 1840, "h": 25},
            {"x": -910, "y": 0,    "w": 25, "h": 1840},
            {"x":  910, "y": 0,    "w": 25, "h": 1840},
        ]

        npcs = [
            {"name": "Village NPC", "x": 0, "y": -600, "color": (0.2, 0.35, 1.0)}
        ]

        # City: 2 energy potions + sword  |  Jungle: 1 energy potion
        items = [
            {"kind": "energy", "x": -300, "y": -200, "taken": False, "min_stage": 1},
            {"kind": "energy", "x":  350, "y": -350, "taken": False, "min_stage": 1},
            {"kind": "energy", "x": -200, "y":  350, "taken": False, "min_stage": 1},
            {"kind": "sword",  "x":  500, "y": -500, "taken": False, "min_stage": 2},
        ]

        # City guards (stage 1) + Jungle enemies (stage 2)
        enemies = [
            {"x": -450, "y": -250, "hp": 50, "cd": 0, "speed": 45, "min_stage": 1},
            {"x":  400, "y": -150, "hp": 50, "cd": 0, "speed": 45, "min_stage": 1},
            {"x": -300, "y":  200, "hp": 55, "cd": 0, "speed": 48, "min_stage": 2},
            {"x":  250, "y":  300, "hp": 55, "cd": 0, "speed": 48, "min_stage": 2},
            {"x": -100, "y":  600, "hp": 55, "cd": 0, "speed": 48, "min_stage": 2},
            {"x":  500, "y":  500, "hp": 55, "cd": 0, "speed": 48, "min_stage": 2},
        ]

        objective = "Talk to the village NPC with F."

        start_dialogue([
            "Vito survived, but Finch escaped.",
            "Because of the injury, Vito now moves slower and has reduced max HP.",
            "Find help in the village (south). The jungle lies to the north."
        ])

    elif level == 2:
        # Grid 800: S-snake dungeon, 5 turns, narrow corridors (~250px gaps)
        player_x, player_y = -700, -700
        player_angle = 45
        player_speed = 8
        max_hp = 60
        hp = 60
        recovery_target = 60
        has_sword = True

        # Path: start bottom-left, snake right→up→left→up→right→up to Finch
        # D1 y=-480: gap RIGHT  x=560..810  (corridor right side)
        # D2 y=-200: gap LEFT   x=-810..-560 (corridor left side)
        # D3 y= 60:  gap RIGHT  x=560..810
        # D4 y= 340: gap LEFT   x=-810..-560
        # D5 y= 590: gap RIGHT  x=350..810  (wider to reach Finch at 640,700)
        walls = [
            # Outer boundary
            {"x":    0, "y": -810, "w": 1640, "h": 25},
            {"x":    0, "y":  810, "w": 1640, "h": 25},
            {"x": -810, "y":    0, "w": 25,   "h": 1640},
            {"x":  810, "y":    0, "w": 25,   "h": 1640},
            # D1: y=-480, wall covers x=-810..560, gap x=560..810
            {"x": -125, "y": -480, "w": 1370, "h": 25},
            # D2: y=-200, wall covers x=-560..810, gap x=-810..-560
            {"x":  125, "y": -200, "w": 1370, "h": 25},
            # D3: y=60,  wall covers x=-810..560, gap x=560..810
            {"x": -125, "y":   60, "w": 1370, "h": 25},
            # D4: y=340, wall covers x=-560..810, gap x=-810..-560
            {"x":  125, "y":  340, "w": 1370, "h": 25},
            # D5: y=590, wall covers x=-810..350, gap x=350..810
            {"x": -230, "y":  590, "w": 1160, "h": 25},
        ]

        traps = [
            # Section 1 (y<-480): in the wide bottom, near the gap approach
            {"x":  620, "y": -680, "size": 38},
            {"x":  680, "y": -600, "size": 38},
            # Section 2 (right channel, -480<y<-200): tight corridor x=560..810
            {"x":  660, "y": -390, "size": 38},
            {"x":  620, "y": -310, "size": 38},
            # Left gap approach for D2
            {"x": -650, "y": -230, "size": 38},
            # Section 3 (left channel, -200<y<60): tight corridor x=-810..-560
            {"x": -650, "y":  -90, "size": 38},
            {"x": -620, "y":  -20, "size": 38},
            # Right gap approach for D3
            {"x":  640, "y":   30, "size": 38},
            # Section 4 (right channel, 60<y<340): tight corridor x=560..810
            {"x":  680, "y":  160, "size": 38},
            {"x":  640, "y":  250, "size": 38},
            # Left gap approach for D4
            {"x": -640, "y":  310, "size": 38},
            # Section 5 (left channel, 340<y<590): tight corridor x=-810..-560
            {"x": -660, "y":  430, "size": 38},
            {"x": -620, "y":  520, "size": 38},
            # Right gap approach for D5
            {"x":  500, "y":  565, "size": 38},
        ]

        items = [
            {"kind": "maxhp", "x":  680, "y": -550, "taken": False},
            {"kind": "maxhp", "x": -680, "y":  -60, "taken": False},
            {"kind": "maxhp", "x":  680, "y":  200, "taken": False},
        ]

        enemies = [
            # Bottom wide section
            {"x": -200, "y": -650, "hp": 65, "cd": 0, "speed": 42},
            {"x":  200, "y": -650, "hp": 65, "cd": 0, "speed": 42},
            # Right channel 1
            {"x":  680, "y": -340, "hp": 65, "cd": 0, "speed": 42},
            # Left channel
            {"x": -680, "y":  -80, "hp": 65, "cd": 0, "speed": 42},
            # Right channel 2
            {"x":  680, "y":  200, "hp": 70, "cd": 0, "speed": 45},
            # Left channel 2
            {"x": -680, "y":  460, "hp": 70, "cd": 0, "speed": 45},
            # Upper section near Finch
            {"x":  500, "y":  720, "hp": 70, "cd": 0, "speed": 45},
            {"x":  400, "y":  720, "hp": 70, "cd": 0, "speed": 45},
        ]

        npcs = [
            {"name": "Finch", "x": 640, "y": 720, "color": (0.1, 0.7, 0.2)}
        ]

        objective = "Find green potions to restore max HP, then confront Finch."

        start_dialogue([
            "Vito: Finch is hiding at the end of this dungeon.",
            "There are traps here. Walking into red tiles reduces HP.",
            "Follow the only path. Green potions restore Vito's maximum HP."
        ])

    elif level == 3:
        player_x, player_y = -500, -500
        player_angle = 45
        player_speed = 8
        max_hp = 100
        hp = 100
        recovery_target = 100
        has_sword = True

        walls = [
            {"x":    0, "y": -660, "w": 1340, "h": 25},
            {"x":    0, "y":  660, "w": 1340, "h": 25},
            {"x": -660, "y":    0, "w": 25, "h": 1340},
            {"x":  660, "y":    0, "w": 25, "h": 1340},
        ]

        traps = [
            # Pattern A corners
            {"x": -480, "y":  480, "size": 55},
            {"x": -380, "y":  480, "size": 55},
            {"x": -480, "y":  380, "size": 55},
            # Pattern B corners
            {"x":  480, "y":  480, "size": 55},
            {"x":  380, "y":  480, "size": 55},
            {"x":  480, "y":  380, "size": 55},
            # Pattern C corners
            {"x": -480, "y": -480, "size": 55},
            {"x": -380, "y": -480, "size": 55},
            {"x": -480, "y": -380, "size": 55},
            # Pattern D corners
            {"x":  480, "y": -480, "size": 55},
            {"x":  380, "y": -480, "size": 55},
            {"x":  480, "y": -380, "size": 55},
        ]

        boss = {"x": 250, "y": 250, "hp": 260, "max_hp": 260, "cd": 0, "shoot_cd": 0}

        objective = "Defeat Finch. Cheat C: move near boss to auto damage."

        start_dialogue([
            "Finch: You still followed me?",
            "Vito: This ends now.",
            "Tip: Normal mode needs sword swings. Cheat mode increases damage but you must still move."
        ])

    elif level == 4:
        player_x, player_y = 0, -360
        player_angle = 90
        player_speed = 2         # slow cinematic walk
        max_hp = 100
        hp = 100
        recovery_target = 100
        has_sword = True          # Vito still carries sword

        walls = [
            {"x":    0, "y": -610, "w": 1240, "h": 25},
            {"x":    0, "y":  610, "w": 1240, "h": 25},
            {"x": -610, "y":    0, "w": 25, "h": 1240},
            {"x":  610, "y":    0, "w": 25, "h": 1240},
        ]

        npcs = [
            {"name": "Hannah", "x": 0, "y": 160, "color": (0.55, 0.15, 0.95)}
        ]

        items = [{"kind": "relic", "x": 0, "y": 160, "taken": True}]  # relic starts hidden

        objective = "Walk slowly toward Hannah."


# =========================================================
# Game math and logic
# =========================================================
def distance(x1, y1, x2, y2):
    # Correct distance formula
    return math.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)


def angle_difference(a, b):
    return (a - b + 180) % 360 - 180


def active_enemies():
    arr = []
    for e in enemies:
        if e["hp"] > 0 and e.get("min_stage", 0) <= level_stage:
            arr.append(e)
    return arr


def is_wall_collision(nx, ny):
    g = current_grid()
    if nx < -g + 20 or nx > g - 20:
        return True
    if ny < -g + 20 or ny > g - 20:
        return True

    for w in walls:
        if abs(nx - w["x"]) < w["w"] / 2 + 18 and abs(ny - w["y"]) < w["h"] / 2 + 18:
            return True

    return False


def move_player(dx, dy):
    global player_x, player_y, player_moved_timer

    nx = player_x + dx
    ny = player_y + dy

    if not is_wall_collision(nx, ny):
        player_x = nx
        player_y = ny
        player_moved_timer = 0.35


# [FEATURE 2] Returns "Press F" hint when player is within range of an item or NPC.
def nearby_prompt():
    if dialogue_active:
        return ""

    for it in items:
        if it.get("taken", False):
            continue
        if it.get("min_stage", 0) > level_stage:
            continue
        if distance(player_x, player_y, it["x"], it["y"]) < 70:
            return "Press F to interact with item"

    for n in npcs:
        if distance(player_x, player_y, n["x"], n["y"]) < 90:
            return "Press F to talk/interact"

    return ""


def collect_count(kind):
    c = 0
    for it in items:
        if it["kind"] == kind and it.get("taken", False):
            c += 1
    return c


# [FEATURE 2] Handles F key: picks up items, talks to NPCs, triggers story events.
def try_interact():
    global objective, has_sword, player_speed, recovery_target
    global level_stage

    if dialogue_active or game_over:
        return

    # Epilogue: talk to Hannah
    if level == 4:
        for n in npcs:
            if n.get("name") == "Hannah" and hannah_visible:
                if distance(player_x, player_y, n["x"], n["y"]) < 100:
                    start_dialogue([
                        "The world becomes silent and white.",
                        "Purple flowers surround Vito.",
                        "Vito and Hannah stand face to face.",
                        "Hannah: Some endings are not meant to be understood.",
                        "Then Hannah vanishes."
                    ], "epilogue_end")
                    return
                else:
                    objective = "Walk closer to Hannah."
        return

    # Prologue relic
    if level == 0:
        for it in items:
            if it["kind"] == "relic" and not it["taken"]:
                if distance(player_x, player_y, it["x"], it["y"]) < 80:
                    if len(active_enemies()) > 0:
                        objective = "Defeat the tutorial enemies first."
                    else:
                        it["taken"] = True
                        start_dialogue([
                            "Vito: We found the legendary item.",
                            "Finch: Finally... the power is mine.",
                            "Hannah: Finch, what are you doing?",
                            "Finch betrays the group, kills Hannah, and injures Vito.",
                            "Finch escapes with the legendary item."
                        ], "prologue_end")
                    return

    # Level 1 NPC
    if level == 1:
        for n in npcs:
            if distance(player_x, player_y, n["x"], n["y"]) < 90:
                if level_stage == 0:
                    start_dialogue([
                        "Village NPC: You are badly hurt.",
                        "Village NPC: Collect the blue energy potions around town.",
                        "Village NPC: Come back after collecting all three."
                    ], "l1_npc1")
                    return

                elif level_stage == 1:
                    if collect_count("energy") >= 3:
                        start_dialogue([
                            "Village NPC: Good. Your body is stabilizing.",
                            "Village NPC: Now retrieve your sword from the wilderness."
                        ], "l1_npc2")
                    else:
                        objective = "Collect all 3 blue energy potions first."
                    return

    # Level 2 Finch
    if level == 2:
        for n in npcs:
            if distance(player_x, player_y, n["x"], n["y"]) < 100:
                if max_hp >= 95:
                    start_dialogue([
                        "Vito: Finch!",
                        "Finch: You recovered more than I expected.",
                        "Finch: But the legendary item is still mine.",
                        "Finch retreats deeper into the dungeon."
                    ], "l2_finch")
                else:
                    objective = "Recover more max HP before confronting Finch."
                return

    # Items
    for it in items:
        if it.get("taken", False):
            continue
        if it.get("min_stage", 0) > level_stage:
            continue

        if distance(player_x, player_y, it["x"], it["y"]) < 75:
            if it["kind"] == "energy":
                it["taken"] = True
                objective = "Energy potion collected: " + str(collect_count("energy")) + "/3"
                return

            elif it["kind"] == "sword":
                it["taken"] = True
                has_sword = True
                player_speed = 8
                objective = "Sword recovered. Defeat the wilderness enemies."
                return

            elif it["kind"] == "maxhp":
                it["taken"] = True
                recovery_target = min(100, recovery_target + 15)
                objective = "Max HP is slowly recovering..."
                return


# [FEATURE 1] Hit detection: checks range + facing angle to enemies and boss.
def sword_attack():
    global objective

    if not has_sword or dialogue_active or game_over:
        return

    hit = False

    for e in active_enemies():
        d = distance(player_x, player_y, e["x"], e["y"])
        ang = math.degrees(math.atan2(e["y"] - player_y, e["x"] - player_x))
        diff = abs(angle_difference(ang, player_angle))

        if d < 125 and diff < 70:
            dmg = 70 if cheat_mode else 35
            e["hp"] -= dmg
            hit = True

    if boss is not None and boss["hp"] > 0:
        d = distance(player_x, player_y, boss["x"], boss["y"])
        ang = math.degrees(math.atan2(boss["y"] - player_y, boss["x"] - player_x))
        diff = abs(angle_difference(ang, player_angle))

        if d < 145 and diff < 75:
            dmg = 80 if cheat_mode else 28
            boss["hp"] -= dmg
            hit = True

    if hit:
        objective = "Sword hit!"
    else:
        objective = "Sword missed. Face the enemy and stay close."


def update_game(dt):
    global hp, max_hp, recovery_target, sword_swing, trap_cooldown
    global game_over, objective, level_stage, player_moved_timer
    global sword_swinging, sword_swing_t, transition_active, transition_timer
    global anim_t, cheat_swing_cd, level_complete

    # Global animation timer (replaces glutGet)
    anim_t += dt

    # [FEATURE 1] Sword swing animation — sine arc drives sword_swing 0->1->0
    if sword_swinging:
        sword_swing_t += dt * 3.5
        sword_swing = math.sin(sword_swing_t * math.pi)
        if sword_swing_t >= 1.0:
            sword_swing = 0.0
            sword_swing_t = 0.0
            sword_swinging = False

    # [FEATURE 1] Cheat auto-swing: fires sword_attack() every 0.5 s automatically
    if cheat_mode and has_sword and not dialogue_active and not game_over:
        cheat_swing_cd -= dt
        if cheat_swing_cd <= 0 and not sword_swinging:
            targets = [e for e in active_enemies()] + ([boss] if boss and boss["hp"] > 0 else [])
            if targets:
                sword_swinging = True
                sword_swing_t = 0.0
                cheat_swing_cd = 0.5
                sword_attack()

    # [FEATURE 3] L3->L4 auto transition: 3-second countdown then set_level(4)
    if transition_active:
        transition_timer -= dt
        if transition_timer <= 0:
            transition_active = False
            set_level(4)
        return

    if player_moved_timer > 0:
        player_moved_timer -= dt

    # [FEATURE 6] Gradual max-HP recovery: rises 7 HP/s until recovery_target
    if max_hp < recovery_target:
        max_hp += dt * 7
        hp += dt * 7

        if max_hp > recovery_target:
            max_hp = recovery_target

        if hp > max_hp:
            hp = max_hp

    if game_over or dialogue_active or level == 4:
        return

    # [FEATURE 8] Trap damage: 10 HP per touch, 0.8 s cooldown
    if trap_cooldown > 0:
        trap_cooldown -= dt

    for t in traps:
        if distance(player_x, player_y, t["x"], t["y"]) < t["size"] / 2 + 15:
            if trap_cooldown <= 0:
                hp -= 10
                trap_cooldown = 0.8
                objective = "Trap hit! HP reduced."

    # Enemy movement and attacks  [FEATURE 9: ENEMY PATROL AI]
    # Enemies wander randomly when player is out of range (d >= 420).
    # They chase the player as soon as player steps within 420 units.
    PATROL_RANGE = 420   # units: beyond this, enemy patrols
    PATROL_SPEED = 0.55  # fraction of normal speed while patrolling
    GRID_BOUND   = current_grid() - 30  # stay inside the arena

    for e in active_enemies():
        e["cd"] -= dt
        d = distance(player_x, player_y, e["x"], e["y"])

        if d < PATROL_RANGE:
            # ── CHASE MODE: move straight toward player ───────────────
            if d > 45:
                dx = (player_x - e["x"]) / d
                dy = (player_y - e["y"]) / d
                e["x"] += dx * e["speed"] * dt
                e["y"] += dy * e["speed"] * dt
        else:
            # ── PATROL MODE: wander randomly ──────────────────────────
            # Initialise patrol keys if not yet set on this enemy
            if "ptimer" not in e:
                e["ptimer"] = 0.0
                angle = random.uniform(0, 2 * math.pi)
                e["pdx"] = math.cos(angle)
                e["pdy"] = math.sin(angle)

            # Count down; pick a new random direction when timer expires
            e["ptimer"] -= dt
            if e["ptimer"] <= 0:
                e["ptimer"] = random.uniform(1.5, 3.0)
                angle = random.uniform(0, 2 * math.pi)
                e["pdx"] = math.cos(angle)
                e["pdy"] = math.sin(angle)

            # Move in patrol direction
            spd = e["speed"] * PATROL_SPEED
            nx = e["x"] + e["pdx"] * spd * dt
            ny = e["y"] + e["pdy"] * spd * dt

            # Bounce off arena boundary: reverse the offending axis
            if nx < -GRID_BOUND or nx > GRID_BOUND:
                e["pdx"] *= -1
                nx = e["x"]
            if ny < -GRID_BOUND or ny > GRID_BOUND:
                e["pdy"] *= -1
                ny = e["y"]

            e["x"] = nx
            e["y"] = ny

        # Melee attack when touching player
        if d < 55 and e["cd"] <= 0:
            hp -= 8
            e["cd"] = 1.0
            objective = "Enemy attacked Vito!"

    # Boss logic
    if boss is not None and boss["hp"] > 0:
        boss["cd"] -= dt
        d = distance(player_x, player_y, boss["x"], boss["y"])

        if d > 80:
            dx = (player_x - boss["x"]) / d
            dy = (player_y - boss["y"]) / d

            boss["x"] += dx * 35 * dt
            boss["y"] += dy * 35 * dt

        if d < 90 and boss["cd"] <= 0:
            hp -= 12
            boss["cd"] = 1.0
            objective = "Finch attacked!"

        # [FEATURE 7] Proximity damage in cheat mode: 45 HP/s if Vito moves within 260 units
        if cheat_mode and player_moved_timer > 0 and d < 260:
            boss["hp"] -= 25 * dt
            objective = "Cheat damage active: keep moving near Finch."

        if boss["hp"] <= 0 and not level_complete and not dialogue_active:
            pass  # handled below

        # [FEATURE 5] Boss fires one bullet every 2 s when player is within 500 units
        boss["shoot_cd"] -= dt
        if boss["shoot_cd"] <= 0 and d < 500 and boss["hp"] > 0:
            boss["shoot_cd"] = 2.0  # fire every 2 seconds
            if d > 1:
                spd = BULLET_SPEED
                bx = (player_x - boss["x"]) / d
                by = (player_y - boss["y"]) / d
                boss_bullets.append({
                    "x": boss["x"], "y": boss["y"],
                    "dx": bx * spd, "dy": by * spd,
                    "dist": 0.0
                })

    # Boss death — checked outside hp>0 guard so sword_attack kills register
    if boss is not None and boss["hp"] <= 0 and not level_complete and not dialogue_active:
        level_complete = True
        boss_bullets.clear()
        start_dialogue([
            "Finch: Impossible...",
            "Vito defeats Finch and ends the pursuit.",
            "The legendary item falls silent."
        ], "l3_end")

    # [FEATURE 5] Bullet movement + hit check. Despawn after 650 units or on contact.
    for b in boss_bullets[:]:
        b["x"] += b["dx"] * dt
        b["y"] += b["dy"] * dt
        b["dist"] += math.sqrt(b["dx"]**2 + b["dy"]**2) * dt
        hit_player = distance(b["x"], b["y"], player_x, player_y) < 22
        if hit_player:
            hp -= 15
            objective = "Finch's bullet hit you!"
            boss_bullets.remove(b)
        elif b["dist"] >= BULLET_MAX_DIST:
            boss_bullets.remove(b)

    # Level 1 completion after sword fight
    if level == 1 and level_stage == 2 and has_sword:
        if len(active_enemies()) == 0:
            level_stage = 3
            start_dialogue([
                "Vito grips the sword again.",
                "His movement returns to normal.",
                "Now he is ready to enter Finch's dungeon."
            ], "l1_finish")

    # Level 2 objective update
    if level == 2:
        if collect_count("maxhp") >= 3 and max_hp >= 95:
            objective = "Max HP restored. Find Finch and press F."

    # Death check
    if hp <= 0:
        hp = 0
        game_over = True
        objective = "Vito has fallen. Press R to restart."


# =========================================================
# Required draw_shapes function
# =========================================================
def draw_shapes():
    draw_scene()


# =========================================================
# Keyboard controls
# =========================================================
def keyboardListener(key, x, y):
    global player_angle, cheat_mode, level, sword_swing, camera_mode
    global dialogue_index, relic_in_hannah_hand, hannah_visible

    key = key.lower()

    if dialogue_active:  # [FEATURE 4] SPACE advances chat box lines
        if key == b' ':
            dialogue_index += 1
            # Epilogue special triggers based on which line is now shown
            if level == 4:
                if dialogue_index == 3:   # now showing "Hannah: Some endings..."
                    relic_in_hannah_hand = True
                if dialogue_index == 4:   # now showing "Then Hannah vanishes."
                    hannah_visible = False
                    relic_in_hannah_hand = False
            if dialogue_index >= len(dialogue_lines):
                finish_dialogue()
        return

    if key == b'r':
        set_level(level)
        return

    if game_over:
        return

    if key == b'c':
        cheat_mode = not cheat_mode
        return

    if key == b'v':
        camera_mode = "first" if camera_mode == "third" else "third"
        return

    if key == b'y':  # [FEATURE 3] Y key: manual next-level trigger
        if level_complete and level < 4:
            set_level(level + 1)
        return

    if key == b'f':  # [FEATURE 2] F key: interact with nearby item or NPC
        try_interact()
        return

    rad = math.radians(player_angle)
    speed = player_speed

    if key == b'w':
        move_player(math.cos(rad) * speed, math.sin(rad) * speed)

    elif key == b's':
        move_player(-math.cos(rad) * speed, -math.sin(rad) * speed)

    elif key == b'a':
        move_player(-math.sin(rad) * speed, math.cos(rad) * speed)

    elif key == b'd':
        move_player(math.sin(rad) * speed, -math.cos(rad) * speed)


# =========================================================
# Special arrow key controls
# =========================================================
def specialKeyListener(key, x, y):
    global player_angle, camera_pos

    # Turn camera/player left
    if key == GLUT_KEY_LEFT:
        player_angle += 4

    # Turn camera/player right
    if key == GLUT_KEY_RIGHT:
        player_angle -= 4

    # Optional camera height variable change from template
    x, y, z = camera_pos

    if key == GLUT_KEY_UP:
        z += 5

    if key == GLUT_KEY_DOWN:
        z -= 5

    camera_pos = (x, y, z)


# =========================================================
# Mouse controls
# =========================================================
def mouseListener(button, state, x, y):
    global sword_swinging, sword_swing_t

    if button == GLUT_LEFT_BUTTON and state == GLUT_DOWN:
        if not sword_swinging:
            sword_swinging = True
            sword_swing_t = 0.0
        sword_attack()


# =========================================================
# Camera
# =========================================================
def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(75, 1.25, 0.1, 3000)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    rad = math.radians(player_angle)

    if camera_mode == "first":
        # First-person: eyes at head height
        eye_x = player_x
        eye_y = player_y
        eye_z = 70
        look_x = player_x + math.cos(rad) * 200
        look_y = player_y + math.sin(rad) * 200
        look_z = 60
        gluLookAt(eye_x, eye_y, eye_z, look_x, look_y, look_z, 0, 0, 1)
    else:
        # Third-person: behind and above
        cam_dist = 210
        cam_height = 300
        cam_x = player_x - math.cos(rad) * cam_dist
        cam_y = player_y - math.sin(rad) * cam_dist
        cam_z = cam_height
        look_x = player_x + math.cos(rad) * 80
        look_y = player_y + math.sin(rad) * 80
        look_z = 45
        gluLookAt(cam_x, cam_y, cam_z, look_x, look_y, look_z, 0, 0, 1)


# =========================================================
# Idle update
# =========================================================
def idle():
    global last_time

    now = time.time()

    if last_time == 0:
        last_time = now

    dt = now - last_time

    if dt > 0.05:
        dt = 0.05

    last_time = now

    update_game(dt)
    glutPostRedisplay()


# =========================================================
# Main display function
# =========================================================
def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)

    # Sky background drawn as a fullscreen 2D quad (replaces glClearColor)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glColor3f(0.52, 0.80, 0.92)
    glBegin(GL_QUADS)
    glVertex3f(0,    0,    0)
    glVertex3f(1000, 0,    0)
    glVertex3f(1000, 800,  0)
    glVertex3f(0,    800,  0)
    glEnd()
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glClear(GL_DEPTH_BUFFER_BIT)

    setupCamera()

    glPointSize(10)
    glBegin(GL_POINTS)
    glColor3f(1, 1, 0)
    g = current_grid()
    glVertex3f(-g, g, 0)
    glEnd()

    draw_shapes()

    # Clear depth before 2D so HUD quads always pass depth test
    glClear(GL_DEPTH_BUFFER_BIT)

    draw_hud()
    draw_dialogue_overlay()

    # Fade-to-white overlay for L3 -> L4 transition (solid, no blend)
    if transition_active:
        frac = 1.0 - max(0.0, transition_timer / 3.0)
        if frac > 0.5:  # show solid white in second half
            begin_2d()
            draw_rect_2d(0, 0, 1000, 800, (1, 1, 1))
            end_2d()

    glutSwapBuffers()


# =========================================================
# Main function
# =========================================================
def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Minecraft Coated Narrative Sword Game - CSE423")

    glEnable(GL_DEPTH_TEST)

    set_level(0)

    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()


if __name__ == "__main__":
    main()