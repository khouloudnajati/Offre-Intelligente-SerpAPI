"""Public offer links checked 2026-11-24; summaries, not a live feed."""
OFFERS=[
 dict(title='Stage Data Analyst',company='ONEE – Direction régionale',city='Tanger',kind='Stage opérationnel',slug='9363-stage-data-analyst-consolidation-et-analyse-de-donnees',desc='Analyse de données, statistiques, reporting et indicateurs. Excel, rigueur et esprit de synthèse.'),
 dict(title='Stage réseaux et systèmes informatiques',company='Info6',city='Casablanca',kind='Stage opérationnel',slug='9344-stage-reseaux-et-systemes-informatiques',desc='Support informatique, administration réseau, TCP/IP, Linux, Windows Server, Cisco, virtualisation et sécurité.'),
 dict(title='Stage développement web WordPress',company='Kids Joy',city='Casablanca',kind='Stage opérationnel',slug='9325-stage-developpement-web-creation-de-site-wordpress',desc='Création de site web responsive, HTML, CSS, JavaScript, WordPress, autonomie.')]
for o in OFFERS: o['url']='https://stage.ma/offres-stage/'+o['slug']
for o in OFFERS: o['source']='Stage.ma'
def add(title,company,city,kind,slug,desc,url,source):
 OFFERS.append(dict(title=title,company=company,city=city,kind=kind,slug=slug,desc=desc,url=url,source=source))
S='https://www.stagiaires.ma/stage-emploi-maroc/'
add('PFE Informatique / IA / Data','HESTIM','Casablanca','Stage PFE','h estim'.replace(' ',''),'Bac+5 dernière année, débutant accepté. Applications IA, Python, PostgreSQL, RAG, n8n et Odoo. Durée 5 à 6 mois dès février 2027.',S+'8036-offre-de-stage','Stagiaires.ma')
add('Stage PFE Data, IA & IT','Intelcia','Non précisée','Stage PFE','intelcia','Bac+5 informatique ou data. Data Engineering, Data Analysis, DevOps, Python, GenAI, algorithmique, bases de données, architectures web, Communication, Autonomie, Rigueur, Travail en équipe.',S+'7681-stage-pfe-data-ia-it','Stagiaires.ma')
add('Stagiaire IT & Data','Maroc Emploi','Casablanca','Stage','marocemploi','Bac+4/5 informatique ou BI. Excel et Power BI indispensables. SQL apprécié, Python, Power Query et DAX sont un plus. Communication, Rigueur, Travail en équipe.',S+'6237-stagiaire-it-data','Stagiaires.ma')
add('Stage Data Analyst / Data Engineer','E-AMBITION','Télétravail','Stage','eambition','Bac+3 minimum. Six mois à temps plein, 100% télétravail. Python, SQL, FastAPI, Pandas, NumPy, SQLAlchemy, PostgreSQL, Celery, Git, Agile, Autonomie, Rigueur.',S+'5079-offre-de-stage-data-analyst-data-engineer-100-teletravail','Stagiaires.ma')
add('Data Engineer GCP','CGI','Casablanca','CDI','cgi','Bac+4 minimum. 2 à 6 ans d’expérience. Pipelines batch et streaming, GCP, BigQuery, Dataflow, Airflow, Python, SQL, ETL, CI/CD, Agile. Kafka et Spark appréciés. Hybride.','https://dimension.rekrute.com/fr/offre-emploi-data-engineer-gcp-fh-recrutement-cgi-technologies-et-solutions-maroc-casablanca-183936.html','ReKrute')
add('Data Engineer','Sofrecom','Casablanca','CDI','sofrecom','Bac+5, profil junior selon la fiche. Python, SQL, dbt, DuckDB, Scala, Spark, Airflow, Git, Agile, Communication, Rigueur. Hybride.','https://dimension.rekrute.com/fr/offre-emploi-data-engineer-fh-recrutement-sofrecom-maroc-casablanca-188166.html','ReKrute')
