from functools import lru_cache
import math
import random
from math import floor


from ursina import *

from netz import Net, my_ip

# vor dem Öffnen des Fensters fragen
address = input("IP vom Gastgeber (leer lassen = selbst Gastgeber): ").strip()
net = Net(address)
if net.is_host:
    print("Andere treten mit dieser IP bei:", my_ip())

app = Ursina()
scenery = Entity()  # Welt und Zombies, wird nachts dunkel

CHUNK = 8       # Breite eines Welt-Stücks (Chunk)
RADIUS = 4      # Sichtweite in Chunks (kleiner stellen, wenn es ruckelt)
BOTTOM = -20    # Grundgestein, tiefer geht es nicht

GRAS, ERDE, STEIN, HOLZ, BLAETTER, ZIEGEL, KOHLE, EISEN, GOLD, DIAMANT, GRUND, SAND = range(12)
NAMES = ["Gras", "Erde", "Stein", "Holz", "Blätter", "Ziegel", "Kohle",
         "Eisen", "Gold", "Diamant", "Grundgestein", "Sand"]
HEX = ["#5aa83c", "#8b5a2b", "#8a8a8a", "#a0703c", "#2e7d32", "#b04a3a",
       "#333333", "#d8a985", "#f5d033", "#3fe0e8", "#1a1a1a", "#e3d59a"]
COLORS = [color.hex(h) for h in HEX]

edits = {}      # alles, was du abgebaut (None) oder gesetzt hast
chunks = {}     # geladene Chunks
inventory = {}  # gesammelte Blöcke
selected = GRAS


# ---------- Welt erzeugen ----------
def rand(x, y, z):
    """Zufallszahl 0..1, für dieselbe Stelle immer gleich."""
    n = (x * 374761393 + y * 668265263 + z * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) / 0xFFFFFFFF


def noise(x, z, scale):
    x, z = x / scale, z / scale
    x0, z0 = floor(x), floor(z)
    tx, tz = x - x0, z - z0
    tx, tz = tx * tx * (3 - 2 * tx), tz * tz * (3 - 2 * tz)
    a = lerp(rand(x0, 7, z0), rand(x0 + 1, 7, z0), tx)
    b = lerp(rand(x0, 7, z0 + 1), rand(x0 + 1, 7, z0 + 1), tx)
    return lerp(a, b, tz)


@lru_cache(maxsize=200000)
def height(x, z):
    return int(noise(x, z, 24) * 10 + noise(x, z, 7) * 3) - 4


@lru_cache(maxsize=200000)
def is_tree(x, z):
    return height(x, z) >= 0 and rand(x, 99, z) < 0.015


def generated(x, y, z):
    if y <= BOTTOM:
        return GRUND
    h = height(x, z)
    if y > h:
        if y > h + 7:
            return None
        if is_tree(x, z) and y <= h + 4:
            return HOLZ
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                if is_tree(x + dx, z + dz):
                    top = height(x + dx, z + dz)
                    if top + 4 <= y <= top + 5:
                        return BLAETTER
        return None
    if y == h:
        return SAND if h < 0 else GRAS
    if y > h - 3:
        return ERDE
    r = rand(x, y, z)
    if y < -12 and r < 0.01:
        return DIAMANT
    if y < -9 and r < 0.025:
        return GOLD
    if y < -5 and r < 0.05:
        return EISEN
    if r < 0.09:
        return KOHLE
    return STEIN


def get(x, y, z):
    if (x, y, z) in edits:
        return edits[(x, y, z)]
    return generated(x, y, z)


# ---------- Chunks zeichnen ----------
h5 = 0.5
FACES = [  # Nachbar, Helligkeit, 4 Ecken
    ((0, 1, 0), 1.0, [(-h5, h5, -h5), (h5, h5, -h5), (h5, h5, h5), (-h5, h5, h5)]),
    ((0, -1, 0), 0.5, [(-h5, -h5, -h5), (h5, -h5, -h5), (h5, -h5, h5), (-h5, -h5, h5)]),
    ((1, 0, 0), 0.8, [(h5, -h5, -h5), (h5, -h5, h5), (h5, h5, h5), (h5, h5, -h5)]),
    ((-1, 0, 0), 0.8, [(-h5, -h5, -h5), (-h5, -h5, h5), (-h5, h5, h5), (-h5, h5, -h5)]),
    ((0, 0, 1), 0.65, [(-h5, -h5, h5), (h5, -h5, h5), (h5, h5, h5), (-h5, h5, h5)]),
    ((0, 0, -1), 0.65, [(-h5, -h5, -h5), (h5, -h5, -h5), (h5, h5, -h5), (-h5, h5, -h5)]),
]


def build_chunk(cx, cz):
    verts, tris, cols = [], [], []
    top = {}
    for (x, y, z), kind in edits.items():
        if kind is not None:
            top[(x, z)] = max(y, top.get((x, z), y))
    for x in range(cx * CHUNK, (cx + 1) * CHUNK):
        for z in range(cz * CHUNK, (cz + 1) * CHUNK):
            highest = max(height(x, z) + 7, top.get((x, z), BOTTOM))
            for y in range(BOTTOM, highest + 1):
                kind = get(x, y, z)
                if kind is None:
                    continue
                c = COLORS[kind]
                vary = 0.9 + rand(x, y + 500, z) * 0.15
                for (dx, dy, dz), light, corners in FACES:
                    if y + dy < BOTTOM or get(x + dx, y + dy, z + dz) is not None:
                        continue
                    i = len(verts)
                    verts += [(x + a, y + b, z + d) for a, b, d in corners]
                    tris += [i, i + 1, i + 2, i, i + 2, i + 3]
                    s = light * vary
                    cols += [color.Color(c[0] * s, c[1] * s, c[2] * s, 1)] * 4

    if (cx, cz) in chunks:
        destroy(chunks[(cx, cz)])
    mesh = Mesh(vertices=verts, triangles=tris, colors=cols, mode="triangle")
    chunks[(cx, cz)] = Entity(parent=scenery, model=mesh, double_sided=True)


def refresh(x, z):
    """Zeichnet den Chunk (und Nachbarn am Rand) neu."""
    keys = {((x + dx) // CHUNK, (z + dz) // CHUNK)
            for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
    for key in keys:
        if key in chunks:
            build_chunk(*key)


def load_chunks(limit=1):
    px, pz = floor(player.x) // CHUNK, floor(player.z) // CHUNK
    missing = [(px + dx, pz + dz)
               for dx in range(-RADIUS, RADIUS + 1)
               for dz in range(-RADIUS, RADIUS + 1)
               if (px + dx, pz + dz) not in chunks]
    missing.sort(key=lambda k: (k[0] - px) ** 2 + (k[1] - pz) ** 2)
    for key in missing[:limit]:
        build_chunk(*key)
    for key in list(chunks):
        if max(abs(key[0] - px), abs(key[1] - pz)) > RADIUS + 1:
            destroy(chunks.pop(key))


# ---------- Spieler ----------
player = Entity(position=(0, height(0, 0) + 6, 0))
camera.parent = player
camera.position = (0, 1.6, 0)
camera.rotation = (0, 0, 0)
camera.fov = 85
mouse.locked = True
speed_y = 0


def cell(v):
    return floor(v + 0.5)


def collides(x, y, z):
    return any(get(cell(x + dx), cell(y + dy), cell(z + dz)) is not None
               for dx in (-0.3, 0.3)
               for dy in (0.01, 0.9, 1.7)
               for dz in (-0.3, 0.3))


# ---------- Tag und Nacht, Zombies, Waffen ----------
DAY = 120       # Sekunden Tag
NIGHT = 90      # Sekunden Nacht
clock = 10
health = 10
weapon = None   # None = bauen, sonst "Schwert" oder "Bogen"
cooldown = 0
spawn_timer = 0
zombies = []
arrows = []


def is_night():
    return clock % (DAY + NIGHT) >= DAY


def update_sky(dt):
    global clock
    clock += dt
    t = clock % (DAY + NIGHT)
    # 1 = Tag, 0 = Nacht, mit 10 Sekunden Dämmerung
    light = clamp(min((DAY - t) / 10, t / 10), 0, 1)
    b = 0.3 + 0.7 * light
    scenery.setColorScale(b, b, b, 1)
    window.color = color.Color(0.02 + 0.5 * light, 0.03 + 0.75 * light, 0.1 + 0.85 * light, 1)


def make_zombie(x, y, z):
    zombie = Entity(parent=scenery, position=(x, y, z))
    zombie.hp, zombie.speed_y, zombie.wait = 3, 0, 0
    green, blue, pants = color.hex("#4e8f3a"), color.hex("#2f7f8f"), color.hex("#3b3b7a")
    parts = [((0, 0.35, 0), (0.5, 0.7, 0.3), pants),
             ((0, 1.05, 0), (0.6, 0.7, 0.35), blue),
             ((0, 1.65, 0), (0.5, 0.5, 0.5), green),
             ((-0.4, 1.25, 0.35), (0.2, 0.2, 0.7), green),
             ((0.4, 1.25, 0.35), (0.2, 0.2, 0.7), green),
             ((-0.12, 1.72, 0.26), (0.1, 0.08, 0.02), color.black),
             ((0.12, 1.72, 0.26), (0.1, 0.08, 0.02), color.black)]
    for pos, size, col in parts:
        Entity(parent=zombie, model="cube", position=pos, scale=size, color=col)
    zombies.append(zombie)


def spawn_zombie():
    x = cell(player.x) + random.choice((-1, 1)) * random.randint(6, 16)
    z = cell(player.z) + random.randint(-16, 16)
    for y in range(cell(player.y) + 10, BOTTOM, -1):
        if get(x, y, z) is not None:
            if get(x, y + 1, z) is None and get(x, y + 2, z) is None:
                make_zombie(x, y + 0.5, z)
            return


def remove_zombie(zombie):
    zombies.remove(zombie)
    destroy(zombie)


def hurt_zombie(zombie, damage, direction):
    zombie.hp -= damage
    push = Vec3(direction.x, 0, direction.z).normalized() * 0.8
    if not collides(zombie.x + push.x, zombie.y, zombie.z + push.z):
        zombie.x += push.x
        zombie.z += push.z
    if zombie.hp <= 0:
        inventory_add("Zombies besiegt")
        remove_zombie(zombie)


def inventory_add(name):
    inventory[name] = inventory.get(name, 0) + 1
    show_info()


def update_zombies(dt):
    global spawn_timer, health
    if not is_night():
        for zombie in zombies[:]:       # bei Tagesanbruch verschwinden sie
            remove_zombie(zombie)
        return

    spawn_timer -= dt
    if spawn_timer <= 0 and len(zombies) < 6:
        spawn_zombie()
        spawn_timer = 4

    for z in zombies[:]:
        to_player = Vec3(player.x - z.x, 0, player.z - z.z)
        dist = to_player.length()
        if dist > 45:
            remove_zombie(z)
            continue
        z.wait -= dt
        grounded = collides(z.x, z.y - 0.05, z.z)
        if dist > 0.9:
            d = to_player.normalized()
            z.rotation_y = math.degrees(math.atan2(d.x, d.z))
            nx, nz = z.x + d.x * 2 * dt, z.z + d.z * 2 * dt
            if not collides(nx, z.y, nz):
                z.x, z.z = nx, nz
            elif grounded:
                z.speed_y = 8           # über Blöcke springen
        elif abs(player.y - z.y) < 1.5 and z.wait <= 0:
            health -= 1
            z.wait = 1
            if health <= 0:
                respawn()
                return
            show_info()

        z.speed_y = max(z.speed_y - 25 * dt, -20)
        if not collides(z.x, z.y + z.speed_y * dt, z.z):
            z.y += z.speed_y * dt
        else:
            if z.speed_y < 0:
                z.y = cell(z.y + z.speed_y * dt) + 0.5
            z.speed_y = 0


def respawn():
    global health, speed_y
    health, speed_y = 10, 0
    for zombie in zombies[:]:
        remove_zombie(zombie)
    y = height(0, 0) + 1
    while collides(0, y, 0):
        y += 1
    player.position = (0, y, 0)
    show_info()


def attack():
    global cooldown
    if cooldown > 0:
        return
    cooldown = 0.4
    start, direction = camera.world_position, camera.forward
    if weapon == "Bogen":
        arrow = Entity(model="cube", color=color.hex("#c9a36a"), scale=(0.08, 0.08, 0.7),
                       position=start + direction * 0.8)
        arrow.look_at(arrow.position + direction)
        arrow.direction, arrow.life = Vec3(*direction), 1.5
        arrows.append(arrow)
        return
    sword.animate_rotation_x(70, duration=0.1)
    sword.animate_rotation_x(0, duration=0.15, delay=0.12)
    for i in range(1, 35):      # Reichweite 3,5 Blöcke, nicht durch Wände
        p = start + direction * (i * 0.1)
        if get(cell(p.x), cell(p.y), cell(p.z)) is not None:
            return
        for z in zombies:
            if abs(p.x - z.x) < 0.5 and abs(p.z - z.z) < 0.5 and 0 < p.y - z.y < 2:
                hurt_zombie(z, 1, direction)
                return


def update_arrows(dt):
    for a in arrows[:]:
        a.life -= dt
        hit = a.life <= 0
        for _ in range(4):
            if hit:
                break
            a.position += a.direction * (30 * dt / 4)
            if get(cell(a.x), cell(a.y), cell(a.z)) is not None:
                hit = True
            for z in zombies:
                if abs(a.x - z.x) < 0.5 and abs(a.z - z.z) < 0.5 and 0 < a.y - z.y < 2:
                    hurt_zombie(z, 2, a.direction)
                    hit = True
                    break
        if hit:
            arrows.remove(a)
            destroy(a)


# ---------- Mehrspieler ----------
others = {}     # Spielernummer -> Figur
send_timer = 0
clock_timer = 0


def send_block(pos):
    net.send({"t": "block", "pos": pos, "kind": edits[pos]})


def make_other():
    figure = Entity(parent=scenery)
    skin = color.hex("#e0ac7e")
    for pos, size, col in [((0, 0.35, 0), (0.5, 0.7, 0.3), color.hex("#3b3b7a")),
                           ((0, 1.05, 0), (0.6, 0.7, 0.35), color.hex("#d9622b")),
                           ((0, 1.65, 0), (0.5, 0.5, 0.5), skin),
                           ((-0.12, 1.72, 0.26), (0.1, 0.08, 0.02), color.black),
                           ((0.12, 1.72, 0.26), (0.1, 0.08, 0.02), color.black)]:
        Entity(parent=figure, model="cube", position=pos, scale=size, color=col)
    return figure


def update_network(dt):
    global send_timer, clock_timer, clock
    dirty = set()
    for conn, msg in net.receive():
        kind = msg["t"]
        if kind == "join":          # Neuling bekommt alle Änderungen
            for pos, block in list(edits.items()):
                net.send({"t": "block", "pos": pos, "kind": block}, only=conn)
            net.send({"t": "clock", "value": clock}, only=conn)
        elif kind == "block":
            x, y, z = pos = tuple(msg["pos"])
            edits[pos] = msg["kind"]
            dirty |= {((x + dx) // CHUNK, (z + dz) // CHUNK)
                      for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
        elif kind == "clock":
            clock = msg["value"]
        elif kind == "move":
            if msg["id"] not in others:
                others[msg["id"]] = make_other()
            figure = others[msg["id"]]
            figure.position = tuple(msg["pos"])
            figure.rotation_y = msg["turn"]
        elif kind == "bye":
            if msg["id"] in others:
                destroy(others.pop(msg["id"]))
            if not net.is_host:
                print("Verbindung zum Gastgeber verloren.")
    for key in dirty:
        if key in chunks:
            build_chunk(*key)

    send_timer += dt
    if send_timer > 0.05:
        send_timer = 0
        net.send({"t": "move", "pos": [player.x, player.y, player.z],
                  "turn": player.rotation_y})
    clock_timer += dt
    if net.is_host and clock_timer > 2:
        clock_timer = 0
        net.send({"t": "clock", "value": clock})


def update():
    global speed_y, cooldown
    dt = min(time.dt, 0.05)
    cooldown -= dt
    update_network(dt)
    update_sky(dt)
    update_zombies(dt)
    update_arrows(dt)
    load_chunks()
    dt = min(time.dt, 0.05)

    # umschauen
    player.rotation_y += mouse.velocity[0] * 40
    camera.rotation_x = clamp(camera.rotation_x - mouse.velocity[1] * 40, -89, 89)

    # laufen
    move = (player.forward * (held_keys["w"] - held_keys["s"])
            + player.right * (held_keys["d"] - held_keys["a"]))
    if move.length() > 0:
        move = move.normalized() * (9 if held_keys["shift"] else 5) * dt
    if not collides(player.x + move.x, player.y, player.z):
        player.x += move.x
    if not collides(player.x, player.y, player.z + move.z):
        player.z += move.z

    # fallen und springen
    speed_y = max(speed_y - 25 * dt, -30)
    if not collides(player.x, player.y + speed_y * dt, player.z):
        player.y += speed_y * dt
    else:
        if speed_y < 0:
            player.y = cell(player.y + speed_y * dt) + 0.5
            speed_y = 8 if held_keys["space"] else 0
        else:
            speed_y = 0


# ---------- Abbauen und Bauen ----------
def look_at_block():
    """Gibt (getroffener Block, freies Feld davor) zurück."""
    start = camera.world_position
    direction = camera.forward
    before = None
    for i in range(1, 140):
        p = start + direction * (i * 0.05)
        pos = (cell(p.x), cell(p.y), cell(p.z))
        if get(*pos) is not None:
            return pos, before
        before = pos
    return None, None


def place(pos, kind):
    if get(*pos) is None:
        edits[pos] = kind
        send_block(pos)


def build_tree(x, y, z):
    for i in range(4):
        place((x, y + i, z), HOLZ)
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            place((x + dx, y + 3, z + dz), BLAETTER)
            place((x + dx, y + 4, z + dz), BLAETTER)


def build_house(x, y, z):
    for dx in range(5):
        for dz in range(5):
            wall = dx in (0, 4) or dz in (0, 4)
            for i in range(3):
                door = dx == 2 and dz == 0 and i < 2
                if wall and not door:
                    place((x + dx, y + i, z + dz), ZIEGEL)
            place((x + dx, y + 3, z + dz), HOLZ)


def show_info():
    found = "  ".join(f"{NAMES[k] if isinstance(k, int) else k}: {n}"
                      for k, n in inventory.items())
    hand = weapon or NAMES[selected]
    info.text = f"Leben: {health}/10   In der Hand: {hand}\nGesammelt: {found}"
    sword.enabled = weapon == "Schwert"
    bow.enabled = weapon == "Bogen"


def input(key):
    global selected, weapon, clock
    if key == "escape":
        application.quit()
    if key in ("1", "2", "3", "4", "5", "6"):
        selected, weapon = int(key) - 1, None
        show_info()
    if key in ("7", "8"):
        weapon = "Schwert" if key == "7" else "Bogen"
        show_info()
    if key == "n" and net.is_host:   # zwischen Tag und Nacht springen
        clock = 10 if is_night() else DAY
    if key == "left mouse down" and weapon:
        attack()
        return
    if key not in ("left mouse down", "right mouse down", "t", "h"):
        return

    hit, free = look_at_block()
    if hit is None:
        return
    x, y, z = hit

    if key == "left mouse down":
        kind = get(*hit)
        if kind != GRUND:
            edits[hit] = None
            send_block(hit)
            inventory[kind] = inventory.get(kind, 0) + 1
            refresh(x, z)
            show_info()
    elif key == "right mouse down" and free:
        edits[free] = selected
        if collides(player.x, player.y, player.z):
            del edits[free]         # nicht in dich selbst bauen
        else:
            send_block(free)
            refresh(free[0], free[2])
    elif key in ("t", "h"):
        if key == "t":
            build_tree(x, y + 1, z)
        else:
            build_house(x + 1, y + 1, z + 1)
        for dx in (0, 6):
            for dz in (0, 6):
                refresh(x + dx, z + dz)


sword = Entity(parent=camera, position=(0.5, -0.4, 0.9), rotation=(0, -20, 0))
Entity(parent=sword, model="cube", position=(0, 0.3, 0), scale=(0.07, 0.6, 0.03), color=color.light_gray)
Entity(parent=sword, model="cube", scale=(0.22, 0.05, 0.05), color=color.hex("#8b5a2b"))
Entity(parent=sword, model="cube", position=(0, -0.1, 0), scale=(0.05, 0.18, 0.05), color=color.hex("#8b5a2b"))
bow = Entity(parent=camera, position=(0.45, -0.25, 0.9))
for y, x in ((-0.25, -0.08), (-0.13, 0), (0, 0.03), (0.13, 0), (0.25, -0.08)):
    Entity(parent=bow, model="cube", position=(x, y, 0), scale=(0.05, 0.15, 0.05), color=color.hex("#a0703c"))
Entity(parent=bow, model="cube", position=(-0.1, 0, 0), scale=(0.008, 0.55, 0.008), color=color.white)

Text(text="+", origin=(0, 0), scale=2)
Text(text="WASD laufen | Shift rennen | Leertaste springen | Linksklick abbauen\n"
          "Rechtsklick setzen | 1-6 Block | 7 Schwert | 8 Bogen | T Baum | H Haus | N Tag/Nacht | Esc",
     position=(-0.85, 0.47), scale=0.9)
info = Text(text="", position=(-0.85, -0.39), scale=1.1)
show_info()
load_chunks(limit=9)

app.run()