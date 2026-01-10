# Project: Movie Recommender Web App (Portfolio-Grade, Incremental Build)

## 0. Overview

You’re building a **portfolio-grade movie recommender** that:

- Starts as a high-quality **offline recommender system**.
- Evolves into a **production-style API**.
- Eventually powers a **user-facing web app with login and personalized recommendations**.
- Is **friendly to AI agents and junior engineers** (small, atomic tasks; clear definitions; reproducible setup).

This doc is structured as:

> **Project Phase → Group of Initiatives → Group of Epics → Singular Atomic Tasks**

Each atomic task includes context + explicit instructions (including for AI agents).

---

## 1. Tech Stack Assumptions (can be adjusted later)

- **Language**: Python (backend + modeling)
- **Recommender Dataset**: MovieLens (e.g., 25M) or similar CSV-based dataset
- **Backend API**: FastAPI
- **DB** (later phases): Postgres (dev may start with SQLite)
- **Web app**: React (Vite or Next.js later)
- **Infra/Tooling**:
  - `poetry` or `pip + requirements.txt` for deps
  - `pytest` for tests
  - `pre-commit` for lint/format (e.g., `ruff`, `black`)
  - `docker` for reproducible environments

---

## 2. Repository & Folder Structure

**Target repo tree (initial + future use)**

```bash
movie-recs/
  README.md
  LICENSE
  pyproject.toml or requirements.txt
  .pre-commit-config.yaml
  .gitignore

  configs/
    base.yaml
    local_dev.yaml
    model_baseline.yaml
    model_advanced.yaml

  data/
    raw/
      README.md
    interim/
    processed/
    external/   # if using external metadata, e.g., TMDB, OMDb
    README.md

  notebooks/
    01_eda_movies_ratings.ipynb
    02_baseline_models.ipynb
    03_model_evaluation.ipynb

  src/
    movie_recs/
      __init__.py
      config/
        __init__.py
        load_config.py
      data/
        __init__.py
        download.py
        validate.py
        preprocess.py
      features/
        __init__.py
        build_matrix.py
        encoders.py
      models/
        __init__.py
        baseline.py      # popularity, user-based, item-based
        mf_implicit.py   # matrix factorization / implicit models
        ranking.py       # re-ranking, blending
        io.py            # save/load model artifacts
      evaluation/
        __init__.py
        metrics.py
        offline_eval.py
      api/
        __init__.py
        main.py          # FastAPI app
        schemas.py
        dependencies.py
      auth/
        __init__.py
        users.py         # CRUD for users
        auth.py          # JWT, password hashing
      web/               # later: optional backend-for-frontend helpers

  webapp/                # React/Next.js app (Phase 5+)
    package.json
    src/
      components/
      pages/
      api-client/

  scripts/
    download_data.py
    build_features.py
    train_baseline.py
    train_mf.py
    evaluate_models.py
    run_api_local.py

  tests/
    conftest.py
    test_data_pipeline.py
    test_features.py
    test_models_baseline.py
    test_models_mf.py
    test_api.py

  docs/
    architecture.md
    data_dictionary.md
    modeling_decisions.md
    api_contract.md
    roadmap.md

  docker/
    Dockerfile.api
    Dockerfile.training
    docker-compose.dev.yaml
    
