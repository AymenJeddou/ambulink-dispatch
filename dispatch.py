"""Test PFE AmbuLink (ING-01) : affecter 10 appels d'urgence à 5 ambulances.

Lancement : python dispatch.py  ->  tableau console + carte.png
"""
import math

import matplotlib.pyplot as plt

VITESSE_KMH = 40       # vitesse moyenne fixe
DUREE_INTERV = 30      # minutes sur place + prise en charge

# Données fictives (carte 20 x 20 km, coordonnées en km, heures en minutes)
AMBULANCES = [  # id, position, dispo_a = minute où elle est libre
    {"id": "A1", "pos": (3, 4),   "dispo_a": 0},
    {"id": "A2", "pos": (16, 3),  "dispo_a": 0},
    {"id": "A3", "pos": (10, 10), "dispo_a": 0},
    {"id": "A4", "pos": (4, 16),  "dispo_a": 0},
    {"id": "A5", "pos": (17, 17), "dispo_a": 0},
]
DEPARTS = {a["id"]: a["pos"] for a in AMBULANCES}  # gardé pour dessiner la carte
APPELS = [  # id, position, minute de l'appel, priorité (1 vitale, 2 urgente, 3 non urgente)
    {"id": "C01", "pos": (9, 11),  "heure": 0,  "prio": 2},
    {"id": "C02", "pos": (11, 9),  "heure": 2,  "prio": 1},
    {"id": "C03", "pos": (5, 5),   "heure": 5,  "prio": 3},
    {"id": "C04", "pos": (15, 15), "heure": 8,  "prio": 1},
    {"id": "C05", "pos": (2, 14),  "heure": 10, "prio": 2},
    {"id": "C06", "pos": (12, 12), "heure": 12, "prio": 1},
    {"id": "C07", "pos": (18, 6),  "heure": 15, "prio": 3},
    {"id": "C08", "pos": (7, 18),  "heure": 20, "prio": 2},
    {"id": "C09", "pos": (14, 2),  "heure": 25, "prio": 1},
    {"id": "C10", "pos": (8, 8),   "heure": 30, "prio": 3},
]


def trajet_min(a, b):
    """Temps de trajet en minutes entre deux points (distance euclidienne)."""
    return math.dist(a, b) / VITESSE_KMH * 60


def affecter(ambulances, appels):
    """Glouton : priorité puis heure d'appel ; on prend l'ambulance qui arrive le plus tôt."""
    resultats = []
    for appel in sorted(appels, key=lambda c: (c["prio"], c["heure"])):
        def arrivee(amb):  # l'ambulance part quand elle est libre ET que l'appel existe
            return max(amb["dispo_a"], appel["heure"]) + trajet_min(amb["pos"], appel["pos"])
        amb = min(ambulances, key=arrivee)
        t = arrivee(amb)
        resultats.append({"appel": appel, "amb": amb["id"], "depart": amb["pos"],
                          "arrivee": t, "reponse": t - appel["heure"]})
        amb["pos"], amb["dispo_a"] = appel["pos"], t + DUREE_INTERV  # mise à jour
    return resultats


def moyennes(res):
    """Temps de réponse moyen global et par priorité."""
    moy = lambda l: sum(r["reponse"] for r in l) / len(l)
    return moy(res), {p: moy([r for r in res if r["appel"]["prio"] == p]) for p in (1, 2, 3)}


def dessiner_carte(res):
    couleurs = dict(zip(DEPARTS, plt.cm.tab10.colors))
    fig, ax = plt.subplots(figsize=(8, 8))
    for aid, (x, y) in DEPARTS.items():
        ax.scatter(x, y, marker="s", s=140, color=couleurs[aid], edgecolor="black", zorder=3,
                   label=f"Ambulance {aid} (départ)")
    for r in res:  # res est dans l'ordre de traitement = ordre des interventions de chaque ambulance
        (x, y), c = r["appel"]["pos"], r["appel"]
        ax.annotate("", xy=(x, y), xytext=r["depart"], zorder=2,
                    arrowprops=dict(arrowstyle="->", color=couleurs[r["amb"]], lw=1.8))
        ax.scatter(x, y, s={1: 260, 2: 150, 3: 70}[c["prio"]], color="white",
                   edgecolor=couleurs[r["amb"]], linewidth=2, zorder=3)
        ax.annotate(f"{c['id']} P{c['prio']}", (x, y), xytext=(7, 7), textcoords="offset points", fontsize=8)
    for p, s in ((1, 260), (2, 150), (3, 70)):  # légende de taille des cercles
        ax.scatter([], [], s=s, color="white", edgecolor="gray", label=f"Appel priorité {p}")
    ax.set(xlim=(0, 20), ylim=(0, 20), xlabel="x (km)", ylabel="y (km)",
           title="Affectation des appels (flèche = trajet de l'ambulance)")
    ax.set_aspect("equal")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1), fontsize=8)
    fig.savefig("carte.png", dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    res = affecter(AMBULANCES, APPELS)
    print(f"{'Appel':<6}{'Prio':>5}{'Ambulance':>11}{'Arrivée (min)':>15}{'Réponse (min)':>15}")
    for r in res:
        print(f"{r['appel']['id']:<6}{r['appel']['prio']:>5}{r['amb']:>11}{r['arrivee']:>15.1f}{r['reponse']:>15.1f}")
    glob, par_prio = moyennes(res)
    print(f"\nTemps de réponse moyen : {glob:.1f} min")
    for p, m in par_prio.items():
        print(f"  priorité {p} : {m:.1f} min")
    dessiner_carte(res)
