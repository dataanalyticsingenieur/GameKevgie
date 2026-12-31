import math
import random
import pygame

W, H = 900, 600

# Frage, richtige Antwort, falsch, falsch
WELTEN = {
    "Säugetiere": [
        ("Von welchem Tier stammt der Hund ab?", "Wolf", "Fuchs", "Bär"),
        ("Wie jagen Katzen?", "als Schleichjäger", "als Hetzjäger im Rudel", "mit Netzen"),
        ("Was frisst ein Schwein?", "Pflanzen und Tiere", "nur Gras", "nur Fleisch"),
        ("Womit ernähren Säugetiere ihre Jungen?", "mit Milch", "mit Nektar", "mit Körnern"),
        ("Wie finden Fledermäuse nachts ihre Beute?", "mit Ultraschall", "mit Taschenlampenaugen", "nur durch Tasten"),
        ("Wozu nutzt das Eichhörnchen seinen Schwanz?", "zum Steuern beim Springen", "zum Graben", "zum Fressen"),
    ],
    "Vögel": [
        ("Was macht Vogelknochen leicht?", "Sie sind teilweise hohl", "Sie sind aus Federn", "Sie sind aus Wachs"),
        ("Welche Federn halten besonders warm?", "Daunen", "Schwungfedern", "Schwanzfedern"),
        ("Wie nennt man Vögel, die im Herbst wegziehen?", "Zugvögel", "Standvögel", "Laufvögel"),
        ("Was entsteht durch die Form der Flügel?", "Auftrieb", "Strom", "Magnetismus"),
    ],
    "Fische, Amphibien, Reptilien": [
        ("Womit atmen Fische?", "mit Kiemen", "mit Lungen", "mit Tracheen"),
        ("Was schlüpft aus dem Froschei?", "eine Kaulquappe", "ein fertiger Frosch", "eine Raupe"),
        ("Was bedeckt die Haut von Reptilien?", "Hornschuppen", "Fell", "Federn"),
        ("Womit kriechen Schlangen?", "mit Rippen und Muskeln", "mit winzigen Beinen", "mit Saugnäpfen"),
    ],
    "Der Körper": [
        ("Was verbindet zwei Knochen beweglich?", "ein Gelenk", "eine Vene", "ein Zahn"),
        ("Wo beginnt die Verdauung?", "im Mund", "im Dickdarm", "in der Lunge"),
        ("Welches Gas nimmt das Blut in der Lunge auf?", "Sauerstoff", "Stickstoff", "Helium"),
        ("Was pumpt das Blut durch den Körper?", "das Herz", "die Leber", "der Magen"),
        ("Welche Blutzellen transportieren Sauerstoff?", "rote", "weiße", "Blutplättchen"),
        ("Wie lange dauert eine Schwangerschaft etwa?", "9 Monate", "3 Monate", "2 Jahre"),
    ],
}

# Tier-Rätsel: Lösung, zwei falsche Tiere, drei Hinweise von schwer bis leicht
RAETSEL = [
    ("Maulwurf", "Igel", "Maus", ["Ich sehe schlecht.", "Mein Fell hat keinen festen Strich.", "Ich grabe Gänge im Boden."]),
    ("Fledermaus", "Eule", "Amsel", ["Ich bin ein Säugetier.", "Ich schlafe kopfüber.", "Ich kann fliegen."]),
    ("Frosch", "Eidechse", "Forelle", ["Meine Haut ist feucht.", "Als Kind hatte ich Kiemen.", "Ich quake."]),
    ("Forelle", "Delfin", "Molch", ["Ich habe eine Schwimmblase.", "Ich atme mit Kiemen.", "Ich lebe in klaren Bächen."]),
    ("Huhn", "Ente", "Taube", ["Ich scharre im Boden.", "Ich habe einen Kamm.", "Ich lege Frühstückseier."]),
    ("Rind", "Pferd", "Schwein", ["Mein Magen hat mehrere Teile.", "Ich kaue mein Futter zweimal.", "Ich gebe Milch."]),
]


def runde(welt):
    """4 Quizfragen und 3 Rätsel mischen."""
    liste = [("quiz", f) for f in random.sample(WELTEN[welt], min(4, len(WELTEN[welt])))]
    liste += [("raetsel", r) for r in random.sample(RAETSEL, 3)]
    random.shuffle(liste)
    return liste


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Bio-Expedition 3D")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 30)
    gross = pygame.font.Font(None, 56)
    blasen = [[random.randrange(W), random.randrange(H), random.uniform(0.3, 1.5)] for _ in range(70)]
    namen = list(WELTEN)

    def text(t, x, y, f=font, farbe=(240, 250, 255)):
        b = f.render(t, True, farbe)
        screen.blit(b, b.get_rect(center=(x, y)))

    zustand, liste, nr, punkte, hinweise, antworten, meldung, tick = "menu", [], 0, 0, 1, [], "", 0
    kugeln = []

    def neue_aufgabe():
        nonlocal antworten, hinweise, zustand
        if nr >= len(liste):
            zustand = "ende"
            return
        art, a = liste[nr]
        antworten = random.sample(a[1:] if art == "quiz" else a[:3], 3)
        hinweise, zustand = 1, "frage"

    while True:
        clock.tick(60)
        tick += 1
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            if e.type == pygame.KEYDOWN:
                tasten = (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4)
                if zustand == "menu" and e.key in tasten:
                    liste, nr, punkte = runde(namen[tasten.index(e.key)]), 0, 0
                    neue_aufgabe()
                elif zustand == "frage" and e.key == pygame.K_h and liste[nr][0] == "raetsel":
                    hinweise = min(3, hinweise + 1)
                elif zustand == "antwort" and e.key == pygame.K_RETURN:
                    nr += 1
                    neue_aufgabe()
                elif zustand == "ende" and e.key == pygame.K_RETURN:
                    zustand = "menu"
            if e.type == pygame.MOUSEBUTTONDOWN and zustand == "frage":
                for x, y, r, antwort in reversed(kugeln):     # vorderste zuerst
                    if math.dist(e.pos, (x, y)) < r:
                        art, a = liste[nr]
                        richtig = a[1] if art == "quiz" else a[0]
                        if antwort == richtig:
                            gewinn = 10 if art == "quiz" else 40 - 10 * hinweise
                            punkte += gewinn
                            meldung = f"Richtig! +{gewinn}"
                        else:
                            meldung = f"Richtig ist: {richtig}"
                        zustand = "antwort"
                        break

        screen.fill((4, 30, 50))
        for b in blasen:                       # aufsteigende Blasen
            b[1] = (b[1] - b[2]) % H
            pygame.draw.circle(screen, (40, 90, 120), (b[0], b[1]), 2 + b[2] * 3, 1)
        for i in range(26):                    # drehende 3D-DNA an beiden Seiten
            w = i * 0.45 + tick * 0.03
            y = 20 + i * 23
            for mx in (60, W - 60):
                p = [(mx + math.cos(w + d) * 40, y, math.sin(w + d)) for d in (0, math.pi)]
                pygame.draw.line(screen, (70, 110, 140), p[0][:2], p[1][:2], 2)
                for (px, py, z), farbe in zip(p, ((255, 110, 150), (110, 230, 170))):
                    pygame.draw.circle(screen, [int(c * (0.7 + 0.3 * z)) for c in farbe], (px, py), 7 + 3 * z)

        kugeln = []
        if zustand == "menu":
            text("BIO-EXPEDITION 3D", W // 2, 110, gross, (130, 255, 200))
            for i, n in enumerate(namen):
                text(f"{i + 1}:  {n}", W // 2, 220 + i * 55)
            text("Drücke 1 bis 4", W // 2, 480, farbe=(255, 220, 90))
        elif zustand == "ende":
            text("Expedition beendet!", W // 2, 220, gross, (130, 255, 200))
            text(f"{punkte} Punkte", W // 2, 300, gross)
            text("ENTER: zurück zum Menü", W // 2, 390)
        else:
            art, a = liste[nr]
            text(f"Aufgabe {nr + 1}/{len(liste)}     Punkte {punkte}", W // 2, 30)
            if art == "quiz":
                text(a[0], W // 2, 100, farbe=(255, 220, 90))
            else:
                text("TIER-RÄTSEL: Wer bin ich?", W // 2, 80, farbe=(255, 220, 90))
                for i in range(hinweise):
                    text(a[3][i], W // 2, 115 + i * 30)
                text("H: nächster Hinweis (weniger Punkte)", W // 2, 215, farbe=(130, 180, 200))
            richtig = a[1] if art == "quiz" else a[0]
            ring = []
            for i, antwort in enumerate(antworten):
                w = tick * 0.008 + i * math.tau / 3
                z = math.sin(w)
                ring.append((z, W / 2 + math.cos(w) * 230, 380 + z * 60, antwort))
            for z, x, y, antwort in sorted(ring):       # hinten zuerst zeichnen
                r = 85 + 20 * z
                farbe = (50, 120, 200)
                if zustand == "antwort":
                    farbe = (50, 180, 90) if antwort == richtig else (120, 60, 80)
                pygame.draw.circle(screen, [int(c * (0.8 + 0.2 * z)) for c in farbe], (x, y), r)
                pygame.draw.circle(screen, (200, 235, 255), (x - r * 0.35, y - r * 0.4), r * 0.14)
                kugeln.append((x, y, r, antwort))
            for x, y, r, antwort in kugeln:             # Schrift immer lesbar
                text(antwort, x, y)
            if zustand == "antwort":
                text(meldung + "   (ENTER)", W // 2, 560, farbe=(140, 255, 170))
            else:
                text("Klicke die richtige Kugel an!", W // 2, 560)
        pygame.display.flip()


if __name__ == "__main__":
    main()
    