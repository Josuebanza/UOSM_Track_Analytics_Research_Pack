# Architecture et place dans UOSupermileage

## Frontières et responsabilités
La mécanique (masse, roulement, aérodynamique) détermine le comportement physique ; l'électrique (batterie, moteur, instrumentation) le mesure et l'alimente. Embedded acquiert les mesures et les transforme en snapshots. Le document Telemetry V2 du 3 novembre décrit C11/CMake, lecture et traitement à 10 Hz, CSV local à 10 Hz et publication JSON MQTT à 1 Hz comme conception cible. Ces cadences ne sont pas garanties dans tous les flux réels. MQTT/Mosquitto découple publication et abonnés ; Linux et les services de réseau gèrent le transport. NetBird permet un accès privé à travers un overlay ; Proxmox héberge des VM. Le document réseau du 20 novembre décrit notamment Grafana, InfluxDB et des VM de test frontend/backend. La bibliothèque ne configure ni le réseau, ni les VM, ni les capteurs.

**Aujourd'hui :** CSV historique normalisé + JSON circuit → Python batch → notebooks. **Cible à discuter :** CSV/stockage ou consommateur MQTT → adaptation canonique → service d'analyse / service live → API FastAPI → React et éventuellement source adaptée pour Grafana. Ne pas coupler le moteur à un broker, une base ou un framework. Pas de confirmation que les services cibles soient déployés pour Track Analytics.

## Dépendances logicielles
| Module | Responsabilité / interface |
|---|---|
| geometry | `gps_to_xy`, `segment_intersection`, `dot_product`, `cross_product_2d`, `interpolate_time` |
| numerics | `integrate_between`, `validate_time_series` |
| gates | `GateDetector.update`, `CrossingEvent`, `Side`, `detect_forward_crossings` |
| track | `Origin`, `Gate`, `Sector`, `DetectionParameters`, `Track.load/from_dict` |
| race | `RaceEngine.update`, `LapTiming`, `SectorTiming`, état actif/provisoire |
| energy | `analyze_interval` → `IntervalPerformance` |
| spatial | `extract_path`, `build_reference`, `project_point_to_reference`, `match_path`, `progress_to_time`, `build_spatial_bins`, `analyze_spatial_bins` |
| driving | `classify_driving_phase`, `build_phase_intervals`, `summarize_phases` |
| physics | `estimate_acceleration`, `specific_kinetic_energy`, `kinetic_energy_J`, `analyze_vehicle_interval` |
| telemetry | `TelemetrySession` (contrat) |
| adapters | `load_normalized_csv` (CSV déjà normalisé uniquement) |
| pipeline | `AnalysisConfig`, `SessionAnalytics`, `analyze_session` |

`pipeline` orchestre : `_timing_rows` projette, filtre les positions consécutives identiques, détecte et trie les événements, valide la séquence puis la plausibilité ; `_interval_metrics` traite les tours valides et leurs secteurs si vitesse/puissance présentes ; `_spatial_metrics` construit la référence du premier tour valide et calcule la qualité puis les bins acceptables. Aucun tour valide → retour anticipé. Le pipeline est batch ; les classes GateDetector et RaceEngine sont incrémentales mais requièrent des entrées ordonnées.

## Diagrammes PlantUML
Les `.puml` n'ont pas besoin d'être modifiés pour lire la documentation. Ouvrir via une extension PlantUML de VS Code ou un environnement PlantUML local (Java/Graphviz selon le moteur). Exemple : `java -jar plantuml.jar -tsvg architecture/*.puml`. Les sources ne contiennent pas d'inclusion externe. Diagrammes de composants, classes, séquence, deux automates et intégration cible. Le rendu PlantUML n'a pas été exécuté ici.

- [Composants](components.puml)
- [Classes](class_diagram.puml)
- [Séquence](pipeline_sequence.puml)
- [Automate porte](gate_detector_state.puml)
- [Automate course](race_engine_state.puml)
- [Intégration club cible](club_integration.puml)
