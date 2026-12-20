"""Zweitsimulation des Knotens auf einem anderen Rechenweg: Ereignisliste mit ausdrücklicher Warteschlange statt Freizeit-Heap.

Der Kern (`qak_algorithm.knoten`) hält je Bediener eine Freizeit und lässt jede Ankunft den frühesten wählen. Hier laufen Ankünfte und Abgänge
als Ereignisse in der Zeitfolge ab; wartende Fahrzeuge stehen in einer Schlange und werden beim Abgang eines Bedieners der Reihe nach gestartet.
Bei gleicher Zeit geht ein Abgang einer Ankunft voraus (der Bediener ist dann frei, das ankommende Fahrzeug wartet nicht)."""

from collections import deque


def ereignisliste(ankuenfte, bedienzeiten, c):
    n = len(ankuenfte)
    a = [float(x) for x in ankuenfte]
    s = [float(x) for x in bedienzeiten]
    warten = [None] * n
    belegt = []            # Endzeiten der gerade bedienten Fahrzeuge (höchstens c)
    schlange = deque()
    i = 0
    while i < n or schlange:
        t_ab = min(belegt) if belegt else float("inf")
        t_an = a[i] if i < n else float("inf")
        if t_ab <= t_an:
            belegt.remove(t_ab)
            if schlange:
                j = schlange.popleft()
                warten[j] = t_ab - a[j]
                belegt.append(t_ab + s[j])
        else:
            if len(belegt) < c and not schlange:
                warten[i] = 0.0
                belegt.append(t_an + s[i])
            else:
                schlange.append(i)
            i += 1
    return warten
