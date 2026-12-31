import math
import random
import pygame

W, H = 900, 600

# Zu jeder Frage steht die richtige Antwort zuerst.
WELTEN = [
    ("Ägypten", (225, 180, 90), [
        ("An welchem Fluss lag das alte Ägypten?", "Nil", "Tiber", "Rhein"),
        ("Wie hieß der König in Ägypten?", "Pharao", "Kaiser", "Konsul"),
        ("Wie heißt die ägyptische Bilderschrift?", "Hieroglyphen", "Runen", "Alphabet"),
        ("Wofür dienten die Pyramiden?", "als Königsgräber", "als Marktplätze", "als Theater"),
        ("Worauf schrieben die Ägypter?", "auf Papyrus", "auf Plastik", "auf Glas"),
        ("Was brachte die Nilflut auf die Felder?", "fruchtbaren Schlamm", "Salz", "Schnee"),
        ("Wie nennt man einen haltbar gemachten Toten?", "Mumie", "Sphinx", "Obelisk"),
    ]),
    ("Griechenland", (235, 235, 225), [
        ("Wie nannten die Griechen ihre Stadtstaaten?", "Polis", "Forum", "Provinz"),
        ("Wem zu Ehren waren die Olympischen Spiele?", "Zeus", "Jupiter", "Ra"),
        ("Wo entstand die Demokratie?", "in Athen", "in Sparta", "in Rom"),
        ("Was bedeutet Demokratie?", "Herrschaft des Volkes", "Herrschaft eines Königs", "Herrschaft der Priester"),
        ("Wer durfte in Athen abstimmen?", "freie männliche Bürger", "alle Einwohner", "nur die Frauen"),
        ("Welche Stadt war für strenge Kriegerausbildung bekannt?", "Sparta", "Athen", "Olympia"),
        ("Wie heißt der berühmte Tempel auf der Akropolis?", "Parthenon", "Pantheon", "Kolosseum"),
    ]),
    ("Römisches Reich", (215, 120, 90), [
        ("Wer gründete Rom der Sage nach?", "Romulus", "Caesar", "Perikles"),
        ("Wer stand an der Spitze der römischen Republik?", "zwei Konsuln", "ein Pharao", "zwei Kaiser"),
        ("Wer war das Oberhaupt der römischen familia?", "der pater familias", "der älteste Sohn", "der Konsul"),
        ("Wer war der erste römische Kaiser?", "Augustus", "Nero", "Hannibal"),
        ("Womit brachten die Römer Wasser in die Städte?", "mit Aquädukten", "mit Pipelines", "mit Windmühlen"),
        ("Wie hieß die Grenzanlage gegen die Germanen?", "Limes", "Akropolis", "Forum"),
        ("Welches Großreich lag damals im Fernen Osten?", "China", "Brasilien", "Kanada"),
    ]),
]


FAKTEN = [
    ["Die große Pyramide von Gizeh war einst rund 146 m hoch.",
     "In Ägypten waren Katzen heilig.",
     "Die Sphinx hat einen Löwenkörper und einen Menschenkopf."],
    ["Bei den antiken Spielen bekamen Sieger einen Kranz aus Olivenzweigen.",
     "Die Eule war das Zeichen der Göttin Athene.",
     "Die Griechen spielten Theater unter freiem Himmel."],
    ["Viele Römerstraßen kann man heute noch erkennen.",
     "Reiche Römer hatten eine Fußbodenheizung.",
     "Unsere Monatsnamen stammen aus dem Lateinischen."],
]


def bauplan(welt):
    """Liste von Quadern (x, y, z, Breite, Höhe, Tiefe), von unten nach oben."""
    if welt == 0:                       # Pyramide
        return [(x - (n - 1) / 2, 4 - n, z - (n - 1) / 2, 1, 1, 1)
                for n in (4, 3, 2, 1) for x in range(n) for z in range(n)]
    if welt == 1:                       # Tempel: Sockel, Säulen, Dach
        teile = [(0, 0, 0, 6, 0.4, 4)]
        teile += [(x, 0.4, z, 0.45, 2.4, 0.45) for z in (1.5, -1.5) for x in (-2.5, -1.25, 0, 1.25, 2.5)]
        return teile + [(0, 2.8, 0, 6, 0.5, 4), (0, 3.3, 0, 4.5, 0.4, 3), (0, 3.7, 0, 2.5, 0.4, 2)]
    ecken = [(math.cos(i * math.tau / 10) * 2.7, math.sin(i * math.tau / 10) * 2.7) for i in range(10)]
    return [(x, h, z, 1, 1.1, 1) for h in (0, 1.2, 2.4) for x, z in ecken]     # Arena


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Zeitreise 3D")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 30)
    gross = pygame.font.Font(None, 54)
    sterne = [(random.randrange(W), random.randrange(330)) for _ in range(100)]

    def text(t, x, y, f=font, farbe=(245, 245, 255)):
        b = f.render(t, True, farbe)
        screen.blit(b, b.get_rect(center=(x, y)))

    def quader(x, y, z, b, h, t, farbe, winkel):
        def punkt(px, py, pz):
            rx = px * math.cos(winkel) - pz * math.sin(winkel)
            rz = px * math.sin(winkel) + pz * math.cos(winkel)
            f = 600 / (rz + 13)
            return (W / 2 + rx * f, 210 + (4.2 - py) * f)

        e = [(x + sx * b / 2, z + sz * t / 2) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        seiten = []
        for i in range(4):
            (ax, az), (bx, bz) = e[i], e[(i + 1) % 4]
            tiefe = (ax + bx) / 2 * math.sin(winkel) + (az + bz) / 2 * math.cos(winkel)
            seiten.append((tiefe, [punkt(ax, y, az), punkt(bx, y, bz), punkt(bx, y + h, bz), punkt(ax, y + h, az)]))
        for nummer, (_, flaeche) in enumerate(sorted(seiten, key=lambda s: -s[0])):
            if nummer >= 2:                          # nur die zwei vorderen Seiten
                hell = 0.55 if nummer == 2 else 0.75
                pygame.draw.polygon(screen, [int(c * hell) for c in farbe], flaeche)
                pygame.draw.polygon(screen, (60, 45, 40), flaeche, 1)
        deckel = [punkt(px, y + h, pz) for px, pz in e]
        pygame.draw.polygon(screen, farbe, deckel)
        pygame.draw.polygon(screen, (60, 45, 40), deckel, 1)

    zustand, welt, fragen, nr, antworten, richtig_n, meldung, tick = "menu", 0, [], 0, [], 0, "", 0

    gold, joker, uhr, serie, jagd_zeit, korb = 0, 2, 0, 0, 0, W // 2
    dinge, funken, jagden = [], [], set()

    def neue_frage():
        nonlocal antworten, zustand, uhr, jagd_zeit
        if nr in (3, 6) and nr not in jagden:          # Bonusrunde: Schatzjagd
            jagden.add(nr)
            dinge.clear()
            jagd_zeit, zustand = 10 * 60, "jagd"
            return
        uhr = 20 * 60
        if nr >= len(fragen):
            zustand = "ende"
        else:
            antworten = random.sample(fragen[nr][1:], 3)
            zustand = "frage"

    while True:
        clock.tick(60)
        tick += 1
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            if e.type != pygame.KEYDOWN:
                continue
            tasten = (pygame.K_1, pygame.K_2, pygame.K_3)
            if zustand == "menu" and e.key in tasten:
                welt = tasten.index(e.key)
                fragen, nr, richtig_n = random.sample(WELTEN[welt][2], 7), 0, 0
                gold, joker, serie = 0, 2, 0
                jagden.clear()
                neue_frage()
            elif zustand == "frage" and e.key == pygame.K_j and joker and len(antworten) == 3:
                joker -= 1
                antworten.remove(random.choice([a for a in antworten if a != fragen[nr][1]]))
            elif zustand == "frage" and e.key in tasten[:len(antworten)]:
                loesung = fragen[nr][1]
                if antworten[tasten.index(e.key)] == loesung:
                    richtig_n += 1
                    serie += 1
                    gewinn = 10 + uhr // 60 + 5 * (serie - 1)
                    gold += gewinn
                    meldung = f"Richtig! +{gewinn} Gold.  {random.choice(FAKTEN[welt])}"
                    funken.extend([W / 2, 200, random.uniform(-5, 5), random.uniform(-6, 3), 50] for _ in range(60))
                else:
                    meldung = f"Richtig wäre: {loesung}"
                    serie = 0
                    fragen.append(fragen[nr])            # kommt später noch einmal
                zustand = "antwort"
            elif zustand == "antwort" and e.key == pygame.K_RETURN:
                nr += 1
                neue_frage()
            elif zustand == "ende" and e.key == pygame.K_RETURN:
                zustand = "menu"

        if zustand == "frage":
            uhr -= 1
            if uhr <= 0:
                meldung, serie, zustand = f"Zeit um! Richtig wäre: {fragen[nr][1]}", 0, "antwort"
                fragen.append(fragen[nr])

        screen.fill((25, 30, 70))
        for s in sterne:
            pygame.draw.circle(screen, (180, 190, 230), s, 1)
        pygame.draw.circle(screen, (255, 210, 120), (770, 210), 40)
        pygame.draw.rect(screen, (110, 85, 55), (0, 400, W, H - 400))

        if zustand == "jagd":
            jagd_zeit -= 1
            k = pygame.key.get_pressed()
            korb = max(50, min(W - 50, korb + (k[pygame.K_RIGHT] - k[pygame.K_LEFT]) * 9))
            if jagd_zeit % 25 == 0:
                dinge.append([random.randrange(60, W - 60), 60, random.random() < 0.3])
            for d in dinge[:]:
                d[1] += 4.5
                x, y, skorpion = d
                if skorpion:
                    pygame.draw.circle(screen, (60, 20, 20), (x, y), 16)
                    for seite in (-1, 1):
                        for bein in (-10, 0, 10):
                            pygame.draw.line(screen, (60, 20, 20), (x, y), (x + seite * 28, y + bein), 4)
                    pygame.draw.circle(screen, (230, 50, 50), (x, y), 6)
                else:
                    pygame.draw.circle(screen, (255, 205, 50), (x, y), 16)
                    pygame.draw.circle(screen, (180, 130, 20), (x, y), 16, 3)
                if 500 < y < 530 and abs(x - korb) < 65:
                    gold = max(0, gold - 15) if skorpion else gold + 10
                    dinge.remove(d)
                elif y > H:
                    dinge.remove(d)
            pygame.draw.rect(screen, (190, 120, 60), (korb - 60, 515, 120, 40), border_radius=14)
            text("SCHATZJAGD! Fange Gold, meide Skorpione (Pfeiltasten)", W // 2, 30, farbe=(255, 215, 110))
            text(f"Gold {gold}    Zeit {jagd_zeit // 60 + 1}", W // 2, 65)
            if jagd_zeit <= 0:
                neue_frage()
        elif zustand == "menu":
            text("ZEITREISE 3D", W // 2, 100, gross, (255, 215, 110))
            for i, (name, farbe, _) in enumerate(WELTEN):
                text(f"{i + 1}:  {name}", W // 2, 200 + i * 60, gross, farbe)
            text("Drücke 1, 2 oder 3", W // 2, 450)
        else:
            name, farbe, _ = WELTEN[welt]
            plan = bauplan(welt)
            anzahl = round(len(plan) * richtig_n / 7)
            winkel = tick * 0.008
            teile = plan[:anzahl]
            # zuerst nach Höhe, dann von hinten nach vorne zeichnen
            teile.sort(key=lambda q: (q[1], -(q[0] * math.sin(winkel) + q[2] * math.cos(winkel))))
            for q in teile:
                quader(*q, farbe, winkel)
            text(f"{name}    Bauwerk: {richtig_n}/7", W // 2, 28, farbe=farbe)
            if zustand == "ende":
                rang = "Kaiser" if gold >= 300 else "Entdecker" if gold >= 180 else "Lehrling"
                text(f"Bauwerk fertig!  {gold} Gold  -  Dein Rang: {rang}", W // 2, 90, farbe=(140, 255, 170))
                if tick % 20 == 0:                   # Feuerwerk
                    fx, fy = random.randrange(150, 750), random.randrange(100, 300)
                    funken.extend([fx, fy, random.uniform(-4, 4), random.uniform(-4, 4), 45] for _ in range(50))
                text("ENTER: neue Reise", W // 2, 560)
            else:
                pygame.draw.rect(screen, (20, 20, 45), (90, 425, 720, 165), border_radius=12)
                text(fragen[nr][0], W // 2, 450, farbe=(255, 220, 100))
                for i, a in enumerate(antworten, 1):
                    text(f"{i}:  {a}", W // 2, 455 + i * 30)
                if zustand == "antwort":
                    text("ENTER: weiter", W // 2, 575, farbe=(140, 255, 170))
                    hinweis = font.render(meldung, True, (140, 255, 170))
                    if hinweis.get_width() > W - 20:
                        hinweis = pygame.transform.smoothscale(hinweis, (W - 20, 18))
                    screen.blit(hinweis, hinweis.get_rect(center=(W // 2, 405)))
                else:
                    pygame.draw.rect(screen, (255, 140, 60), (90, 415, 720 * uhr // (20 * 60), 7))
                    text(f"J: Joker ({joker})", 770, 575, farbe=(170, 190, 255))
                text(f"Gold {gold}", 80, 28, farbe=(255, 215, 80))
        for f in funken[:]:
            f[0] += f[2]
            f[1] += f[3]
            f[3] += 0.1
            f[4] -= 1
            pygame.draw.circle(screen, (255, 120 + f[4] * 2, 90), (f[0], f[1]), 3)
            if f[4] <= 0:
                funken.remove(f)
        pygame.display.flip()


if __name__ == "__main__":
    main()