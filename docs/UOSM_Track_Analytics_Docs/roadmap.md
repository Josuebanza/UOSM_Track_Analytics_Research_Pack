# Feuille de route après 3.6

| Étape | Livrable | Critère de sortie |
|---|---|---|
| Consolidation (présent jalon) | Markdown, ADR, PlantUML, présentation, contexte | Relecture Software/Embedded ; vérifier code local contre docs |
| 3.7A REST | DTO Pydantic, service FastAPI de lecture/analyse historique | Contrat OpenAPI, tests sur 2023 et cas dégradés, erreurs claires, pas de tableaux NumPy bruts |
| 3.7B Frontend | Brancher résultats de session, tours/secteurs et vues spatiales | Réutiliser Component Lab, unités, états vides/invalides, pas de recalcul scientifique React |
| 3.7C Streaming | Replay d'événements, service live séparé, WebSocket | Ordre, reconnexion, isolation de sessions, latence mesurée, convergence batch/live |
| 3.8A V2 | Adaptateur et capture de fixtures validées | Accord avec Embedded/Backend sur unités, timestamps, fix, vitesse et puissance |
| 3.8B Infra | Consommateur MQTT, persistance, services sur environnement test club | Validation réseau, permissions, logs, CI/CD et tests de reprise ; deployment à convenir |
| Recherche parallèle | Vehicle Physics Lab, coast-down, estimation et simulation | Paramètres mesurés, incertitudes, validation indépendante |

**Priorité :** ne pas bloquer le livrable de tours/secteurs demandé par Simon sur les travaux de simulation ou ML. Prochaine séance technique : contrat REST batch, avant de brancher le live. Les endpoints, le stockage et le déploiement exacts doivent être convenus avec les leads. Proposition de contrat initial : GET session analytics déjà calculée, GET tours/secteurs, GET comparaison spatiale paginée ; prévoir une opération POST dédiée si l'analyse doit être déclenchée et persistée. Ne pas supposer le contrat du backend existant.
