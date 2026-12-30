# Classification de conduite et dynamique

## Règles et ordre de priorité
1. Données invalides : unknown (le pipeline strict rejette les séries non finies en amont).
2. Vitesse <=2 km/h : stationary_or_slow, même à puissance élevée.
3. P<-20 W : negative_power (pas une preuve de régénération).
4. |P|<=20 W : coast_candidate.
5. P>=100 W : propulsion_candidate.
6. Sinon transition.

Classifier les intervalles entre observations : découper aux frontières, moyenne de puissance interpolée, vitesse maintenue au premier échantillon original ; énergie moyenne × durée /3600. Résumer par phase et secteur. Les catégories peuvent changer lors d'un découpage supplémentaire ; seule la conservation globale est assurée. Les seuils expérimentaux ne sont pas une mesure de couple ou d'état de la commande moteur.

![Phases S2 — notebook 03](../assets/driving_S2.png)

S2 : temps propulsion T1 93,410 s, T2 144,205 s (+50,795 s), énergie de cette phase 10,500 vs 14,662 Wh. Coast T1 82,400 s, T2 49,120 s. Sensibilité coast à 10/20/30/50 W : T1 78,21/82,40/83,18/84,48 s ; T2 45,60/49,12/50,21/51,12 s. Interprétation stable dans cette plage pour ces deux tours seulement.

## Dynamique
Différence centrée a(t)≈[v(t+h)-v(t-h)]/(2h), h=1 s, interpolation ; NaN aux frontières incomplètes. Non causale, lisse et retarde la disponibilité en live. Énergie cinétique spécifique e=v²/2 J/kg ; E=m e si masse connue. Accélération moyenne d'une fenêtre=(v_fin-v_début)/durée. La variation d'énergie cinétique n'est pas l'énergie électrique consommée.

| 150 premiers m de S2 | T1 | T2 |
|---|---:|---:|
| Vitesse entrée km/h | 35,300 | 23,073 |
| Vitesse sortie km/h | 27,700 | 32,500 |
| Accélération moyenne m/s² | -0,120 | +0,136 |
| Énergie électrique Wh | 0,026 | 2,813 |
| Variation cinétique J/kg | -18,472 | +20,211 |
| Temps propulsion candidate | 0 % | 95,89 % |

Sur 150 m avant et 150 m après G1 : T1 1,474 Wh, T2 3,923 Wh, delta 2,449 Wh. États initiaux différents (39 vs 28,6 km/h à l'entrée de cette fenêtre), donc pas de preuve de supériorité causale d'une stratégie. Sur T1, accélération négative ≈ force nette spécifique -0,120 N/kg, pas estimation directe de la traînée.

## Suite scientifique proposée
Masse totale pilote inclus, rayon roue, vitesse roue, commande/couple moteur, rendement, altitude/pente, vent et IMU. Modèle longitudinal m dv/dt = Fmot - Crr mg cos(theta) - 0,5 rho CdA v_rel² - mg sin(theta) - Ffrein. Néglige ici inerties de rotation et autres pertes. Coast-down contrôlé pour identifier paramètres, régression avec incertitude, puis intégration d'ODE et optimisation sous contrainte de temps/énergie ; validation indépendante avant recommandation de conduite. Notebook physique avancé distinct du moteur de chronométrage.
