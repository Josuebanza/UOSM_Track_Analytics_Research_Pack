# Tests et preuves de validation

**Résultat utilisateur :** terminal 84 passed in 1.45s puis 1.26s ; notebook 04 : 84 passed in 0.73s, exit code 0. Aucun skipped indiqué. Le notebook 03 conserve une ancienne sortie Pytest à 47 ; le terminal et 04 sont les preuves plus récentes. Il ne s'agit pas d'une mesure de couverture de lignes.

| Module | Tests |
|---|---:|
| geometry | 7 |
| numerics | 3 |
| gates | 11 |
| track | 12 |
| race | 10 |
| energy | 4 |
| spatial | 12 |
| driving | 6 |
| physics | 6 |
| pipeline + adapter (synthétiques) | 12 |
| historique (7 tables) | 1 |
| Total | 84 |

## Reproduire le test historique
`python -m pytest tests/test_historical_pipeline.py -v -rs`. Fixtures : `SEM_2023_normalized.csv`, `SEM_2023_track_model.json` et les sept fichiers ci-dessous dans `data/processed/`. Comparaison de toutes les colonnes historiques attendues et des nombres de lignes, tri par clés ; valeurs numériques tolérance absolue 1e-6, relative 0 ; booléens et chaînes comparés. Des fichiers manquants provoquent skip ; une CI obligatoire doit les exiger. Le test ne vérifie pas toutes les colonnes nouvelles et ne constitue pas une vérité terrain.

| Table | CSV de référence |
|---|---|
| gate_events | SEM_2023_all_gate_events.csv |
| lap_performance | SEM_2023_lap_performance.csv |
| sectors | SEM_2023_sector_intervals.csv |
| sector_performance | SEM_2023_sector_performance.csv |
| matching_quality | SEM_2023_matching_quality.csv |
| spatial_performance | SEM_2023_spatial_performance.csv |
| driving_phases | SEM_2023_driving_phase_summary.csv |

Notebook 03 : Batch/Stream cohérents, régression Track, chronométrage, énergie, matching et spatial, puis cinq régressions : `SEM_2023_driving_phase_summary.csv`, `SEM_2023_S2_driving_strategy.csv`, `SEM_2023_vehicle_dynamics.csv`, `SEM_2023_extended_energy_analysis.csv`, `SEM_2023_phase_sensitivity.csv`. Les analyses ciblées et sensibilité sont démontrées dans le notebook 03, pas toutes orchestrées par la fonction pipeline. Conservation temps/énergie/distance confirmée selon niveau. Notebook 04 : GPS seul → 9 passages, 6 secteurs, aucun résultat énergétique de tour ; 500 lignes → aucun tour complet, warning. Gap max télémétrique observé 0,1100001 s ; pas une mesure des gaps de fix GPS.

## Mesure de performance exploratoire
Sur une exécution notebook 04 : pipeline 0,294 s (~68 570 lignes/s), sans spatial 0,150 s (49 % de temps en moins). Pas de répétitions, CPU/mémoire/version exacte ni percentile ; exclut réseau/API et ne mesure pas une latence live. Prévoir benchmark warmup, répétitions, median/p95, profiling et jeux de tailles différentes.

## Tests à ajouter
- Données réellement désordonnées, dupliquées, interrompues, fix invalide, GPS immobile puis reprise ; égalité de timestamps entre portes.
- Pistes proches/croisées, autres circuits, référence indépendante, perturbation et validation GPS RTK.
- Schémas CSV versionnés, signaux partiels, bornes, NaN, erreurs d'unités, conservation par fenêtre et politique de lacunes cohérente.
- DTO, tests API/WS, rejeu MQTT avec latence, reconnexion et backlog, isolation de sessions ; CI reproductible et évaluation sur nouvelles sessions.
