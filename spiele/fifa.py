from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController

app = Ursina()

# Blockarten: Name und Farbe
BLOCKS = [
    ("Gras", color.hex("#5aa83c")),
    ("Erde", color.hex("#8b5a2b")),
    ("Stein", color.hex("#8a8a8a")),
    ("Holz", color.hex("#a0703c")),
    ("Blätter", color.hex("#2e7d32")),
    ("Ziegel", color.hex("#b04a3a")),
]
GRAS, ERDE, STEIN, HOLZ, BLAETTER, ZIEGEL = range(6)

SIZE = 20       # Breite der Welt
REACH = 8       # Reichweite zum Bauen
world = {}      # Position -> Block
selected = GRAS


def add_block(pos, kind):
    pos = tuple(round(v) for v in pos)
    if pos in world:
        return
    world[pos] = Entity(
        model="cube",
        texture="white_cube",
        color=BLOCKS[kind][1],
        position=pos,
        collider="box",
    )


def remove_block(block):
    pos = tuple(round(v) for v in block.position)
    if pos[1] < 0:      # unterste Schicht bleibt, damit man nicht durchfällt
        return
    world.pop(pos, None)
    destroy(block)


def build_tree(x, y, z):
    for h in range(4):
        add_block((x, y + h, z), HOLZ)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            add_block((x + dx, y + 3, z + dz), BLAETTER)
            add_block((x + dx, y + 4, z + dz), BLAETTER)
    add_block((x, y + 5, z), BLAETTER)


def build_house(x, y, z):
    for dx in range(5):
        for dz in range(5):
            wall = dx in (0, 4) or dz in (0, 4)
            for h in range(3):
                door = dx == 2 and dz == 0 and h < 2
                if wall and not door:
                    add_block((x + dx, y + h, z + dz), ZIEGEL)
            add_block((x + dx, y + 3, z + dz), HOLZ)


# Boden erzeugen
for x in range(SIZE):
    for z in range(SIZE):
        add_block((x, -1, z), STEIN)
        add_block((x, 0, z), GRAS)

build_tree(4, 1, 14)
build_tree(16, 1, 15)
build_house(11, 1, 11)

Sky()
player = FirstPersonController(position=(8, 2, 4))

Text(
    text="WASD laufen | Leertaste springen | Linksklick abbauen | Rechtsklick setzen\n"
         "1-6 Block wählen | T Baum | H Haus | Esc beenden",
    position=(-0.85, 0.47),
    scale=0.9,
)
block_text = Text(text="Block: Gras", position=(-0.85, -0.43), scale=1.4)


def input(key):
    global selected

    if key == "escape":
        application.quit()

    if key in ("1", "2", "3", "4", "5", "6"):
        selected = int(key) - 1
        block_text.text = "Block: " + BLOCKS[selected][0]

    target = mouse.hovered_entity
    if target is None or distance(camera.world_position, target.position) > REACH:
        return

    if key == "left mouse down":
        remove_block(target)
    elif key == "right mouse down":
        pos = target.position + mouse.normal
        # nicht in den Spieler hineinbauen
        inside = (abs(pos.x - player.x) < 0.9 and abs(pos.z - player.z) < 0.9
                  and player.y - 0.5 < pos.y < player.y + 2)
        if not inside:
            add_block(pos, selected)
    elif key in ("t", "h"):
        x, y, z = (round(v) for v in target.position + Vec3(0, 1, 0))
        if key == "t":
            build_tree(x, y, z)
        else:
            build_house(x, y, z)


def update():
    if player.y < -20:      # runtergefallen: zurück an den Start
        player.position = (8, 2, 4)


app.run()