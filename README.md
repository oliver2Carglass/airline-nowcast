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

## Feuille de route

- [x] Squelette du dépôt
- [ ] API `/health`, tests et CI
- [ ] Collecte des données et base PostgreSQL
- [ ] Univers des compagnies, parts de marché, sensibilité au pétrole
- [ ] Modèle, backtest
- [ ] Docker, Kubernetes, ArgoCD, monitoring
