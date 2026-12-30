# Limites connues, risques et dette technique

Priorités : P0 avant exposition API/ingestion réelle, P1 avant live course, P2 amélioration scientifique. Ce registre est une proposition de travail, non un engagement de l'équipe.

| Priorité | Limite / risque | Conséquence | Action et critère d'acceptation |
|---|---|---|---|
| P0 | Entrées strictes, signaux sur un seul axe, fix absent du contrat | Aucun traitement des capteurs partiellement invalides ; alignement implicite | Confirmer schéma V2, source/cadence/unité, modèle de qualité par signal et tests de conversion |
| P0 | `max_telemetry_gap_s=None` historique | Intégration sur lacunes | Fixer politique configurable et tests de gap ; conserver warning historique |
| P0 | `integrate_between` anciennement basé sur assert | Validations désactivables avec -O, cas vides peu explicites | Exceptions stables et tests invalides ; vérifier fichier local |
| P0 | Sorties dict/NumPy et clés tuple | Sérialisation non fiable telle quelle | DTO JSON explicites + null et état de disponibilité ; tests schémas |
| P0 | Gap d'un tour rejette toutes ses métriques mais spatial peut subsister par secteur ; skip spatial sans warning dédié | Disponibilité incohérente si agrégation naïve | Statut par branche/intervalle et raison de rejet, pas de faux zéro |
| P0 | Régressions d'une seule session et références historiques issues du même modèle | Biais partagé ; pas de vérité terrain | CI avec fixtures immuables et jeux indépendants, valider passages manuellement/RTK |
| P1 | Déduplication par changement de coordonnées | Perte de fixes immobiles, intervalles GPS gonflés | Utiliser ID/timestamp de fix et tests d'arrêts |
| P1 | Ordre strict et égalités d'événements | Rejet si confirmation décalée ou portes simultanées | Buffer/reorder, déduplication, politique d'événements tardifs et tests |
| P1 | Liste de séquence active non bornée en absence de G0 | Croissance mémoire | Timeout / limite d'événements et état invalidé explicite |
| P1 | Seuils GPS/portes expérimentaux, pas homologation | Faux/missed passages | Calibration multi-session, largeur et sens validés par équipe |
| P1 | Projection équirectangulaire locale | Distorsion, discontinuités géographiques | Comparer ENU/UTM/pyproj, documenter domaine d'usage |
| P1 | Map Matching exhaustif et monotone | Ambiguïtés de piste, recul masqué, O(NM) | Référence versionnée, contraintes de continuité, index spatial de segments, métriques d'ancrage |
| P1 | Pipeline batch, pas de service MQTT/WS | Aucun SLA live, pas de session concurrente réelle | Service live séparé avec buffers, métriques incrémentales, reprise après panne |
| P2 | Seuils Burn & Coast et découpage par intervalle | Attribution non stable par catégorie | Étiquettes canoniques ou découpe aux seuils, validation commande/couple |
| P2 | Différence centrée non causale | Retard / lissage | Estimateur causal testé, filtrage et fusion IMU/Hall |
| P2 | Masse/pente/vent/rendement inconnus | Pas de séparation des pertes ni optimisation causale | Coast-down contrôlé, instrumentation, modèle physique et validation |
| P2 | Benchmark ponctuel | Pas d'extrapolation fiable | Profiling, mémoire, tailles variées, répétitions, p95 |

À noter : le moteur peut déclarer un tour structurellement/physiquement plausible selon ses seuils sans que la compétition le reconnaisse. La sécurité de conduite, l'authentification réseau et les contraintes de compétition restent du ressort des équipes responsables.
