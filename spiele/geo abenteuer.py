import math
import random
import pygame

W, H, R = 900, 600, 210
MITTE = (290, 340)

# Vereinfachte Kontinente als Kreise: (Breite, Länge, Radius in Grad)
LAND = {
    "Europa": [(50, 10, 13), (62, 18, 8), (40, -3, 6), (55, 35, 12)],
    "Afrika": [(18, 0, 17), (18, 22, 18), (2, 20, 17), (-15, 24, 13), (-28, 24, 8), (8, 40, 8)],
    "Asien": [(60, 70, 20), (62, 105, 22), (64, 140, 16), (38, 80, 18), (35, 108, 16), (22, 78, 10),
              (24, 45, 11), (15, 103, 8)],
    "Nordamerika": [(62, -150, 12), (58, -115, 18), (52, -80, 15), (40, -100, 16), (22, -100, 8), (12, -86, 4)],
    "Südamerika": [(0, -62, 16), (-10, -50, 14), (-25, -58, 11), (-40, -68, 6), (-50, -71, 4), (5, -73, 7)],
    "Australien": [(-24, 125, 11), (-24, 140, 11), (-33, 147, 5)],
    "Antarktis": [(-90, 0, 24)],
    "Grönland": [(73, -40, 11), (65, -45, 6)],
    "Neuseeland": [(-39, 176, 4), (-44, 171, 4)],
}

# Quiz: (Frage, richtige Antwort, falsch, falsch)
QUIZ = {
    "Arbeiten wie ein Geograf": [
        ("In welcher Richtung geht die Sonne auf?", "Osten", "Westen", "Norden"),
        ("Wo steht die Sonne bei uns mittags?", "Süden", "Norden", "Westen"),
        ("Was braucht GPS, um den Standort zu bestimmen?", "Satelliten", "Telefonkabel", "Kompassnadeln"),
        ("Maßstab 1:25 000. Wie weit sind 4 cm in echt?", "1 km", "4 km", "250 m"),
        ("Was zeigt auf einer Karte die Höhe eines Berges?", "Höhenlinien", "Flussnamen", "Gitternetz"),
        ("Wo schlägst du einen Ort im Atlas nach?", "im Register", "im Vorwort", "auf dem Umschlag"),
    ],
    "Die Erde entdecken": [
        ("Warum gibt es Tag und Nacht?", "Die Erde dreht sich", "Die Sonne geht aus", "Der Mond verdeckt sie"),
        ("Warum gibt es Jahreszeiten?", "Die Erdachse ist geneigt", "Die Erde steht still", "Wegen der Wolken"),
        ("Wo geht im Sommer die Sonne tagelang nicht unter?", "nördlich des Polarkreises",
         "am Äquator", "in der Sahara"),
        ("Was ist typisch für die Sahelzone?", "Dürre", "ewiges Eis", "Dauerregen"),
        ("In welchem Wald leben die Yanomami?", "Amazonas-Regenwald", "Schwarzwald", "Taiga"),
        ("In welchem Land liegt Christchurch?", "Neuseeland", "England", "Kanada"),
        ("Was kann ein Seebeben auslösen?", "einen Tsunami", "eine Dürre", "Polarlicht"),
        ("Wie viele Bundesländer hat Deutschland?", "16", "12", "18"),
    ],
    "Landwirtschaft und Fischerei": [
        ("Woraus wird Mehl für Brot gemacht?", "Getreide", "Kartoffelschalen", "Zuckerrohr"),
        ("Was ist typisch für Bio-Landbau?", "kein Kunstdünger", "nur Gewächshäuser", "sehr viele Tiere je Stall"),
        ("Viele Tiere auf engem Raum nennt man ...", "Intensivtierhaltung", "Weidewirtschaft", "Ackerbau"),
        ("Was bedeutet Überfischung?", "mehr Fang als nachwächst", "zu viele Fische im Meer",
         "Fischen bei Nacht"),
        ("An welchen Meeren liegt Deutschland?", "Nordsee und Ostsee", "Mittelmeer und Nordsee",
         "Ostsee und Schwarzes Meer"),
    ],
}


def winkelabstand(b1, l1, b2, l2):
    a, b, c = math.radians(b1), math.radians(b2), math.radians(l1 - l2)
    wert = math.sin(a) * math.sin(b) + math.cos(a) * math.cos(b) * math.cos(c)
    return math.degrees(math.acos(max(-1, min(1, wert))))


def in_land(name, breite, laenge, extra=0):
    return any(winkelabstand(breite, laenge, b, l) <= r + extra for b, l, r in LAND[name])


def projizieren(breite, laenge, dreh, kipp):
    """Punkt der Kugel -> (Bildschirm x, y, Tiefe). Tiefe > 0 heißt Vorderseite."""
    b, l, k = math.radians(breite), math.radians(laenge - dreh), math.radians(kipp)
    x, y, z = math.cos(b) * math.sin(l), math.sin(b), math.cos(b) * math.cos(l)
    y, z = y * math.cos(k) - z * math.sin(k), y * math.sin(k) + z * math.cos(k)
    return MITTE[0] + x * R, MITTE[1] - y * R, z


def zurueck(mx, my, dreh, kipp):
    """Mausklick -> (Breite, Länge) oder None, wenn neben dem Globus."""
    x, y = (mx - MITTE[0]) / R, (MITTE[1] - my) / R
    if x * x + y * y > 1:
        return None
    z, k = math.sqrt(1 - x * x - y * y), math.radians(kipp)
    y, z = y * math.cos(k) + z * math.sin(k), -y * math.sin(k) + z * math.cos(k)
    return math.degrees(math.asin(max(-1, min(1, y)))), (math.degrees(math.atan2(x, z)) + dreh + 180) % 360 - 180


def aufgaben_mischen():
    liste = [("quiz", kapitel, f) for kapitel, fragen in QUIZ.items() for f in random.sample(fragen, 3)]
    liste += [("globus", "Finde es auf dem Globus", name) for name in random.sample(list(LAND), 6)]
    random.shuffle(liste)
    return liste


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Geo-Weltreise 3D")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 30)
    gross = pygame.font.Font(None, 52)

    punkte_land = []                       # Punktraster der Kugeloberfläche
    for breite in range(-88, 89, 4):
        schritt = max(4, int(4 / max(0.1, math.cos(math.radians(breite)))))
        for laenge in range(-180, 180, schritt):
            name = next((n for n in LAND if in_land(n, breite, laenge)), None)
            punkte_land.append((breite, laenge, name))
    sterne = [(random.randrange(W), random.randrange(H), random.random()) for _ in range(180)]

    def text(t, x, y, f=font, farbe=(235, 240, 255), mitte=False):
        b = f.render(t, True, farbe)
        screen.blit(b, b.get_rect(center=(x, y)) if mitte else (x, y))

    def umbruch(t, x, y, breite, farbe=(235, 240, 255)):
        zeile = ""
        for wort in t.split():
            if font.size(zeile + wort)[0] > breite:
                text(zeile, x, y, farbe=farbe)
                zeile, y = "", y + 28
            zeile += wort + " "
        text(zeile, x, y, farbe=farbe)
        return y + 40

    liste, nr, punkte, serie, dreh, kipp = aufgaben_mischen(), 0, 0, 0, 10.0, 25.0
    zustand, antworten, meldung, gefunden, funken, tick = "start", [], "", set(), [], 0

    def naechste():
        nonlocal antworten, zustand
        if nr >= len(liste):
            zustand = "ende"
            return
        zustand = "frage"
        if liste[nr][0] == "quiz":
            antworten = random.sample(liste[nr][2][1:], 3)

    def werten(ok, loesung):
        nonlocal punkte, serie, meldung, zustand
        if ok:
            serie += 1
            punkte += 10 + 5 * (serie - 1)
            meldung = f"Richtig! Serie: {serie}"
            funken.extend([MITTE[0], MITTE[1], random.uniform(-6, 6), random.uniform(-6, 6), 45]
                          for _ in range(70))
        else:
            serie = 0
            meldung = f"Richtig wäre: {loesung}"
        zustand = "antwort"

    while True:
        clock.tick(60)
        tick += 1
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_RETURN:
                    if zustand == "start":
                        naechste()
                    elif zustand == "antwort":
                        nr += 1
                        naechste()
                    elif zustand == "ende":
                        liste, nr, punkte, serie = aufgaben_mischen(), 0, 0, 0
                        gefunden.clear()
                        naechste()
                tasten = (pygame.K_1, pygame.K_2, pygame.K_3)
                if zustand == "frage" and liste[nr][0] == "quiz" and e.key in tasten:
                    richtig = liste[nr][2][1]
                    werten(antworten[tasten.index(e.key)] == richtig, richtig)
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and zustand == "frage" and liste[nr][0] == "globus":
                ort = zurueck(*e.pos, dreh, kipp)
                if ort:
                    name = liste[nr][2]
                    ok = in_land(name, *ort, extra=4)
                    if ok:
                        gefunden.add(name)
                    werten(ok, "gelb markiert")

        k = pygame.key.get_pressed()
        dreh += (k[pygame.K_RIGHT] - k[pygame.K_LEFT]) * 2
        kipp = max(-80, min(80, kipp + (k[pygame.K_UP] - k[pygame.K_DOWN]) * 1.5))
        if zustand in ("start", "ende"):
            dreh += 0.4

        screen.fill((6, 8, 26))
        for sx, sy, s in sterne:
            h = int(120 + 120 * abs(math.sin(tick * 0.02 * s + sx)))
            pygame.draw.circle(screen, (h, h, h), (sx, sy), 1 + (s > 0.9))
        for i in range(5, 0, -1):          # leuchtende Atmosphäre
            pygame.draw.circle(screen, (10, 30 + (5 - i) * 18, 70 + (5 - i) * 28), MITTE, R + i * 4)
        pygame.draw.circle(screen, (20, 80, 170), MITTE, R)

        suche = liste[nr][2] if nr < len(liste) and liste[nr][0] == "globus" else None
        for breite, laenge, name in punkte_land:
            x, y, z = projizieren(breite, laenge, dreh, kipp)
            if z <= 0:
                continue
            if name is None:
                if breite % 20 == 0:
                    pygame.draw.circle(screen, (60, 130, 210), (x, y), 1)
                continue
            farbe = (235, 245, 255) if name in ("Antarktis", "Grönland") else (70, 190, 100)
            if name in gefunden:
                farbe = (255, 150, 60)
            if zustand == "antwort" and name == suche:
                farbe = (255, 230, 60)
            licht = 0.45 + 0.55 * z
            pygame.draw.circle(screen, [int(c * licht) for c in farbe], (x, y), 3 + 5 * z)

        winkel = tick * 0.02               # Satellit kreist um die Erde
        sat = (MITTE[0] + math.cos(winkel) * (R + 40), MITTE[1] + math.sin(winkel) * 70)
        if math.sin(winkel) > 0 or math.dist(sat, MITTE) > R:
            pygame.draw.rect(screen, (90, 170, 255), (sat[0] - 18, sat[1] - 4, 36, 8))
            pygame.draw.circle(screen, (220, 220, 230), sat, 7)

        for f in funken[:]:
            f[0] += f[2]
            f[1] += f[3]
            f[4] -= 1
            pygame.draw.circle(screen, (255, 80 + f[4] * 3, 80), (f[0], f[1]), 3)
            if f[4] <= 0:
                funken.remove(f)

        text("GEO-WELTREISE 3D", 290, 40, gross, (120, 220, 255), True)
        text(f"Punkte {punkte}", 560, 30, farbe=(255, 220, 90))
        if zustand == "start":
            umbruch("Reise um die Welt! Beantworte Fragen und finde Orte auf dem Globus. Drücke ENTER.",
                    560, 200, 310)
        elif zustand == "ende":
            text("Weltreise geschafft!", 560, 200, gross, (120, 255, 170))
            text(f"{punkte} Punkte", 560, 260)
            text("ENTER: neue Reise", 560, 300)
        else:
            art, kapitel, inhalt = liste[nr]
            text(f"Aufgabe {nr + 1} von {len(liste)}", 560, 60)
            y = umbruch(kapitel, 560, 110, 320, (120, 220, 255))
            if art == "quiz":
                y = umbruch(inhalt[0], 560, y, 320, (255, 220, 90))
                for i, a in enumerate(antworten, 1):
                    y = umbruch(f"{i}:  {a}", 560, y, 320)
            else:
                y = umbruch(f"Klicke auf: {inhalt}", 560, y, 320, (255, 220, 90))
                y = umbruch("Drehe den Globus mit den Pfeiltasten.", 560, y, 320)
            if zustand == "antwort":
                y = umbruch(meldung, 560, y + 20, 320, (140, 255, 170))
                umbruch("ENTER: weiter", 560, y, 320)
        pygame.display.flip()


if __name__ == "__main__":
    main()