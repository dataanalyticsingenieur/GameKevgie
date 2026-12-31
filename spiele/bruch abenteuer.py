import math
import random
from fractions import Fraction
import pygame

W, H = 900, 600
Z = random.randint


def dez(wert, stellen=2):
    return f"{wert:.{stellen}f}".replace(".", ",")


def echt():
    """Zufälliger gekürzter Bruch zwischen 0 und 1."""
    n = random.choice((3, 4, 5, 6, 8))
    z = random.choice([i for i in range(1, n) if math.gcd(i, n) == 1])
    return z, n


def fang(frage, richtig, *falsch):
    antworten = [str(richtig)]
    for f in map(str, falsch):
        if f not in antworten:
            antworten.append(f)
    k = 1
    while len(antworten) < 3:           # Notfall: weitere falsche Antwort
        f = f"{richtig} + {k}"
        antworten.append(f)
        k += 1
    return ("fang", frage, str(richtig), random.sample(antworten[:3], 3))


# ---------- Kapitel 1 ----------
def anteile():
    z, n = echt()
    return ("schoko", f"Färbe {z}/{n} der Schokolade.", n, z)


def gemischt():
    n, g, r = Z(3, 7), Z(1, 4), 1
    r = Z(1, n - 1)
    return fang(f"Schreibe {g * n + r}/{n} als gemischte Zahl.", f"{g} {r}/{n}", f"{g + 1} {r}/{n}", f"{g} {r}/{n + 1}")


def quotient():
    a, b = Z(2, 7), Z(8, 12)
    return fang(f"{a} Pizzen für {b} Kinder. Wie viel bekommt jedes?", f"{a}/{b}", f"{b}/{a}", f"1/{b}")


def erweitern():
    z, n = echt()
    k = Z(2, 5)
    return fang(f"Erweitere {z}/{n} mit {k}.", f"{z * k}/{n * k}", f"{z + k}/{n + k}", f"{z * k}/{n}")


def kuerzen():
    z, n = echt()
    k = Z(2, 6)
    return fang(f"Kürze {z * k}/{n * k} so weit wie möglich.", f"{z}/{n}", f"{z}/{n + 1}", f"{z + 1}/{n}")


def teil():
    z, n = echt()
    g = n * Z(3, 12)
    r = g // n * z
    return fang(f"Wie viel sind {z}/{n} von {g} Äpfeln?", r, r + g // n, r + 1)


def ganzes():
    z, n = echt()
    t = Z(2, 9)
    return fang(f"{z}/{n} der Klasse sind {z * t} Kinder. Wie viele sind es alle?", n * t, n * t - t, n * t + t)


def anteil():
    z, n = echt()
    k = Z(2, 5)
    return fang(f"{z * k} von {n * k} Losen gewinnen. Welcher Anteil ist das?", f"{z}/{n}", f"{n}/{z}", f"{z}/{n + z}")


def prozent():
    z, n = random.choice(((1, 2), (1, 4), (3, 4), (1, 5), (2, 5), (3, 10), (7, 20)))
    p = 100 * z // n
    return fang(f"Wie viel Prozent sind {z}/{n}?", f"{p} %", f"{p + 5} %", f"{z * 10 + n} %")


def mischung():
    s, w, k = 1, Z(2, 5), Z(2, 6)
    return fang(f"Saft : Wasser = 1 : {w}. Du hast {k} Becher Saft. Wie viel Wasser?", k * w, k * w - 1, k * w + k)


# ---------- Kapitel 2 ----------
def strahl():
    n = random.choice((4, 5, 8, 10))
    z = Z(1, 2 * n - 1)
    return ("strahl", f"Klicke auf {z}/{n} am Zahlenstrahl.", n, z)


def primfaktoren():
    a, b = random.sample((2, 3, 5, 7), 2)
    return fang(f"Kürze (2·{a}·3) / (2·{b}·3)", f"{a}/{b}", f"{b}/{a}", f"{2 * a}/{3 * b}")


def ordnen():
    werte = random.sample([Fraction(1, 6), Fraction(1, 3), Fraction(1, 2), Fraction(3, 5),
                           Fraction(3, 4), Fraction(7, 8), Fraction(5, 4)], 4)
    return ("ballon", "Platze die Ballons: vom kleinsten zum größten Bruch!",
            [(str(w), w) for w in werte])


def plus_minus():
    n = random.choice((4, 6, 8, 12))
    a, b = Z(2, n - 1), Z(1, n - 1)
    if random.random() < 0.5:
        a, b = max(a, b), min(a, b)
        if a == b:
            a += 1
        return fang(f"{a}/{n} - {b}/{n} = ?", f"{a - b}/{n}", f"{a + b}/{n}", f"{a - b}/{2 * n}")
    return fang(f"{a}/{n} + {b}/{n} = ?", f"{a + b}/{n}", f"{a + b}/{2 * n}", f"{a + b + 1}/{n}")


def ungleich():
    a, b = random.sample((2, 3, 4, 5), 2)
    r = Fraction(1, a) + Fraction(1, b)
    return fang(f"1/{a} + 1/{b} = ?", r, f"2/{a + b}", f"1/{a * b}")


def musik():
    return fang(*random.choice((
        ("Wie viele Viertelnoten ergeben eine ganze Note?", 4, 2, 8),
        ("Wie viele Achtelnoten ergeben eine halbe Note?", 4, 2, 8),
        ("Viertel + Viertel ist eine ...", "halbe Note", "ganze Note", "Achtelnote"))))


def stellenwert():
    e, z, h = random.sample(range(1, 10), 3)
    return fang(f"Welche Zahl ist {e} Einer, {z} Zehntel, {h} Hundertstel?", f"{e},{z}{h}", f"{e},{h}{z}", f"{e}{z},{h}")


def umformen():
    z, n = random.choice(((1, 2), (1, 4), (3, 4), (2, 5), (7, 20), (9, 25)))
    return fang(f"Schreibe {z}/{n} als Dezimalzahl.", dez(z / n), f"{z},{n}", dez(z / n / 10, 3))


def vergleichen():
    werte = random.sample((0.05, 0.45, 0.5, 0.504, 0.55, 1.05, 1.5), 4)
    return ("ballon", "Platze die Ballons: von klein nach groß!",
            [(f"{w:g}".replace(".", ","), w) for w in werte])


def runden():
    x = Z(100, 999) * 10 + Z(1, 9)          # in Tausendsteln
    r = (x + 5) // 10
    return fang(f"Runde {dez(x / 1000, 3)} auf Hundertstel.", dez(r / 100), dez((r + 1) / 100), dez((r - 1) / 100))


def diagramm():
    werte = random.sample(range(2, 10), 3)
    return fang(f"Säulen: Anna {werte[0]}, Ben {werte[1]}, Cem {werte[2]}. Höchste minus niedrigste?",
                max(werte) - min(werte), max(werte) + min(werte), max(werte))


def gang():
    hinten, k = random.choice((12, 14, 16)), Z(2, 4)
    return fang(f"Vorne {hinten * k} Zähne, hinten {hinten}. Wie oft dreht sich das Hinterrad pro Kurbeldrehung?",
                k, k + 1, hinten * k - hinten + 1)


def dezimal_rechnen():
    a, b = Z(105, 900), Z(5, 99)
    op = random.choice("+-")
    r = a + b if op == "+" else a - b
    return fang(f"{dez(a / 100)} {op} {dez(b / 100)} = ?", dez(r / 100), dez((r + 10) / 100), dez((r - 1) / 100))


WELTEN = [
    ("Apfelinsel: Anteile und Brüche", [anteile, gemischt, quotient, anteile]),
    ("Zauberlabor: Erweitern und Kürzen", [erweitern, kuerzen, erweitern, kuerzen]),
    ("Marktplatz: Anteile bei Größen", [teil, ganzes, anteil, prozent, mischung]),
    ("Zahlenstrahl-Berg", [strahl, primfaktoren, ordnen, strahl]),
    ("Musikwald: Brüche addieren", [plus_minus, musik, ungleich, plus_minus]),
    ("Komma-Stadt: Dezimalzahlen", [stellenwert, umformen, vergleichen, runden]),
    ("Radrennen: Alles zusammen", [diagramm, gang, dezimal_rechnen, vergleichen, dezimal_rechnen]),
]


# ---------- Kapitel 3: Winkel und Abbildungen ----------
def winkelart():
    w, name = random.choice(((Z(10, 80), "spitz"), (90, "recht"), (Z(100, 170), "stumpf")))
    return ("fang", f"Ein Winkel von {w}° ist ...", name, ["spitz", "recht", "stumpf"])


def winkelsumme():
    a = Z(2, 16) * 10
    return fang(f"Wie viel fehlt von {a}° bis zum gestreckten Winkel?", f"{180 - a}°", f"{360 - a}°", f"{190 - a}°")


def kreis():
    n = random.choice((3, 4, 5, 6, 8, 10, 12))
    return fang(f"Kreis in {n} gleiche Ausschnitte: Mittelpunktswinkel?", f"{360 // n}°", f"{180 // n}°", f"{360 // n + 10}°")


def spiegeln():
    a, b = Z(1, 6), Z(1, 6)
    if random.random() < 0.5:
        return fang(f"Spiegle ({a}|{b}) an der y-Achse.", f"(-{a}|{b})", f"({a}|-{b})", f"(-{a}|-{b})")
    return fang(f"Spiegle ({a}|{b}) am Ursprung.", f"(-{a}|-{b})", f"(-{a}|{b})", f"({a}|-{b})")


def verschieben():
    a, b, c = Z(1, 6), Z(1, 6), Z(1, 4)
    return fang(f"Verschiebe ({a}|{b}) um {c} nach rechts.", f"({a + c}|{b})", f"({a}|{b + c})", f"({a - c}|{b})")


# ---------- Kapitel 4: Mal und geteilt ----------
def mal():
    a, b = echt(), echt()
    r = Fraction(*a) * Fraction(*b)
    return fang(f"{a[0]}/{a[1]} · {b[0]}/{b[1]} = ?", r, r + 1, r / 2)


def geteilt():
    a, k = echt(), Z(2, 5)
    r = Fraction(*a) / k
    return fang(f"{a[0]}/{a[1]} : {k} = ?", r, Fraction(*a) * k, r / 2)


def stufen():
    x, s = Z(11, 99), random.choice((10, 100))
    return fang(f"{dez(x / 10, 1)} · {s} = ?", x * s // 10, x * s, x * s * 10)


def dezmal():
    a, b = Z(2, 9), Z(2, 9)
    return fang(f"0,{a} · 0,{b} = ?", dez(a * b / 100), dez(a * b / 10), dez((a * b + 10) / 100))


def periode():
    return fang(*random.choice((("1/3 als Dezimalzahl?", "0,333...", "0,3", "0,13"),
                                ("1/9 als Dezimalzahl?", "0,111...", "0,9", "0,19"),
                                ("2/3 als Dezimalzahl?", "0,666...", "0,23", "0,6"))))


def gesetze():
    a, b, c = Z(3, 9), Z(11, 19), Z(1, 9)
    return fang(f"{a} · {b} + {a} · {c} = ?", a * (b + c), a * b + c, a * (b + c) + a)


# ---------- Kapitel 5: Zuordnungen und Daten ----------
def tabelle():
    p, a, b = Z(2, 6), Z(2, 4), Z(5, 9)
    return fang(f"{a} Eis kosten {a * p} €. Was kosten {b} Eis?", f"{b * p} €", f"{b * p + p} €", f"{b * p - p} €")


def mittel():
    m, d = Z(5, 12), Z(1, 4)
    return fang(f"Mittelwert von {m - d}, {m} und {m + d}?", m, m + d, 3 * m)


def haeufigkeit():
    k = random.choice((2, 4, 5, 10))
    return fang(f"{k} von {k * 5} Kindern kommen mit Rad. Relative Häufigkeit?", "20 %", "50 %", "5 %")


# ---------- Kapitel 6: Zufall ----------
def wuerfel():
    return fang(*random.choice((("Würfel: Wahrscheinlichkeit für eine 6?", "1/6", "1/2", "6/6"),
                                ("Würfel: Wahrscheinlichkeit für gerade Zahl?", "1/2", "1/3", "1/6"),
                                ("Würfel: Wahrscheinlichkeit für mehr als 4?", "1/3", "2/3", "1/4"),
                                ("Münze: Wahrscheinlichkeit für Kopf?", "1/2", "1/4", "1/1"))))


def urne():
    r, b = Z(1, 4), Z(5, 7)
    return fang(f"{r} rote und {b} blaue Kugeln. P(rot)?", f"{r}/{r + b}", f"{r}/{b}", f"{b}/{r + b}")


KAPITEL = [
    ("Brüche", [quotient, gemischt, erweitern, kuerzen, teil, ganzes, anteil, prozent, mischung]),
    ("Plus und Minus", [plus_minus, ungleich, musik, stellenwert, umformen, runden, gang, dezimal_rechnen]),
    ("Winkel", [winkelart, winkelsumme, kreis, spiegeln, verschieben]),
    ("Mal und Geteilt", [mal, geteilt, stufen, dezmal, periode, gesetze]),
    ("Daten", [tabelle, mittel, haeufigkeit, diagramm]),
    ("Zufall", [wuerfel, urne]),
]


def p3d(x, h, z):
    f = 500 / (z + 6)
    return (W / 2 + x * f, 220 + (3 - h) * f)


def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Mathe-Torlauf 3D")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 34)

    def text(t, pos, farbe=(255, 255, 255)):
        b = font.render(str(t), True, farbe)
        screen.blit(b, b.get_rect(center=pos))

    zustand, kap, aufgabe, spur, x, z, punkte, leben, meldung, lauf = "menu", 0, None, 1, 0, 40, 0, 3, "", 0
    while True:
        clock.tick(60)
        for e in pygame.event.get():
            if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                pygame.quit()
                return
            if e.type != pygame.KEYDOWN:
                continue
            tasten = (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5, pygame.K_6)
            if zustand == "menu" and e.key in tasten:
                kap = tasten.index(e.key)
                zustand, punkte, leben, meldung, z, spur = "spiel", 0, 3, "", 40, 1
                aufgabe = random.choice(KAPITEL[kap][1])()
            elif zustand == "spiel" and e.key == pygame.K_LEFT:
                spur = max(0, spur - 1)
            elif zustand == "spiel" and e.key == pygame.K_RIGHT:
                spur = min(2, spur + 1)
            elif zustand == "ende" and e.key == pygame.K_RETURN:
                zustand = "menu"

        screen.fill((20, 20, 55))
        if zustand == "menu":
            text("MATHE-TORLAUF 3D  -  Wähle mit 1 bis 6", (W // 2, 120), (255, 220, 90))
            for i, (name, _) in enumerate(KAPITEL):
                text(f"{i + 1}:  {name}", (W // 2, 200 + i * 50))
        elif zustand == "ende":
            text(f"Spiel vorbei! Punkte: {punkte}   ENTER: Menü", (W // 2, H // 2))
        else:
            lauf += 1
            x += ((spur - 1) * 3 - x) * 0.2
            z -= 0.09 + min(punkte, 20) * 0.003          # langsam schneller
            pygame.draw.polygon(screen, (70, 50, 130), [p3d(-4.5, 0, -2), p3d(4.5, 0, -2), p3d(4.5, 0, 45), p3d(-4.5, 0, 45)])
            for i in range(12):
                s = (i * 4 - lauf * 0.12) % 48 - 2
                pygame.draw.line(screen, (90, 200, 255), p3d(-4.5, 0, s), p3d(4.5, 0, s), 2)
            for i, antwort in enumerate(aufgabe[3]):      # drei Tore
                gx = (i - 1) * 3
                ecken = [p3d(gx - 1.3, 0, z), p3d(gx - 1.3, 2.5, z), p3d(gx + 1.3, 2.5, z), p3d(gx + 1.3, 0, z)]
                pygame.draw.lines(screen, (255, 180, 60), False, ecken, max(3, int(60 / (z + 6))))
                text(antwort, p3d(gx, 3, z))
            f = 500 / 6
            hops = abs(math.sin(lauf * 0.2)) * 0.2
            pygame.draw.circle(screen, (90, 220, 255), p3d(x, 0.6 + hops, 0), f * 0.5)
            pygame.draw.circle(screen, (255, 255, 255), p3d(x, 1.35 + hops, 0), f * 0.3)
            text(aufgabe[1], (W // 2, 45), (255, 220, 90))
            text(f"{KAPITEL[kap][0]}   Punkte {punkte}   Leben {leben}", (W // 2, 90))
            text(meldung, (W // 2, 130), (140, 255, 170))
            if z <= 0:
                if aufgabe[3][spur] == aufgabe[2]:
                    punkte += 1
                    meldung = "Richtig!"
                else:
                    leben -= 1
                    meldung = f"Richtig wäre: {aufgabe[2]}"
                z = 40
                aufgabe = random.choice(KAPITEL[kap][1])()
                if leben == 0:
                    zustand = "ende"
        pygame.display.flip()


if __name__ == "__main__":
    main()