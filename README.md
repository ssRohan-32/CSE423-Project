# Vortex Slayer (CSE423 Project)

A Minecraft-styled 3D narrative sword-combat game built in Python with PyOpenGL for CSE423.

## About the Game

**Vortex Slayer** is a story-driven action adventure structured across a prologue, three core levels, and an epilogue. You play as **Vito**, fighting alongside **Finch** and **Hannah** before a sudden betrayal leaves Hannah dead, Vito injured with reduced maximum health, and Finch fleeing with a legendary relic. Across the chapters, you recover your strength, explore a village and trapped dungeon mazes, battle patrolling enemies, and confront Finch in a final boss fight.

### Story Chapters
- **Prologue: Betrayal** — Tutorial combat alongside Finch and Hannah, ending in Finch's betrayal.
- **Level 1: Village Recovery** — Explore the village, gather energy potions, and reclaim a sword to restore movement speed.
- **Level 2: Dungeon** — Navigate a trapped maze, fight patrolling guards, and gradually recover lost max HP.
- **Level 3: Final Pursuit** — Face Finch in a trapped boss arena with ranged projectile attacks, followed by a fade-to-white transition.
- **Epilogue: Purple Flowers** — A surreal resolution where Hannah briefly reappears before vanishing.

## Key Features
- **3D & First-Person Sword Combat:** Animated 3D sword swing in third-person (`V` to toggle) and a 2D blade overlay in first-person, with angle- and range-based hit detection.
- **Narrative Dialogue System:** Bottom-screen dialogue box with story progression triggers (`SPACE` to advance).
- **Gradual Max-HP Recovery:** Green potions raise a recovery target that restores max HP and current HP over time rather than healing instantly.
- **Enemy Patrol & Chase AI:** Enemies wander within arena bounds and switch to chasing when the player enters detection range.
- **Traps & Boss Projectiles:** Timed damage traps and a boss fight featuring glowing ranged projectiles.
- **Interactive Prompts & Cheat Mode:** Proximity-based interaction hints (`F`), level switching (`Y` when completed), and a toggleable cheat mode (`C`).

## Tech Used
- **Language:** Python 3
- **Graphics & Windowing:** PyOpenGL (`OpenGL.GL`, `OpenGL.GLU`, `OpenGL.GLUT`)
  - Immediate-mode 3D rendering (`glBegin`/`glEnd`, `glutSolidCube`, `gluSphere`, `gluCylinder`) with block-style character and environment geometry
  - Dual projection setup: perspective 3D scene (`gluPerspective`, `gluLookAt`) and 2D HUD/dialogue/weapon overlays (`gluOrtho2D`)
  - Double-buffered RGB display with depth buffering (`GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH`)
- **Standard Library:** `math`, `random`, `time`

## Controls
- `W` / `A` / `S` / `D` — Move
- `Left` / `Right` Arrow — Turn player/camera
- `Up` / `Down` Arrow — Adjust third-person camera height
- `Left Click` — Swing sword / attack
- `F` — Interact with nearby NPCs or pick up items
- `SPACE` — Advance dialogue
- `V` — Toggle between third-person and first-person camera
- `Y` — Proceed to the next level once the current level is complete
- `C` — Toggle cheat mode
- `R` — Restart current level

## Running the Game

Install PyOpenGL (and FreeGLUT if required on your platform) and run [test.py](test.py):

```bash
pip install PyOpenGL PyOpenGL_accelerate
python test.py
```
