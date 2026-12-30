# Calcul énergétique et résultats historiques

P(t)=U(t)I(t), avec unités normalisées V, A, W. Historique : hypothèses mV/mA/J et vitesse km/h à l'audit ; vérifier sur instrumentation réelle. Intégrer P sur [a,b] en interpolant les valeurs aux deux frontières et en appliquant les trapèzes aux échantillons intérieurs. E(Wh)=E(J)/3600. Distance intégrée (m)=∫v(m/s)dt ; convertir en km. Vitesse moyenne = distance/temps ×3,6 en km/h, puissance moyenne = E(J)/temps. Consommation Wh/km=E(Wh)/d(km), efficacité km/kWh=1000*d/E(Wh) si E>0. Ne pas additionner les ratios ; les recalculer sur les totaux. Énergie nette signée ≠ énergie brute consommée si récupération.

| Tour | Temps s | Distance GPS m | Distance intégrée km | Wh | Wh/km | km/kWh |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 503,283 | 3816,033 | 3,769 | 43,980 | 11,669 | 85,697 |
| 2 | 592,368 | 3822,783 | 3,761 | 41,367 | 10,999 | 90,917 |

T2 : consommation kilométrique -5,74 %, durée +17,7 %. Ce n'est pas une preuve de causalité ni de conformité aux contraintes de compétition.

| Secteur | T1 s | T2 s | T1 Wh | T2 Wh |
|---|---:|---:|---:|---:|
| S1 | 119,090 | 163,401 | 17,611 | 12,774 |
| S2 | 198,300 | 228,705 | 11,030 | 15,339 |
| S3 | 185,893 | 200,262 | 15,340 | 13,254 |

S2 : +4,309667 Wh et +30,404899 s. Les premiers 150 m de référence contribuent +2,78694 Wh (64,7 % de l'écart net S2), +1,645 s. Décomposition en zones comparables : ni extrapolation aux autres tours ni conclusion sur le pilote sans contrôler l'état initial.

![Deltas temporels et énergétiques du secteur 2 — notebook 03](../assets/spatial_delta_S2.png)

![Compromis énergie-temps — notebook 03](../assets/energy_time_S2.png)

Conservation : somme des secteurs = tour pour temps, distance intégrée et énergie ; somme des bins = secteur pour temps et énergie ; résidus observés jusqu'à environ 7,1e-15 Wh, effet de l'arithmétique flottante. Cela valide le découpage, pas la précision absolue des capteurs.
