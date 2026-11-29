PLAN={
 'WordPress':('Installation, thèmes, extensions et création de pages responsive','Créer un site vitrine de trois pages avec un formulaire de contact'),
 'Python':('Fonctions, structures de données et tests','Créer un script de nettoyage CSV avec tests'),
 'SQL':('Jointures, agrégations, fonctions fenêtres','Analyser une base de ventes avec 10 requêtes'),
 'Power BI':('Power Query, DAX et modèle en étoile','Créer un tableau de bord avec trois KPI'),
 'Airflow':('DAG, tâches, planification et reprises','Orchestrer un pipeline ETL local'),
 'Azure':('Azure Storage et Data Factory','Construire un pipeline sur un environnement de test'),
 'GCP':('BigQuery, stockage et IAM','Charger un jeu de données public et écrire des requêtes'),
 'RAG':('Embeddings, recherche vectorielle et évaluation','Créer un assistant documentaire avec citations'),
 'n8n':('Créer des workflows, recevoir des données via un webhook et gérer les erreurs','Créer un workflow qui reçoit un document, extrait ses informations et les enregistre dans un tableau'),
 'Odoo':('Créer des modules Odoo, définir des modèles de données et utiliser les API de gestion','Créer un module de gestion des demandes de congé avec un formulaire et une liste'),
 'PostgreSQL':('Schéma, contraintes, index et EXPLAIN','Construire une base et optimiser une requête'),
 'Spark':('DataFrames, transformations et partitions','Traiter un jeu de données volumineux'),
 'Docker':('Images, volumes et réseaux','Conteneuriser une API'),
 'Excel':('Tableaux croisés, formules et nettoyage','Créer un rapport de ventes'),
 'Git':('Branches, commits et fusion','Publier un projet documenté'),
}
def improvement(skill):
 return PLAN.get(skill,(f'Étudier les fondamentaux de {skill}',f'Réaliser un exercice pratique en {skill} et documenter le résultat'))
