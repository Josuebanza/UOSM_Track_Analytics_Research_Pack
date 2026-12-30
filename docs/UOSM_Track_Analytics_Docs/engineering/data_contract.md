# Contrat de données (Python interne, pas encore REST)

## Entrée canonique
| Champ | Unité | Requis | Contraintes |
|---|---|---|---|
| elapsed_s | s écoulées | oui | 1D, fini, >=0 au départ, strictement croissant, N>=2 |
| latitude_deg | degrés | oui | N valeurs finies, [-90,90] |
| longitude_deg | degrés | oui | N valeurs finies, [-180,180] |
| speed_ms | m/s | non | N valeurs finies >=0, ou None |
| power_W | W | non | N valeurs finies, signe conservé, ou None |

`TelemetrySession` copie les tableaux et les marque non inscriptibles (protection ordinaire, pas une frontière de sécurité). Tous les signaux partagent le même axe temporel. Colonne facultative absente acceptée, colonne présente mais vide/invalide rejetée par l'adaptateur. En-têtes du CSV historique : `elapsed_s`, `gps_latitude`, `gps_longitude`, `speed_ms`, `power_W`. Encodage UTF-8 avec BOM accepté ; virgule comme séparateur. CSV brut 2023 à points-virgules non accepté directement. Éviter les conversions implicites des mesures historiques `gps_utcTime` / `gps_dilution` mal formées.

V2 à confirmer avec Embedded : `ts` (ms UTC envisagées), `lat/lon`, `gs` (GPS) et `spd` (roue), `dist`, `v/i`, `fix`. Distinguer temps d'acquisition, de réception et relatif à la session ; confirmer unités, fréquence, fix/validité et signe de puissance. Ne pas fusionner arbitrairement vitesse roue et GPS. L'adaptateur V2 n'est pas implémenté.

## Circuit JSON
`track_id`, `projection=local_equirectangular`, `origin={latitude_deg,longitude_deg}`, `earth_radius_m=6371000`, `reference_length_m`, `gate_sequence`, `detection_parameters={band_m,max_interval_s}`, `gates` (liste de `gate_id,center,c,d,direction,width_m`). Les coordonnées des portes sont des mètres locaux. Centre = milieu des extrémités, largeur positive cohérente, direction unitaire perpendiculaire, IDs uniques, séquence fermée visitant chaque porte une fois. Origine identique pour toute session liée au circuit. Versionner le JSON.

## Configuration d'analyse
| Paramètre | Valeur SEM 2023 |
|---|---:|
| min/max_lap_distance_m | 3500 / 4200 |
| min/max_lap_duration_s | 300 / 900 |
| spatial_resolution_m | 50 |
| max_matching_error_m | 15 |
| max_backtracking_m | 5 |
| coast_power_W / propulsion_power_W | 20 / 100 |
| stationary_speed_kmh | 2 |
| max_telemetry_gap_s | None (warning) |
| include_spatial | True |

## Sortie SessionAnalytics
| Attribut | Champs / sémantique |
|---|---|
| track_id | identifiant de configuration |
| gate_events | gate_id, point_index (index GPS retenu, extrémité droite), fraction, crossing_time_s, confirmed_at_s, x_m, y_m, gps_interval_s |
| laps | lap_id, start_s, end_s, duration_s, observed_sequence, sequence_valid, gps_distance_m, distance_plausible, duration_plausible, lap_valid |
| sectors / provisional_sectors | lap_id, sector_id, start_gate, end_gate, start_s, end_s, duration_s ; provisoire ≠ validé |
| lap_performance | lap_id, gps_distance_m et mesures d'intervalle |
| sector_performance | lap_id, sector_id et mesures d'intervalle |
| matching_quality | lap_id, sector_id, max_error_m, mean_error_m, max_backtracking_m, is_acceptable |
| spatial_performance | lap_id, sector_id, bin_id, start_m, end_m, length_m, start_s, end_s, duration_s, energy_Wh, mean_power_W |
| driving_phases | lap_id, sector_id, phase, duration_s, energy_Wh, mean_power_W, duration_pct |
| vehicle_dynamics | lap_id, sector_id, duration_s, distance_m, entry/exit_speed_kmh, mean_acceleration_ms2, electrical_energy_Wh, mean_power_W, entry/exit/delta_kinetic_J_per_kg |
| diagnostics | configuration, nombre de lignes, GPS policy, gap max observé, état actif, référence, warnings |
| reference_paths, matched_paths | dictionnaires internes NumPy ; clés tuple (lap_id, sector_id) pour les matched paths |

Mesures d'intervalle : `duration_s`, `distance_km`, `energy_Wh`, `mean_speed_kmh`, `mean_power_W`, `consumption_Wh_per_km`, `efficiency_km_per_kWh`. Distance intégrée ≠ distance GPS ≠ longueur de référence. None pour consommation si distance nulle, efficacité si énergie non positive. Le pipeline retourne des listes vides lorsqu'une branche est indisponible, pas des valeurs zéro inventées. Attention : selon la politique de lacunes, une branche spatiale peut avoir des résultats alors que le tour énergétique complet est rejeté. Les listes n'ont pas de schéma statique garanti si vides.

**API future :** DTO explicites, unités, version, identifiants session/véhicule/circuit, état et raison de disponibilité par métrique ; conversion NumPy et clés tuple, valeurs non finies → null selon le contrat, pagination/échantillonnage des trajectoires. Ne pas exposer `asdict(result)` en bloc.
