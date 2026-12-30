import math
import random
import pygame

W, H, N = 900, 600, 15          # Fenster und Labyrinthgröße (N muss ungerade sein)
FOV, STRAHLEN = 1.1, 300
pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Labyrinth-Abenteuer 3D")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 32)


def wand(x, y):
    return karte[int(y)][int(x)] != 0        # 1 = Wand, 2 = Tür


def neues_level():
    global karte, px, py, winkel, kristalle, monster, ausgang, schluessel, fallen, schuesse
    karte = [[1] * N for _ in range(N)]
    karte[1][1] = 0
    weg = [(1, 1)]
    while weg:                                  # Gänge graben
        x, y = weg[-1]
        nachbarn = [(x + dx, y + dy, dx, dy) for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2))
                    if 0 < x + dx < N - 1 and 0 < y + dy < N - 1 and karte[y + dy][x + dx]]
        if nachbarn:
            nx, ny, dx, dy = random.choice(nachbarn)
            karte[y + dy // 2][x + dx // 2] = karte[ny][nx] = 0
            weg.append((nx, ny))
        else:
            weg.pop()
    for _ in range(12):                         # ein paar Abkürzungen zum Ausweichen
        x, y = random.randrange(1, N - 1), random.randrange(1, N - 1)
        karte[y][x] = 0
    frei = [(x + 0.5, y + 0.5) for y in range(N) for x in range(N) if not karte[y][x] and x + y > 8]
    random.shuffle(frei)
    ausgang = (N - 1.5, N - 1.5)
    frei = [f for f in frei if f != ausgang]
    for x, y in ((N - 3, N - 2), (N - 2, N - 3)):    # Türen vor dem Portal
        if not karte[y][x]:
            karte[y][x] = 2
    erreichbar, offen = {(1, 1)}, [(1, 1)]
    while offen:
        x, y = offen.pop()
        for f in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if not karte[f[1]][f[0]] and f not in erreichbar:
                erreichbar.add(f)
                offen.append(f)
    frei = [f for f in frei if (int(f[0]), int(f[1])) in erreichbar]
    schluessel = frei.pop()
    kristalle = frei[:5]
    fallen = frei[5 + level + 1:][:4]
    schuesse = 5
    monster = [[x, y, 0, 0] for x, y in frei[5:5 + level + 1]]
    px, py, winkel = 1.5, 1.5, 0 if not karte[1][2] else math.pi / 2


def objekt(ox, oy, art, tiefen):
    """Kristall, Monster oder Portal zeichnen, wenn keine Wand davor ist."""
    abstand = math.hypot(ox - px, oy - py)
    a = (math.atan2(oy - py, ox - px) - winkel + math.pi) % math.tau - math.pi
    if abs(a) > FOV / 2 + 0.2 or abstand < 0.2:
        return
    sx = W / 2 + math.tan(a) / math.tan(FOV / 2) * W / 2
    tiefe = abstand * math.cos(a)
    spalte = int(sx / W * STRAHLEN)
    if 0 <= spalte < STRAHLEN and tiefen[spalte] < tiefe:
        return
    g = min(H, H / tiefe)
    unten = H / 2 + g / 2
    if art == "schluessel":
        m, gold = unten - g * 0.35, (255, 205, 60)
        pygame.draw.circle(screen, gold, (sx, m - g * 0.08), g * 0.08, max(2, int(g * 0.03)))
        pygame.draw.rect(screen, gold, (sx - g * 0.015, m, g * 0.03, g * 0.18))
        pygame.draw.rect(screen, gold, (sx, m + g * 0.13, g * 0.07, g * 0.03))
    elif art in ("falle", "falle_an"):
        hoch = g * (0.25 if art == "falle_an" else 0.03)
        for i in (-2, -1, 0, 1, 2):
            fx = sx + i * g * 0.09
            pygame.draw.polygon(screen, (255, 130, 30), [(fx - g * 0.04, unten), (fx, unten - hoch), (fx + g * 0.04, unten)])
    elif art == "kristall":
        m = unten - g * 0.35
        pygame.draw.polygon(screen, (90, 225, 255), [(sx, m - g * 0.18), (sx + g * 0.09, m),
                                                     (sx, m + g * 0.18), (sx - g * 0.09, m)])
    elif art == "monster":
        m = unten - g * 0.3
        pygame.draw.circle(screen, (200, 40, 60), (sx, m), g * 0.22)
        for s in (-1, 1):
            pygame.draw.circle(screen, (255, 235, 80), (sx + s * g * 0.08, m - g * 0.05), g * 0.045)
    else:
        farbe = (80, 255, 150) if not kristalle else (100, 100, 120)
        pygame.draw.ellipse(screen, farbe, (sx - g * 0.25, unten - g * 0.8, g * 0.5, g * 0.8), max(2, int(g * 0.06)))


level, leben, zustand = 1, 3, "titel"
blitz, zeit, hat_schluessel = 0, 0, False
neues_level()
an = True

while an:
    dt = clock.tick(60) / 1000
    for e in pygame.event.get():
        if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
            an = False
        elif e.type == pygame.KEYDOWN and e.key == pygame.K_RETURN and zustand != "spiel":
            if zustand != "weiter":
                level, leben = 1, 3
            neues_level()
            hat_schluessel = False
            zustand = "spiel"
        elif e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE and zustand == "spiel" and schuesse:
            schuesse -= 1
            blitz = 8
            for m in sorted(monster, key=lambda m: math.hypot(m[0] - px, m[1] - py)):
                d = math.hypot(m[0] - px, m[1] - py)
                a = (math.atan2(m[1] - py, m[0] - px) - winkel + math.pi) % math.tau - math.pi
                frei_sicht = not any(wand(px + (m[0] - px) * i / 100, py + (m[1] - py) * i / 100) for i in range(100))
                if abs(a) < 0.15 + 0.2 / max(d, 0.5) and frei_sicht:
                    monster.remove(m)
                    break

    if zustand == "spiel":
        k = pygame.key.get_pressed()
        winkel += ((k[pygame.K_RIGHT] or k[pygame.K_d]) - (k[pygame.K_LEFT] or k[pygame.K_a])) * 2.5 * dt
        lauf = ((k[pygame.K_UP] or k[pygame.K_w]) - (k[pygame.K_DOWN] or k[pygame.K_s])) * 2.2 * dt
        nx, ny = px + math.cos(winkel) * lauf, py + math.sin(winkel) * lauf
        if not wand(nx + math.copysign(0.2, nx - px), py):
            px = nx
        if not wand(px, ny + math.copysign(0.2, ny - py)):
            py = ny

        for m in monster:                        # Monster wandern von Feld zu Feld
            if not (m[2] or m[3]) or math.hypot(m[2] - m[0], m[3] - m[1]) < 0.05:
                cx, cy = int(m[0]), int(m[1])
                ziele = [(cx + dx, cy + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                         if not karte[cy + dy][cx + dx]]
                zx, zy = random.choice(ziele or [(cx, cy)])
                m[2], m[3] = zx + 0.5, zy + 0.5
            d = math.hypot(m[2] - m[0], m[3] - m[1])
            if d > 0:
                m[0] += (m[2] - m[0]) / d * min(d, 0.9 * dt)
                m[1] += (m[3] - m[1]) / d * min(d, 0.9 * dt)
            if math.hypot(m[0] - px, m[1] - py) < 0.4:
                leben -= 1
                px, py = 1.5, 1.5
                if leben == 0:
                    zustand = "verloren"

        zeit += dt
        if schluessel and math.hypot(schluessel[0] - px, schluessel[1] - py) < 0.4:
            schluessel, hat_schluessel = None, True
        if hat_schluessel:                       # Tür öffnet sich, wenn man davorsteht
            for y in range(N):
                for x in range(N):
                    if karte[y][x] == 2 and math.hypot(x + 0.5 - px, y + 0.5 - py) < 1.2:
                        karte[y][x] = 0
        if zeit % 3 < 1.5 and any(math.hypot(f[0] - px, f[1] - py) < 0.3 for f in fallen):
            leben -= 1
            px, py = 1.5, 1.5
            if leben == 0:
                zustand = "verloren"

        kristalle = [c for c in kristalle if math.hypot(c[0] - px, c[1] - py) > 0.4]
        if not kristalle and math.hypot(ausgang[0] - px, ausgang[1] - py) < 0.4:
            level += 1
            zustand = "weiter"

    screen.fill((12, 10, 35))
    pygame.draw.rect(screen, (45, 35, 60), (0, H // 2, W, H // 2))
    tiefen = []
    for i in range(STRAHLEN):                    # Wände: ein Strahl pro Bildstreifen
        a = math.atan((i / STRAHLEN * 2 - 1) * math.tan(FOV / 2))
        c, s = math.cos(winkel + a), math.sin(winkel + a)
        d = 0.02
        while not wand(px + c * d, py + s * d):
            d += 0.02
        tiefe = d * math.cos(a)
        tiefen.append(tiefe)
        hx = (px + c * d) % 1
        tuer = karte[int(py + s * d)][int(px + c * d)] == 2
        hell = 1 / (1 + tiefe * 0.25) * (1 if min(hx, 1 - hx) < 0.03 else 0.75)
        hoehe = min(H, H / tiefe)
        farbe = (230, 160, 60) if tuer else (130, 100, 255)
        pygame.draw.rect(screen, [int(v * hell) for v in farbe],
                         (i * W // STRAHLEN, (H - hoehe) / 2, W // STRAHLEN + 1, hoehe))

    liste = [(ausgang[0], ausgang[1], "portal")] + [(x, y, "kristall") for x, y in kristalle]
    liste += [(m[0], m[1], "monster") for m in monster]
    liste += [(x, y, "falle_an" if zeit % 3 < 1.5 else "falle") for x, y in fallen]
    if schluessel:
        liste.append((*schluessel, "schluessel"))
    for o in sorted(liste, key=lambda o: -math.hypot(o[0] - px, o[1] - py)):
        objekt(*o, tiefen)

    pygame.draw.line(screen, (255, 255, 255), (W / 2 - 8, H / 2), (W / 2 + 8, H / 2))
    pygame.draw.line(screen, (255, 255, 255), (W / 2, H / 2 - 8), (W / 2, H / 2 + 8))
    pygame.draw.rect(screen, (170, 175, 200), (W / 2 - 25, H - 90, 50, 90))     # Blaster
    pygame.draw.rect(screen, (60, 150, 255), (W / 2 - 10, H - 115, 20, 30))
    if blitz > 0:
        blitz -= 1
        pygame.draw.line(screen, (120, 230, 255), (W / 2, H - 115), (W / 2, H / 2), 6)

    for y in range(N):                           # Minikarte
        for x in range(N):
            pygame.draw.rect(screen, {0: (20, 18, 45), 1: (130, 100, 255), 2: (230, 160, 60)}[karte[y][x]], (W - 130 + x * 8, 10 + y * 8, 8, 8))
    for (ox, oy), farbe in [((px, py), (255, 255, 255)), (ausgang, (80, 255, 150))] + [(c, (90, 225, 255)) for c in kristalle] + ([(schluessel, (255, 205, 60))] if schluessel else []):
        pygame.draw.circle(screen, farbe, (W - 130 + ox * 8, 10 + oy * 8), 3)

    info = f"Level {level}   Leben {leben}   Kristalle übrig: {len(kristalle)}   Schüsse: {schuesse}   Schlüssel: {'ja' if hat_schluessel else 'nein'}"
    screen.blit(font.render(info, True, (240, 240, 255)), (15, 15))
    if zustand != "spiel":
        text = {"titel": "Sammle alle Kristalle und finde das Portal!", "weiter": "Geschafft! Nächstes Labyrinth",
                "verloren": "Game Over"}[zustand] + "   (ENTER)"
        b = font.render(text, True, (255, 255, 255), (20, 15, 50))
        screen.blit(b, b.get_rect(center=(W // 2, H // 2)))
    pygame.display.flip()

pygame.quit()