# UOSM — Track & Lap Analytics Research Pack
**27 novembre 2026 | dossier de travail, non approuvé | usage interne**

## Démarrage rapide (Windows PowerShell)
Décompresser le ZIP, ouvrir PowerShell dans le dossier, puis :

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe fetch_originals.py --core
.\.venv\Scripts\python.exe -m jupyterlab
```

Ouvrir `notebooks/01_SEM_2023_Data_Quality_Audit.ipynb`, puis `02_GPS_Gates_Lab.ipynb`. Le premier peut fonctionner hors ligne sur l'aperçu livré; l'audit complet nécessite le CSV original. Pour récupérer aussi les notebooks, codes et autres données : `py fetch_originals.py` (ou `--all` pour conserver les noms de notebooks dupliqués). Le script télécharge depuis GitHub, n'exécute pas le code téléchargé et vérifie la taille et le SHA Git des fichiers historiques. Il ne remplace pas les données par des données simulées.

## Contenu et limites
- `data/preview/SEM_2023_overview_10s.csv` : 205 observations réelles sélectionnées (première ligne à chaque intervalle de 10 s, transitions Lap, dernière ligne). Temps relatif arrondi au centième, coordonnées arrondies à 1e-6 degré, vitesse au dixième, énergie cumulative arrondie à l'unité. **Aperçu de visualisation seulement**, impropre au chronométrage précis et à l'intégration de puissance. Ce n'est pas le CSV original.
- `data/preview/SEM_2023_full_source_audit.json` : résultats calculés sur les 20 172 lignes du blob Git historique via le connecteur GitHub. Le fichier complet n'a pas pu être transféré directement vers le sandbox; le script permet de le récupérer sur ton ordinateur.
- `manifest.json` : 33 ressources GitHub sélectionnées, liens reconstruits à partir du repo/ref/path, SHA et tailles pour les historiques; quelques fichiers hors historique ne disposent pas de SHA vérifié, et le tracé frontend utilise main.
- `originals/` : destination des téléchargements; quatre petits originaux vérifiés sont préchargés (StravaDatalogger.ipynb, NulRemover.py README 2023 et d_90.csv); les gros fichiers et autres ressources doivent être téléchargés. Ne pas écrire dans les CSV bruts.
- `notebooks/` : deux nouveaux notebooks pédagogiques, pas les notebooks historiques; ces derniers sont référencés dans le manifeste.
- `docs/` : supports internes, Bootcamp et note de passation mise à jour. L'audio privé n'est pas inclus.
- `figures/` : graphiques FR/EN dérivés de l'aperçu réel, pas des performances validées.
- `presentations/` : les trois propositions révisées (PowerPoint et PDF).

## Ordre de lecture
1. `old/SEM_2023_04_15.csv` : priorité absolue; GPS + énergie + labels de tour.
2. `Telemetry_Frontend/src/data/sem_2023_us.csv` : géométrie, sans temps; vérifier le tracé et l'année avant de superposer.
3. `old/V_lo_dans_l_apr_s_midi.csv` : trace FIT/Strava (probablement vélo), 1717 positions à environ 1 Hz; tester bruit et conversion des semicircles (× 180 / 2**31).
4. `new/SEM_2026/` : exemples télémétrie électrique; d_89 ne contient pas lat/lon. Ne pas supposer tous les enregistrements identiques.
5. `new/CustomTelemetry.ipynb`, `new/TestDay_April4_2026/...BurnAndCoast.ipynb`, `d_44.csv`, `d_45.csv` : analyser les besoins historiques de la mécanique. Les quatre notebooks aux noms Simon/Miller sont le même blob Git; ne pas déduire leur provenance à partir du nom. Le notebook demande des chemins relatifs à adapter et fixe certaines distances manuellement.
6. `Telemetry.py`, `old/SemTelemetry.py`, `CodeConversions.ipynb`, `BatteryMath.ipynb` : calibration/interpolation et exemples historiques; audit nécessaire (puissance vs énergie, unités, horloges, dépendances AWS). Ne pas exécuter les accès cloud ou scripts destructifs. `NulRemover.py` doit être utilisé sur copie uniquement.
7. `Telemetry_Board_2026` : interface V2 et statut du code; `src/main.c` a les appels CSV commentés, `processing.c` laisse distance Hall et énergie en TODO. Déploiement réel à vérifier avec Simon.

## Hypothèses et interprétation
Les 20 172 lignes sont espacées d'environ 0,1 s; 1963 changements de coordonnées sont observés, médiane 1,0 s (proxy de cadence, pas une mesure de la fréquence du récepteur). Trois labels Lap, deux transitions (478,49 s; 1066,09 s). Le dernier segment ne revient pas au départ dans l'enregistrement; ne pas le traiter comme un tour complet. Les étiquettes sont un point de départ, pas une vérité indépendante. `gps_utcTime` et `gps_dilution` contiennent des dates incohérentes; vérifier `obc_timeStamp`, unités de vitesse/énergie et périmètre du compteur. Les données de 2023 ne valident pas le GPS RTK de 2026.

## MVP recommandé
- D0 : audit + besoin mécanique concret (3–5 h); D1 : détection de tours (7–10 h); D2 : secteurs ordonnés (5–7 h); D3 : temps et énergie de base (5–8 h); tests/démo (4–6 h). Total indicatif 24–36 h sur 3 semaines, à confirmer avec les leads. Les données 2023 permettent de commencer maintenant; les données V2 restent nécessaires pour valider l'intégration.
- Projection équirectangulaire locale; portes finies, sens, hystérésis, durée min, traitement des gaps. Pas de map matching obligatoire, pas de microservice, pas de changement de prod.
- Hall : préférer comptage calibré des impulsions si disponible; sinon intégrer vitesse roue et indiquer la couverture. Ne pas le supposer plus précis que GPS sans test. Pas de Hall confirmé pour 2023.
- Définir avec la mécanique une comparaison exploitable (p. ex. deux stratégies de propulsion à contraintes similaires); aucune consigne au pilote avant validation.
- Grafana ou application maison : différer le choix jusqu'après validation du moteur commun. La PR #26 reste expérimentale, et les tests GitHub n'ont pas été rejoués.

Sources : liens dans le manifeste, [Bootcamp](https://schmid-elektronik.ch/bootcamp-sem26/), [PR #26](https://github.com/UOSupermileage/Telemetry_Frontend/pull/26). Aucun dépôt modifié.
