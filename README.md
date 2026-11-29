
# Offre Intelligente – SerpAPI

## Présentation

Offre Intelligente est une application intelligente d'aide à la recherche de stages et d'emplois basée sur le traitement automatique du langage naturel (NLP) et une architecture multi-agents.

Elle analyse automatiquement le CV du candidat, recherche des offres réelles via SerpAPI, calcule un score de compatibilité et propose des recommandations personnalisées.

## Contexte académique

- Établissement : EMSI Rabat
- Filière : 5e année Intelligence Artificielle et Science des Données
- Module : IA générative textuelle
- Réalisé par : Najati Khouloud et Yasmine Ayat
- Encadrante : Pr. Salma Aitoussous
- Année universitaire : 2026-2027

## Fonctionnalités

- Importation et analyse automatique du CV au format PDF.
- Extraction des compétences techniques et comportementales.
- Identification des métiers adaptés au profil.
- Recherche réelle des offres via SerpAPI et Google Jobs.
- Classement des offres selon leur compatibilité.
- Filtrage par métier, ville, contrat et score.
- Identification des compétences à développer.
- Recommandations personnalisées et mini-projets.
- Téléchargement d'un brouillon de lettre de motivation.
- Suivi des candidatures avec SQLite.
- Inférence locale du modèle BERT adapté, si disponible.

## Technologies utilisées

| Technologie | Utilisation |
|---|---|
| Python | Développement |
| Streamlit | Interface utilisateur |
| spaCy, NER, PhraseMatcher | Extraction des compétences |
| PyMuPDF | Lecture des CV PDF |
| Bag of Words | Représentation lexicale |
| TF-IDF | Vectorisation textuelle |
| Word2Vec | Représentation des mots |
| Sentence-BERT | Similarité sémantique |
| BERT | Classification de compatibilité |
| LangGraph | Architecture multi-agents |
| RAG lexical | Recherche documentaire et conseils |
| SerpAPI | Recherche des offres réelles |
| SQLite | Suivi des candidatures |
| Plotly | Visualisation |
| PyTorch, Transformers, PEFT | Adaptation des modèles |
| Pytest | Tests automatisés |
| Docker | Conteneurisation |

## Architecture multi-agents

L'application repose sur trois agents orchestrés par LangGraph :

1. Agent NLP : extraction des informations et des compétences.
2. Agent Matching : comparaison du CV avec les offres et calcul du score.
3. Agent Recommandation : identification des compétences manquantes et proposition de conseils personnalisés.

## Calcul du score de compatibilité

Le score principal repose sur trois critères :

- Couverture des compétences techniques : 65 %.
- Similarité sémantique : 25 %.
- Expérience professionnelle : 10 %.

Lorsque l'expérience n'est pas évaluable, les autres poids sont renormalisés.

Le score constitue un indicateur d'aide à la décision et non une probabilité de recrutement.

## Adaptation du modèle BERT

Quatre méthodes ont été expérimentées :

- Continued Pre-Training (CPT).
- Fine-tuning.
- Low-Rank Adaptation (LoRA).
- Linear Probing.

### Résultats sur le jeu de test

| Méthode | Accuracy | F1 macro | Durée |
|---|---:|---:|---:|
| Fine-tuning | 100 % | 100 % | 79,83 s |
| LoRA | 75 % | 73,33 % | 45,22 s |
| Linear Probing | 50 % | 33,33 % | 25,32 s |

### Résultats du CPT

- Perte d'entraînement : 2,8016.
- Perte de validation : 3,0566.
- Perte de test : 2,9640.
- Durée : 59,85 secondes.

Le Fine-tuning a été retenu selon le F1 macro de validation.

Ces résultats concernent un corpus synthétique et ne garantissent pas les mêmes performances sur des données réelles.

### Validation de l'inférence BERT

Le modèle entraîné a été chargé localement et testé sur un exemple de CV associé à une offre de stage PFE en Data Engineering.

- Modèle retenu : BERT Fine-tuning.
- Taille des poids : 711,44 Mo.
- Longueur maximale : 256 tokens.
- Probabilité obtenue : 95,93 %.
- Test d'inférence : réussi.

Cette probabilité constitue un indicateur auxiliaire et ne modifie pas le score principal de compatibilité.

## Validation de SerpAPI

Une recherche réelle a été effectuée le 29 novembre 2026.

- 49 compétences détectées.
- 3 métiers cibles identifiés.
- 6 offres récupérées et classées.
- Meilleur score de compatibilité : 83,7 %.

La disponibilité des annonces doit être vérifiée sur les sites d'origine.

## Tests automatisés

Commande :

```bash
python -m pytest -q
```

Résultat :

```text
11 passed, 3 warnings in 15.55s
```

## Installation

### 1. Cloner le dépôt

```bash
git clone https://github.com/khouloudnajati/Offre-Intelligente-SerpAPI.git
cd Offre-Intelligente-SerpAPI
```

### 2. Installer les dépendances

Python 3.11 est recommandé.

```bash
python -m pip install -r requirements.txt
python -m spacy download fr_core_news_md
```

### 3. Configurer SerpAPI

Créer un fichier `.env` à la racine du projet :

```env
SERPAPI_KEY=votre_cle_api
```

Une clé API peut être obtenue sur :

https://serpapi.com/

Ne jamais publier le fichier `.env` sur GitHub.

### 4. Lancer l'application

```bash
python -m streamlit run app.py
```

Ouvrir l'adresse indiquée dans le terminal, généralement :

http://localhost:8501

## Reproduction des entraînements BERT

Les modèles entraînés ne sont pas actuellement inclus dans le dépôt en raison de leur taille.

Pour reproduire les expérimentations :

```bash
python -m pip install -r requirements-training.txt
python run_experiments.py
```

Les modèles et les résultats sont sauvegardés dans le dossier `models/`.

Le modèle sélectionné est chargé depuis `models/selected/`.

## Structure du projet

```text
Offre-Intelligente-SerpAPI/
├── .streamlit/
├── training_data/
├── app.py
├── engine.py
├── advanced.py
├── adapted.py
├── advice.py
├── catalog.py
├── live_catalog.py
├── prepare_dataset.py
├── train_models.py
├── run_experiments.py
├── tokenizer_demo.py
├── test_engine.py
├── test_advanced.py
├── test_live_catalog.py
├── requirements.txt
├── requirements-training.txt
├── Dockerfile
├── .env.example
├── .gitignore
└── README.md
```

## Sécurité et confidentialité

- Le CV est traité localement.
- Seuls les métiers identifiés sont transmis à SerpAPI.
- La clé API est conservée dans un fichier `.env`.
- Les candidatures sont enregistrées localement avec SQLite.
- Aucune candidature n'est envoyée automatiquement.

## Limites

- Dépendance à la qualité du texte extrait des CV.
- Absence de reconnaissance OCR pour les CV scannés.
- Dépendance à la connexion Internet et au quota SerpAPI.
- Corpus synthétique pour les expérimentations BERT.
- Absence d'authentification multi-utilisateur.
- Recommandations locales sans génération LLM active.

## Perspectives

- Enrichissement du corpus avec des données réelles et anonymisées.
- Amélioration de l'extraction des compétences.
- Intégration de la reconnaissance OCR.
- Optimisation de la pertinence des offres.
- Déploiement de l'application en ligne.

## Auteurs

- Najati Khouloud
- Yasmine Ayat

Projet académique – EMSI Rabat – 2026/2027.
