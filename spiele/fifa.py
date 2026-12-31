import math
import random
import pygame

W, H, LAENGE = 900, 600, 90       # LAENGE = Entfernung bis zum Tor
pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Fußball-Abenteuer 3D")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 34)


def p3d(x, hoehe, z):
    f = 500 / (z + 6)
    return (W / 2 + x * f, 170 + (3.5 - hoehe) * f)


def linie(a, b, dicke=3, farbe=(255, 255, 255)):
    pygame.draw.line(screen, farbe, p3d(*a), p3d(*b), dicke)


def figur(x, z, trikot, lauf):
    f = 500 / (z + 6)
    s = math.sin(lauf) * 0.25
    for seite in (-1, 1):
        linie((x + seite * 0.15, 0.8, z), (x + seite * 0.25 + s * seite, 0, z), max(2, int(f * 0.18)), (30, 30, 40))
    linie((x, 0.8, z), (x, 1.6, z), max(3, int(f * 0.55)), trikot)
    pygame.draw.circle(screen, (235, 190, 150), p3d(x, 1.95, z), f * 0.27)


def neuer_angriff():
    """Gegner aufstellen; in jedem Level mehr und schneller."""
    gegner = [[random.uniform(-4, 4), 15 + i * (65 / (3 + level)), random.choice((-1, 1))]
              for i in range(3 + level)]
    return {"x": 0.0, "weg": 0.0, "gegner": gegner, "ball": None}


level, tore, leben, zustand, tick = 1, 0, 3, "titel", 0
s = neuer_angriff()
an = True

while an:
    clock.tick(60)
    tick += 1
    for e in pygame.event.get():
        if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
            an = False
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_RETURN and zustand != "spiel":
                if zustand == "ende":
                    level, tore, leben = 1, 0, 3
                s = neuer_angriff()
                zustand = "spiel"
            elif e.key == pygame.K_SPACE and zustand == "spiel" and not s["ball"] and s["weg"] > LAENGE - 30:
                s["ball"] = [s["x"], s["weg"]]        # Schuss

    keeper = math.sin(tick * (0.02 + 0.008 * level)) * 2.8
    if zustand == "spiel":
        k = pygame.key.get_pressed()
        s["x"] = max(-5, min(5, s["x"] + (k[pygame.K_RIGHT] - k[pygame.K_LEFT]) * 0.13))
        if not s["ball"]:
            s["weg"] = min(LAENGE - 8, s["weg"] + (0.32 if k[pygame.K_UP] else 0.18))
        for g in s["gegner"]:
            g[0] += g[2] * (0.02 + 0.01 * level)
            if abs(g[0]) > 4.5:
                g[2] = -g[2]
        verloren = any(abs(g[1] - s["weg"]) < 0.8 and abs(g[0] - s["x"]) < 0.8 for g in s["gegner"])
        if s["ball"]:
            s["ball"][1] += 0.9
            if s["ball"][1] >= LAENGE:
                if abs(s["ball"][0]) < 4 and abs(s["ball"][0] - keeper) > 1.1:
                    tore += 1
                    zustand = "tor"
                    if tore % 2 == 0:
                        level += 1
                else:
                    verloren = True
        if verloren:
            leben -= 1
            zustand = "ende" if leben == 0 else "verloren"

    screen.fill((90, 160, 235))
    pygame.draw.rect(screen, (40, 130, 60), (0, 200, W, H - 200))
    weg = s["weg"]
    for i in range(20):                                  # Rasenstreifen
        z = i * 8 - weg % 16 - 4
        if i % 2 == 0:
            pygame.draw.polygon(screen, (50, 150, 70), [p3d(-6, 0, z), p3d(6, 0, z), p3d(6, 0, z + 8), p3d(-6, 0, z + 8)]
                                if z > -4 else [p3d(-6, 0, -4), p3d(6, 0, -4), p3d(6, 0, z + 8), p3d(-6, 0, z + 8)])
    for seite in (-6, 6):
        linie((seite, 0, -3), (seite, 0, 100))

    tz = LAENGE - weg                                    # Tor
    linie((-6, 0, tz), (6, 0, tz))
    linie((-4, 0, tz), (-4, 2.8, tz), 6)
    linie((4, 0, tz), (4, 2.8, tz), 6)
    linie((-4, 2.8, tz), (4, 2.8, tz), 6)
    for i in range(-3, 4):
        linie((i, 0, tz), (i, 2.8, tz), 1, (190, 200, 210))
    figur(keeper, tz - 0.3, (250, 200, 40), tick * 0.1)

    for g in sorted(s["gegner"], key=lambda g: -g[1]):
        if -1 < g[1] - weg < 70:
            figur(g[0], g[1] - weg, (210, 45, 45), tick * 0.25)
    figur(s["x"], 0, (40, 90, 220), tick * 0.35 if zustand == "spiel" else 0)
    bx, bz = (s["ball"][0], s["ball"][1] - weg) if s["ball"] else (s["x"] + 0.4, 0.8)
    pygame.draw.circle(screen, (255, 255, 255), p3d(bx, 0.3, bz), 0.3 * 500 / (bz + 6))

    screen.blit(font.render(f"Level {level}   Tore {tore}   Leben {leben}", True, (255, 255, 255)), (20, 15))
    if zustand == "spiel":
        hinweis = "LEERTASTE: Schuss!" if weg > LAENGE - 30 else "Links/Rechts: ausweichen   Hoch: sprinten"
    else:
        hinweis = {"titel": "ENTER: Anstoß!", "tor": "TOOOR!  ENTER: weiter",
                   "verloren": "Ball verloren!  ENTER: nochmal", "ende": "Abpfiff!  ENTER: neues Spiel"}[zustand]
    bild = font.render(hinweis, True, (255, 230, 90), (20, 30, 60))
    screen.blit(bild, bild.get_rect(center=(W // 2, 70)))
    pygame.display.flip()

pygame.quit()