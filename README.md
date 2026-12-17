# airline-nowcast

Prévoir la **surprise de résultat** (résultat publié moins consensus) des compagnies aériennes
à partir de données publiques : vols (OpenSky), passagers (TSA), kérosène (EIA), Brent et
résultats (FMP). Le projet en tire un signal de trading backtesté.

> Projet en construction. Voir le plan complet dans la section « Feuille de route ».

## Ce que le projet couvre

- Liste exhaustive des compagnies et parts de marché (approches descendante et ascendante)
- Sensibilité des compagnies au cours du pétrole
- Modèle de prévision avec validation walk-forward, puis backtest
- API FastAPI documentée (Swagger), tests, CI GitHub Actions
- Docker, Kubernetes (k3d), déploiement GitOps avec ArgoCD, monitoring Prometheus/Grafana

## Démarrage rapide

```bash
python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\activate
make install     # ou : pip install -e ".[dev]"
make test
make run         # puis ouvrir http://127.0.0.1:8000/docs
```

Les clés d'API vont dans un fichier `.env` (copie de `.env.example`), jamais dans le code.

## Données : TSA (pages enregistrées à la main)

Le site de la TSA (https://www.tsa.gov/travel/passenger-volumes) bloque les accès automatiques
(« Access Denied » renvoyé par son pare-feu). Le projet ne cherche pas à contourner ce blocage :
les pages sont enregistrées depuis un navigateur, puis lues par le collecteur.

1. Ouvrir dans le navigateur la page de l'année en cours
   (`/travel/passenger-volumes`) et les pages des années passées
   (`/travel/passenger-volumes/2019` à `/2025`).
2. `Ctrl+S`, type « Page Web, HTML uniquement », dans `data/raw/tsa/` (ou `DATA_DIR/raw/tsa/`),
   avec les noms `tsa_current.html`, `tsa_2019.html`, ..., `tsa_2025.html`.
3. Lancer le collecteur : `python -m airline_nowcast.ingest.tsa`
   (lit ce dossier, nettoie, remplit la table `tsa_daily`).

Les années passées ne changent plus. Seule la page de l'année en cours est à rafraîchir,
quelques fois par an. Les fichiers HTML ne sont pas versionnés (`data/raw/` est ignoré par git).

## Feuille de route

- [x] Squelette du dépôt
- [ ] API `/health`, tests et CI
- [ ] Collecte des données et base PostgreSQL
- [ ] Univers des compagnies, parts de marché, sensibilité au pétrole
- [ ] Modèle, backtest
- [ ] Docker, Kubernetes, ArgoCD, monitoring
