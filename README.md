# Offre Intelligente – SerpAPI

## 1. Présentation du projet

Offre Intelligente est une application intelligente d'aide à la recherche de stages et d'emplois, basée sur le traitement automatique du langage naturel (NLP), les modèles Transformers et une architecture multi-agents.

L'application analyse automatiquement le CV du candidat, identifie ses compétences et ses domaines professionnels, recherche des offres réelles auprès de plusieurs sources et calcule un score de compatibilité personnalisé.

Elle propose également des recommandations permettant au candidat d'améliorer son profil professionnel.

## 2. Contexte académique

- **Établissement :** EMSI Rabat
- **Filière :** 5e année Intelligence Artificielle et Science des Données
- **Module :** IA générative textuelle
- **Réalisé par :** Khouloud Najati et Yasmine Ayat
- **Encadrante :** Pr. Salma Aitoussous
- **Année universitaire :** 2026-2027

## 3. Problématique

La recherche de stages et d'emplois nécessite souvent une consultation manuelle de nombreuses plateformes. Les candidats rencontrent des difficultés pour identifier les offres adaptées à leurs compétences et déterminer les connaissances nécessaires pour améliorer leur employabilité.

Notre solution vise à automatiser ce processus grâce à l'intelligence artificielle, à l'analyse sémantique et à la collaboration de trois agents spécialisés.

## 4. Fonctionnalités principales

- Importation et analyse automatique des CV au format PDF.
- Extraction des compétences techniques et comportementales.
- Identification des spécialités et des domaines professionnels.
- Génération dynamique des requêtes de recherche.
- Recherche multidomaine et multisource des offres.
- Modification manuelle des requêtes de recherche.
- Filtrage et déduplication des offres collectées.
- Calcul du score de compatibilité entre le CV et les offres.
- Classement des offres selon leur pertinence.
- Filtrage par métier, ville, contrat et score.
- Identification des compétences manquantes.
- Recommandations personnalisées et propositions de mini-projets.
- Génération locale d'un brouillon de lettre de motivation.
- Suivi des candidatures avec SQLite.
- Inférence locale du modèle BERT adapté, lorsqu'il est disponible.

## 5. Architecture multi-agents

L'application repose sur trois agents spécialisés, orchestrés par LangGraph et communiquant à travers un état partagé.

| Agent | Rôle |
|---|---|
| Agent NLP | Analyse du CV, extraction des compétences et identification des domaines professionnels. |
| Agent Matching | Comparaison du CV avec les offres et calcul du score de compatibilité. |
| Agent Recommandation | Identification des compétences manquantes et génération de conseils personnalisés. |

Le fonctionnement général suit les étapes suivantes :

**Importation du CV → Agent NLP → Recherche des offres → Agent Matching → Agent Recommandation → Résultats personnalisés**

## 6. Technologies et concepts utilisés

| Catégorie | Technologies et concepts |
|---|---|
| Développement | Python |
| Interface utilisateur | Streamlit, Plotly |
| Extraction PDF | PyMuPDF |
| Traitement du langage naturel | spaCy, NER, PhraseMatcher, expressions régulières |
| Tokenisation | WordPiece, BPE |
| Représentations textuelles | Bag of Words, TF-IDF, Word2Vec |
| Analyse sémantique | Sentence-BERT, similarité cosinus |
| Transformers | BERT |
| Adaptation des modèles | CPT, MLM, Fine-tuning, LoRA, Linear Probing |
| Entraînement | PyTorch, Transformers, PEFT |
| Architecture multi-agents | LangGraph, état partagé |
| Recherche documentaire | Recherche lexicale locale avec TF-IDF |
| Collecte des offres | SerpAPI, Google Jobs, Requests, BeautifulSoup |
| Stockage | SQLite |
| Tests automatisés | Pytest |
| Gestion des versions | Git, GitHub |

Sentence-BERT constitue le modèle principal de comparaison sémantique. Le modèle BERT adapté représente un composant expérimental complémentaire.

## 7. Recherche dynamique des offres

La version finale améliore la recherche des offres grâce à une approche dynamique et multidomaine.

Les requêtes sont construites à partir des spécialités professionnelles et des compétences détectées dans le CV.

Les sources exploitées sont :

- SerpAPI et Google Jobs.
- Stage.ma.
- Stagiaires.ma.
- ReKrute, sous réserve de disponibilité et d'autorisation d'accès.

Les offres collectées sont filtrées, fusionnées et dédupliquées avant leur analyse.

Cette approche permet de traiter différents profils professionnels, notamment dans les domaines de l'informatique, de la finance et du génie mécanique.

La disponibilité et la pertinence des annonces dépendent des résultats retournés par les sources externes.

## 8. Calcul du score de compatibilité

Le score principal repose sur quatre critères :

| Critère | Pondération |
|---|---:|
| Similarité professionnelle | 40 % |
| Couverture des compétences techniques | 30 % |
| Similarité sémantique | 20 % |
| Expérience professionnelle | 10 % |
| Total | 100 % |

Formule générale :

**Score = 0,40 × P + 0,30 × T + 0,20 × S + 0,10 × E**

Avec :

- P : similarité professionnelle.
- T : couverture des compétences techniques.
- S : similarité sémantique.
- E : compatibilité de l'expérience professionnelle.

Lorsque certains critères ne sont pas évaluables, les pondérations actives sont renormalisées.

Le score constitue un indicateur d'aide à la décision et non une probabilité de recrutement.

## 9. Adaptation du modèle BERT

Quatre méthodes d'adaptation ont été expérimentées :

- **Continued Pre-Training (CPT) :** poursuite du pré-entraînement avec la tâche Masked Language Modeling (MLM).
- **Fine-tuning :** adaptation complète du modèle à la classification de compatibilité.
- **LoRA :** adaptation avec un nombre réduit de paramètres entraînables.
- **Linear Probing :** entraînement de la couche de classification avec un encodeur gelé.

### Résultats sur le jeu de test

| Méthode | Accuracy | F1 macro |
|---|---:|---:|
| Fine-tuning | 100 % | 100 % |
| LoRA | 75 % | 73,33 % |
| Linear Probing | 50 % | 33,33 % |

### Résultats du CPT

| Métrique | Valeur |
|---|---:|
| Perte de validation | 3,0566 |
| Perte de test | 2,9640 |

Le Fine-tuning a été sélectionné selon le F1 macro obtenu sur le jeu de validation.

Les expérimentations ont été réalisées sur un corpus synthétique. Les performances obtenues ne garantissent donc pas une généralisation équivalente sur des données réelles.

Le modèle BERT adapté fournit un indicateur auxiliaire qui ne modifie pas le score principal de compatibilité.

## 10. Résultats et validation

### Exemple de recherche réelle

Lors d'un essai réalisé avec un CV orienté Intelligence Artificielle et Data, les résultats suivants ont été obtenus :

| Indicateur | Résultat |
|---|---:|
| Compétences détectées | 49 |
| Offres analysées | 24 |
| Offres affichées | 7 |
| Meilleur score de compatibilité | 53,4 % |

Ces résultats correspondent à un exemple d'exécution. Ils peuvent varier selon le CV, les requêtes et les annonces disponibles.

### Tests automatisés

Commande exécutée :

```bash
python -m pytest -q --disable-warnings
```

Résultat :

```text
11 passed, 3 warnings in 12.34s
```

- Tests réussis : 11.
- Tests échoués : 0.
- Avertissements : 3.

## 11. Installation et exécution

### Étape 1 : Cloner le dépôt

```bash
git clone https://github.com/khouloudnajati/Offre-Intelligente-SerpAPI.git
cd Offre-Intelligente-SerpAPI
```

Le dépôt étant privé, un accès GitHub autorisé est nécessaire.

### Étape 2 : Installer les dépendances

Python 3.11 est recommandé.

```bash
python -m pip install -r requirements.txt
python -m spacy download fr_core_news_md
```

### Étape 3 : Configurer SerpAPI

Créer un fichier `.env` à la racine du projet :

```env
SERPAPI_KEY=votre_cle_api
```

Une clé API peut être obtenue sur :

https://serpapi.com/

Ne jamais publier le fichier `.env` sur GitHub.

### Étape 4 : Lancer l'application

```bash
python -m streamlit run app.py
```

L'application est généralement accessible à l'adresse suivante :

http://localhost:8501

## 12. Reproduction des expérimentations BERT

Les modèles entraînés ne sont pas inclus dans le dépôt en raison de leur taille.

Pour reproduire les expérimentations :

```bash
python -m pip install -r requirements-training.txt
python run_experiments.py
```

Les résultats et les modèles entraînés sont enregistrés dans le dossier `models/`.

Le modèle sélectionné est chargé depuis :

```text
models/selected/
```

## 13. Structure du projet

```text
Offre-Intelligente-SerpAPI/
├── .streamlit/
├── training_data/
├── app.py
├── app_ciblee.py
├── app_plus.py
├── engine.py
├── advanced.py
├── adapted.py
├── advice.py
├── catalog.py
├── live_catalog.py
├── recherche_plus.py
├── sources_cv.py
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
├── V8_INSTALLATION.md
├── lancemet.txt
├── .env.example
├── .gitignore
└── README.md
```

## 14. Sécurité et confidentialité

- Le CV est traité localement.
- Les requêtes professionnelles nécessaires à la recherche sont transmises aux services externes.
- La clé API est conservée dans un fichier `.env` exclu du dépôt Git.
- Les candidatures sont enregistrées localement avec SQLite.
- Aucune candidature n'est envoyée automatiquement.
- Le dépôt GitHub est privé.

## 15. Limites du projet

- Dépendance à la qualité du texte extrait des CV.
- Absence de reconnaissance OCR pour les CV scannés.
- Dépendance à Internet et au quota SerpAPI.
- Restrictions d'accès de certaines plateformes, notamment les erreurs HTTP 403.
- Possibilité de récupérer des offres insuffisamment pertinentes.
- Utilisation d'un corpus synthétique pour l'adaptation de BERT.
- Absence d'authentification multi-utilisateur.
- Recommandations locales sans génération LLM active.

## 16. Perspectives d'amélioration

- Enrichissement du corpus avec des données réelles et anonymisées.
- Amélioration de l'extraction des compétences multidomaines.
- Intégration de la reconnaissance OCR.
- Optimisation du filtrage et de la pertinence des offres.
- Évaluation sur un ensemble plus important de CV et d'annonces réelles.
- Intégration future d'un modèle de langage génératif.
- Déploiement de l'application en ligne.

## 17. Conclusion

Offre Intelligente combine le traitement automatique du langage naturel, les représentations textuelles, les modèles Transformers et une architecture multi-agents afin de faciliter la recherche de stages et d'emplois.

La solution propose une recherche dynamique des offres, un classement personnalisé et des recommandations adaptées au profil du candidat.

Les expérimentations BERT et les tests automatisés complètent la validation technique du projet, tout en mettant en évidence les perspectives d'amélioration.

## 18. Auteurs

- **Khouloud Najati**
- **Yasmine Ayat**

Projet académique — EMSI Rabat

IA générative textuelle — 2026/2027

Encadré par Pr. Salma Aitoussous.
