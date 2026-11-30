# Test PFE AmbuLink – ING-01 : dispatch d'ambulances

Affecter 10 appels d'urgence à 5 ambulances sur une carte fictive de 20 × 20 km, puis expliquer la logique.

## Lancer

```bash
pip install -r requirements.txt
python dispatch.py
```

Le script affiche le tableau des affectations dans la console et génère `carte.png`.

Hypothèses : distance euclidienne, vitesse moyenne 40 km/h, intervention de 30 min (sur place + prise en charge). Données codées en dur, donc résultat reproductible.

## Carte

![Carte des affectations](carte.png)

Carrés : position de départ des ambulances. Cercles : appels (plus le cercle est grand, plus l'appel est prioritaire). Flèches : trajet de chaque ambulance, dans l'ordre de ses interventions.

## Résultats

| Appel | Priorité | Ambulance | Arrivée (min) | Réponse (min) |
|-------|:-------:|:---------:|--------------:|--------------:|
| C02 | 1 | A3 | 4.1 | 2.1 |
| C04 | 1 | A5 | 12.2 | 4.2 |
| C06 | 1 | A4 | 25.4 | 13.4 |
| C09 | 1 | A2 | 28.4 | 3.4 |
| C01 | 2 | A1 | 13.8 | 13.8 |
| C05 | 2 | A3 | 49.6 | 39.6 |
| C08 | 2 | A1 | 54.7 | 34.7 |
| C03 | 3 | A5 | 63.5 | 58.5 |
| C07 | 3 | A2 | 66.8 | 51.8 |
| C10 | 3 | A4 | 63.9 | 33.9 |

Temps de réponse moyen : **25.5 min** (priorité 1 : 5.8 min, priorité 2 : 29.4 min, priorité 3 : 48.1 min).

Exemple du critère « arrive le plus tôt » : pour C06 (vital), A3 est la plus proche mais déjà occupée par C02 ; c'est A4, plus loin mais libre, qui arrive en premier.

## Logique

- **Critères** : on traite les appels par priorité médicale (1 vitale, puis 2, puis 3), et à priorité égale par heure d'appel.
- Pour chaque appel, on calcule l'heure d'arrivée de chaque ambulance = max(libre à, heure de l'appel) + trajet depuis sa position actuelle.
- On choisit celle qui arrive le plus tôt, pas forcément la plus proche : une ambulance proche mais occupée peut arriver plus tard qu'une autre plus loin mais libre.
- L'ambulance choisie se déplace sur le lieu de l'appel et reste occupée pendant l'intervention (30 min).
- **Limites** : algorithme glouton, chaque choix est bon localement mais l'optimum global n'est pas garanti.
- Distance à vol d'oiseau à vitesse constante (40 km/h), sans trafic ni réseau routier ; pas d'hôpital ni de retour à la base ; durée d'intervention fixe.
- Tous les appels sont connus à l'avance : une ambulance peut être réservée pour un appel vital tardif alors qu'elle aurait pu servir un appel non urgent plus tôt.
- **Améliorations** : optimisation globale (algorithme hongrois, ou OR-Tools pour le problème de tournées VRP) ; vrais temps de route (OSRM / OpenStreetMap).
- Réaffectation en temps réel à chaque nouvel appel ; prise en compte des hôpitaux, du type d'ambulance et de l'équipage.
- Prévision de la demande pour prépositionner les ambulances dans les zones à risque.
