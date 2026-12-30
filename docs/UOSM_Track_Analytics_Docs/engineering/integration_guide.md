# Guide d'installation, d'utilisation et contribution

## Installation
Depuis la racine (présence de `pyproject.toml`, `src/`, `tests/`, `data/processed/`) :
```powershell
python --version
python -m pip install -e ".[dev]"
python -c "import track_analytics; print(track_analytics.__file__)"
python -m pytest -q -rs
```
Configuration initiale : Python >=3.10, NumPy >=2.0 (`np.trapezoid`), Pytest >=8 en développement ; Pandas/Matplotlib/Jupyter pour les notebooks, hors dépendances du moteur. Vérifier les versions réellement installées ; la trace utilisateur ne constitue pas une matrice de compatibilité. Si Jupyter ne trouve pas le package, comparer `sys.executable` et celui du terminal ; utiliser `%pip install -e "<racine>[dev]"` puis redémarrer le kernel. Ne pas modifier `sys.path` comme solution permanente.

## Exécuter le pipeline
```python
from pathlib import Path
from track_analytics.adapters import load_normalized_csv
from track_analytics.track import Track
from track_analytics.pipeline import AnalysisConfig, analyze_session

root = Path.cwd()  # depuis la racine
folder = root / "data" / "processed"
session = load_normalized_csv(folder / "SEM_2023_normalized.csv")
circuit = Track.load(folder / "SEM_2023_track_model.json")
config = AnalysisConfig(3500, 4200, 300, 900)
result = analyze_session(session, circuit, config)
print(result.diagnostics)
print(result.lap_performance)
```
Les quatre seuils sont spécifiques au circuit d'expérience. Pour un autre circuit les recalibrer. `include_spatial=False` désactive la branche spatiale. `max_telemetry_gap_s=None` préserve l'expérience historique mais autorise l'interpolation sur des lacunes ; fixer une limite justifiée par capteur avant exploitation.

## Workflow scientifique
01 : audit et normalisation ; 02 : référence expérimentale ; 03 : validation des modules et investigations ciblées ; 04 : pipeline complet. Garder les exports historiques intacts et versionner les paramètres. Le dossier `data/processed` est un ensemble de fixtures scientifiques : ne pas réécrire la référence à chaque modification. Une évolution de méthode justifie une nouvelle baseline documentée.

## Revue / contribution
Une modification = branche, tests unitaires, tests historiques, discussion des changements numériques et ADR si nécessaire. Vérifier conservation, diagnostic de rejet et absence de dépendance réseau dans les fonctions pures. Ne pas committer secrets, jetons, captures contenant des identifiants ou données non autorisées. Ajouter une CI sur versions Python supportées avec les fixtures autorisées ; faire échouer le job de régression obligatoire si elles sont absentes. Versionner les résultats et leurs paramètres avant publication.

## Dépannage
| Symptôme | Action |
|---|---|
| ModuleNotFoundError | Vérifier installation éditable et kernel |
| ValueError à l'adaptation | Vérifier colonnes, valeurs, unités, temps strictement croissants |
| Aucun tour valide | Examiner gate_events, séquence, seuils, GPS et diagnostics |
| Bins absents | Vérifier include_spatial, référence, qualité de matching, puissance et lacunes |
| 83 passed, 1 skipped | Réinstaller les fixtures historiques ; ne pas déclarer 84 réussis |
