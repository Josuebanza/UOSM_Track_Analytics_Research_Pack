# Géospatial : projection, portes, chronométrage et matching

## Projection locale
Avec angles en radians, rayon R=6 371 000 m : x = R cos(lat0)(lon-lon0), y = R(lat-lat0). Approximation équirectangulaire locale adaptée à l'étude d'une piste de quelques km ; pas de gestion de l'antiméridien ou de géodésie globale. Même origine pour toutes les portes et positions. GPS historique : conserver le premier point de chaque série de positions identiques (1 964 points sur 20 172 lignes), proxy de changement de position, **pas cadence de fix**. Peut supprimer des arrêts et gonfler les intervalles.

## Intersection et hystérésis
Pour trajectoire A→B et porte C→D, r=B-A, s=D-C, denom=cross(r,s), t=cross(C-A,s)/denom, u=cross(C-A,r)/denom. Intersection si t,u dans [0,1] à tolérance eps=1e-9 près, pas de solution unique pour parallèle/colinéaire. Q=A+t r ; t_cross=t_A+t(t_B-t_A). Le détecteur exclut t<=1e-9 pour limiter les doublons à un sommet, exige dot(B-A,direction)>0. Distance signée d=(P-centre)·direction, bande ±1 m, intervalle GPS maximal 2,5 s. Conserver la dernière intersection admissible entre ancre BEFORE et AFTER ; rejeter en cas de gap. Franchissement et confirmation sont distincts. Pas de guarantee contre trajectoires ambiguës, bruit ou crossings manqués. Une porte est finie : croiser la droite hors du segment ne suffit pas.

## RaceEngine
Attendre G0, puis G1,G2,G0 ; chaque retour à G0 clôt un candidat, même invalide, et démarre un nouveau candidat. Séquence exacte pour validité structurelle. Rejet physique historique si durée hors 300–900 s ou distance GPS hors 3500–4200 m. Un tour incomplet garde ses secteurs provisoires sans inventer un résultat complet. Le traitement batch trie les événements par temps de franchissement, alors que le stream les émet à confirmation ; l'ordre peut différer. Les bornes réelles sont expérimentales, pas officielles.

## Map Matching et rééchantillonnage
Extraire les trajectoires de secteurs avec interpolation de leurs deux extrémités. Premier tour valide comme référence, supprimer segments quasi nuls (< ou =1e-9 m). Pour chaque point P et segment A→B, calculer f=clip((P-A)·(B-A)/||B-A||²,0,1), Q=A+f(B-A), erreur=||P-Q||. Minimiser l'erreur sur les M segments ; abscisse s = longueur cumulée avant le segment + f×longueur. Coût O(NM) pour N points, vectorisation sur segments. Égalités départagées par premier minimum.

Ancrer début à 0 et fin à longueur de référence ; appliquer maximum cumulatif. Garder raw_s, erreur et recul corrigé. Cela ne prouve pas l'exactitude et peut masquer une marche arrière. Les diagnostics max erreur et max recul doivent rester <=15 m et <=5 m. Auto-comparaison du tour de référence : erreur nulle attendue, pas mesure indépendante.

Inverser s(t) avec `searchsorted(side="left")` : première arrivée pour un plateau intérieur, premières/dernières observations aux bornes globales ; les arrêts internes sont attribués au bin suivant. Bins de 50 m, dernier intervalle partiel, tous de durée positive. Intégrer la puissance sur les bornes temporelles. Les distances sont celles de référence.

| Secteur | Longueur de référence m | Erreur max T2 m | Recul max T2 m |
|---|---:|---:|---:|
| S1 | 1277,351 | 4,362 | 0,000 |
| S2 | 1274,134 | 5,912 | 3,203 |
| S3 | 1264,548 | 11,231 | 0,490 |

![Trajectoire réelle extraite du notebook 04](../assets/track_2023.png)
