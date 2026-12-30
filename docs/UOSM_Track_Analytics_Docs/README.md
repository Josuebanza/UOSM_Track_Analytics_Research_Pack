# UOSM Track Analytics Engine — Documentation technique
**Jalon 3.6 · 30 décembre 2026 · MVP historique validé · version de package 0.1.0 (configuration initiale)**

## Objet
Transformer la télémétrie du véhicule en événements GPS, tours, secteurs, indicateurs énergétiques et analyses spatiales/comportementales. Le moteur Python est indépendant de l'interface et du transport. La demande initiale porte sur les tours et secteurs ; les analyses avancées prolongent ce besoin sans constituer une stratégie de conduite homologuée.

**État :** 84 tests réussis, dont 1 test historique comparant 7 tables, sur l'environnement de développement du membre. Notebook 04 : 20 172 lignes, 1 964 positions retenues, 9 passages, 2 tours valides, 6 secteurs, 156 bins, 22 résumés de phases. Aucune connexion live, API ou mise en production n'est démontrée par ces résultats.

![Trajectoire et portes — sortie du notebook 04](assets/track_2023.png)

## Lire selon son besoin
| Sujet | Document |
|---|---|
| Démarrer, utiliser, tester | [Guide d'intégration](engineering/integration_guide.md) |
| Architecture du moteur et contexte club | [Architecture](architecture/system_overview.md) |
| Interfaces et unités | [Contrat de données](engineering/data_contract.md) |
| Géométrie, chronométrage et matching | [Méthodes géospatiales](scientific/geospatial_methods.md) |
| Énergie et comparaisons | [Méthodes énergétiques](scientific/energy_methods.md) |
| Conduite et physique | [Driving et dynamique](scientific/driving_physics.md) |
| Validation et résultats | [Stratégie de tests](engineering/testing_strategy.md) |
| Pourquoi ces choix ? | [Registre ADR](adr/README.md) |
| Risques connus | [Limites](limitations.md) |
| Suite du développement | [Roadmap](roadmap.md) |
| Reprise de contexte | [Context update](CONTEXT_UPDATE.md) |

## Sources et statut documentaire
- S1 : `03_Track_Analytics_Integration.html`, export transmis le 30/12/2026, 80 cellules ; régressions historiques, visualisations et conservation.
- S2 : `04_Complete_Analytics_Pipeline.html`, export transmis le 30/12/2026, 20 cellules ; pipeline, diagnostics, benchmark, tests et modes dégradés.
- S3 : `Texte collé.txt`, traces terminal 47 → 59 → 71 → 84 tests ; 84 réussis deux fois (1,45 s et 1,26 s).
- S4 : `UOSM_chapitre_3_6_pipeline.zip`, code exact de `telemetry.py`, `adapters.py`, `pipeline.py` et tests inspecté. Les modules antérieurs sont décrits d'après les interfaces proposées et les notebooks, pas un audit du dépôt local.
- S5 : `02_GPS_Geometry_learning.html` et résultats historiques repris/confirmés dans S1/S2.
- S6 : `2026-11-03_UOSM_Telemetry_V2_Presentation (1).pdf` et `2026-11-20 - NETWORKING PRESENTATION.pdf`, architecture club documentée en novembre (pas un inventaire de l'état opérationnel au 30 décembre).

Les preuves sont des sorties enregistrées et des journaux fournis, pas une réexécution indépendante du dépôt local. Les images sont extraites des notebooks de l'utilisateur. Les sources PlantUML sont éditables ; les diagrammes décrivent les interfaces et comportements documentés. Pas de données brutes, secrets réseau ni code applicatif inclus dans ce dossier.
