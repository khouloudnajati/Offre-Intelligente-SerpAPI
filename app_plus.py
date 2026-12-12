import streamlit as st
import html,hashlib
from engine import analyze,pdf_text,extract,db
from recherche_plus import fetch_offers, FIELDS, suggest, keywords, level
from advice import improvement
from advanced import retrieve
st.set_page_config(page_title='Offre Intelligente',page_icon='🎓',layout='wide')
st.markdown('''<style>.block-container{max-width:1100px;padding-top:2rem}.hero{background:#192e65;color:white;padding:28px;border-radius:18px;margin-bottom:16px}.hero h1{color:white;font-size:34px;margin:8px 0}.tag{display:inline-block;background:#e9eef8;padding:5px 10px;border-radius:6px;margin:3px;color:#233b69}.score{color:#087f5b;font-size:28px;font-weight:800;text-align:right}[data-testid="stVerticalBlockBorderWrapper"]{background:white;border-radius:14px}.stButton button{border-radius:8px}</style><div class="hero"><small>OFFRE INTELLIGENTE • CARRIÈRE & IA</small><h1>Trouvez le stage qui vous correspond.</h1>Importez votre CV. Découvrez vos opportunités et postulez.</div>''',unsafe_allow_html=True)
@st.cache_data(show_spinner=False)
def rank(cv,semantic,offers):
 return sorted([(o,analyze(cv,o['title']+'\n'+o['desc'],semantic)) for o in offers],key=lambda x:x[1]['score'],reverse=True)
def tags(values):
 st.markdown(''.join('<span class="tag">'+html.escape(v)+'</span>' for v in values),unsafe_allow_html=True)
@st.cache_data(show_spinner=False)
def read_profile(data):
 cv=pdf_text(data)
 return cv,extract(cv) if cv.strip() else None
semantic=True
cv=''; info=None
with st.sidebar:
 st.header('Mon CV')
 f=st.file_uploader('Importer votre CV PDF',type='pdf')
 st.divider()
 st.subheader('Points forts de votre CV')
 if f:
  try: cv,info=read_profile(f.getvalue())
  except Exception: st.error('Impossible de lire ce PDF.')
  if info:
   st.success('CV analysé')
   if info['skills']: st.write('✓ '+str(len(info['skills']))+' compétences mentionnées dans le CV')
   if info['degrees']: st.write('✓ Formation mentionnée : '+', '.join(dict.fromkeys(info['degrees'])))
   groups={'Data & IA':{'Python','SQL','Machine Learning','Deep Learning','NLP','Spark','Power BI','Data Engineering'},'Développement web':{'HTML','CSS','JavaScript','React','Django','PHP','Angular'},'Cloud & DevOps':{'Docker','Kubernetes','AWS','Azure','GCP','CI/CD','Linux'},'Compétences comportementales':{'Communication','Autonomie','Adaptabilité','Travail en équipe','Rigueur'}}
   domains=[]
   for name,skills in groups.items():
    hits=sorted(set(info['skills']) & skills)
    if hits:
     st.write('✓ '+name+' : '+', '.join(hits))
     if name!='Compétences comportementales' and len(hits)>=2: domains.append(name)
   st.markdown('**Compétences détectées**'); tags(info['skills'])
   if not info['skills']: st.caption('Aucune compétence du dictionnaire détectée.')
   st.markdown('**Domaines professionnels suggérés**')
   for domain in domains: st.write('• '+domain)
   if not domains: st.caption('Pas assez d’indices pour suggérer un domaine.')
   st.caption('Mentions détectées dans le CV, sans validation du niveau de maîtrise.')
  elif not cv.strip(): st.warning('PDF sans texte exploitable ou illisible.')
 else: st.info('Importez votre CV pour découvrir vos points forts.')
page=st.radio('Navigation',['Offres recommandées','Mes candidatures'],horizontal=True,label_visibility='collapsed')
if page=='Mes candidatures':
 with db() as c: rows=c.execute('SELECT id,title,url,status FROM applications').fetchall()
 if not rows: st.info('Aucune candidature enregistrée.')
 for id,title,url,status in rows:
  with st.container(border=True):
   st.subheader(title); st.link_button('Voir l’offre',url); states=['À préparer','Envoyée','Entretien','Acceptée','Refusée']; new=st.selectbox('Statut déclaré',states,index=states.index(status),key=f's{id}')
   if new!=status:
    with db() as c: c.execute('UPDATE applications SET status=? WHERE id=?',(new,id))
else:
 st.caption('Collecte directe sur Stage.ma, Stagiaires.ma et ReKrute • disponibilité à confirmer sur le site original.')
 a,b,c=st.columns(3)
 a.link_button('Stage.ma','https://stage.ma/offres-stage'); b.link_button('Stagiaires.ma','https://www.stagiaires.ma'); c.link_button('ReKrute','https://www.rekrute.com')
 if not f:
  st.info('Importez votre CV dans le panneau de gauche pour afficher automatiquement les offres classées selon votre profil.')
  st.stop()
 if not info: st.error('CV sans texte exploitable.'); st.stop()
 @st.cache_data(ttl=3600,show_spinner=False)
 def online(terms,expand):
  return fetch_offers(terms,expand)
 options=['Tous les domaines']+list(FIELDS)
 default=suggest(cv,info['skills'])
 field=st.selectbox('Domaine recherché (suggestion basée sur votre CV)',options,index=options.index(default),key='field_'+hashlib.sha256(f.getvalue()).hexdigest())
 extra=st.text_input('Facultatif • Remplacer le domaine par des mots-clés séparés par des virgules',placeholder='Ex. économétrie, études économiques')
 terms=keywords(field,extra)
 st.caption('Les liens les plus proches du domaine sont consultés en premier. Aucun CV envoyé aux sites.')
 expand=st.checkbox('Élargir avec SerpAPI sur les trois mêmes sites',value=False,disabled=not terms,help='Jusqu’à 3 requêtes par recherche hors cache. Seuls les six premiers mots-clés sont envoyés. Ne saisissez aucune donnée personnelle.')
 if st.button('Actualiser les offres'): online.clear()
 with st.spinner('Recherche des annonces en ligne…'):
  OFFERS,status=online(terms,expand)
 with st.expander('État des sources', expanded=True):
  for source,message in status.items(): st.write(source+': '+message)
 if not OFFERS:
  st.warning('Aucune annonce récupérée. Consultez les sources ou réessayez. Aucun catalogue fixe utilisé.')
  st.stop()
 with st.spinner('Analyse NLP et classement des offres…'):
  results=rank(cv,semantic,OFFERS)
 a,b,c=st.columns(3); a.metric('Offres analysées',len(results)); b.metric('Meilleur match',f"{results[0][1]['score']} %"); c.metric('Compétences détectées',len(info['skills']))
 with st.expander('Mon profil détecté'):
  tags(info['skills']); st.write('Diplômes :',', '.join(info['degrees']) or 'Non détectés'); st.caption(info['mode'])
 st.subheader('Offres recommandées pour vous')
 st.caption('Le meilleur score indiqué ci-dessus concerne toutes les annonces avant filtrage. Le filtre de domaine utilise des mots-clés et peut écarter des offres pertinentes.')
 a,b,c=st.columns(3); q=a.text_input('Métier ou compétence'); city=b.selectbox('Ville',['Toutes']+sorted({o['city'] for o in OFFERS})); minimum=c.slider('Compatibilité minimale',0,100,0)
 sources=st.multiselect("Sources",sorted({o["source"] for o in OFFERS}),default=sorted({o["source"] for o in OFFERS}))
 kinds=st.multiselect("Types de contrat",sorted({o["kind"] for o in OFFERS}),default=sorted({o["kind"] for o in OFFERS}))
 mode=st.radio('Pertinence',['Domaine et stages proches','Domaine uniquement','Toutes les annonces'],horizontal=True)
 results=sorted(results,key=lambda pair:level(pair[0],terms,field,info['skills']),reverse=True)
 summary=st.empty()
 last=None
 stages=st.checkbox('Stages uniquement',value=True)
 count=0
 for o,r in results:
  tier=level(o,terms,field,info['skills'])
  if tier < [1,2,0][['Domaine et stages proches','Domaine uniquement','Toutes les annonces'].index(mode)]: continue
  if stages and not __import__('re').search(r'(?i)\b(stage[s]?|stagiaires?|pfe|interns?|internship[s]?)\b',o['title']+' '+o['kind']): continue
  if o['source'] not in sources or o['kind'] not in kinds: continue
  if city!='Toutes' and city!=o['city'] or r['score']<minimum or q.casefold() not in (o['title']+' '+o['desc']+' '+o['company']).casefold(): continue
  if tier!=last:
   st.subheader(['Autres annonces','Stages proches à vérifier','Domaine ciblé'][tier] if terms else 'Tous les domaines')
   last=tier
  count+=1; key=o['slug']+hashlib.sha256(f.getvalue()).hexdigest()[:12]
  with st.container(border=True):
   a,b=st.columns([5,1]); a.subheader(o['title']); a.caption(o['company']+' • '+o['city']+' • '+o['kind']+' • '+o['source']); b.markdown(f'<div class="score">{r["score"]}%</div>',unsafe_allow_html=True); b.caption('Compatibilité indicative'); tags(r['offer_info']['skills']); st.caption(r['similarity_mode'])
   a,b,c=st.columns(3)
   if a.button('Analyser l’offre',key='a'+key,type='primary'): st.session_state['detail']=key
   b.link_button('Postuler',o['url'])
   if c.button('Enregistrer',key='s'+key):
    with db() as conn:
     if not conn.execute('SELECT 1 FROM applications WHERE url=?',(o['url'],)).fetchone(): conn.execute('INSERT INTO applications(title,url,status) VALUES(?,?,?)',(o['title'],o['url'],'À préparer'))
    st.success('Enregistrée, non envoyée.')
   if st.session_state.get('detail')==key:
    st.write(o['desc']); st.progress(r['score']/100); a,b=st.columns(2); a.success('Vos compétences adaptées à l’offre : '+(', '.join(r['found']) or 'Aucune')); b.warning('Compétences à développer ou à renforcer : '+(', '.join(r['missing']) or 'Aucune'))
    st.markdown('**Détail du score**')
    for label,value in [('Couverture des compétences',r['coverage']),('Similarité sémantique CV/offre' if r['similarity_mode'] == 'Sentence-BERT' else 'Similarité lexicale CV/offre',r['similarity']),('Expérience',r['experience'])]:
     if value is None: st.caption(label+' : non évaluable')
     else: st.progress(max(0.,min(1.,float(value))),text=f'{label} : {value*100:.1f} %')
    st.write('Diplômes mentionnés dans l’offre :',', '.join(r['offer_info']['degrees']) or 'Non détectés')
    st.subheader('Recommandations personnalisées')
    if r['missing']:
     st.markdown('**1. Comment améliorer votre profil ?**')
     evidence=retrieve(r['missing'])
     for skill,doc in zip(r['missing'],evidence):
      lesson,project=improvement(skill)
      with st.container(border=True):
       st.markdown('**'+skill+'**')
       st.write('À apprendre : '+lesson)
       st.write('Mini-projet conseillé : '+project)
       st.write('Dans votre CV : mentionnez cette compétence après l’avoir pratiquée, avec un exemple concret.')
       if doc['source'].startswith('Guide local'): st.caption('Conseil issu du guide de compétences intégré.')
     st.caption('Ces compétences ne figurent pas clairement dans votre CV. Si vous les maîtrisez déjà, précisez votre expérience réelle. Certaines peuvent être facultatives.')
    else:
     st.success('Aucune compétence supplémentaire identifiée parmi les exigences reconnues.')
    if r['found']:
     st.markdown('**2. Mettez en valeur vos points forts**')
     tags(r['found'])
     st.write('Pour chaque compétence pertinente, indiquez un projet réalisé, votre rôle et un résultat concret.')
    st.markdown('**3. Préparez votre candidature**')
    st.write('Relisez les missions et les conditions de l’offre originale. Adaptez votre CV aux compétences réellement acquises et préparez un exemple de projet à présenter en entretien.')
    import plotly.express as px
    st.plotly_chart(px.bar(x=['Compétences adaptées','À développer ou renforcer'],y=[len(r['found']),len(r['missing'])],labels={'x':'Compétences','y':'Nombre'}),width="stretch",key="chart_"+key)
    letter=f"Madame, Monsieur,\nJe souhaite postuler à votre offre {o['title']}. Mes compétences pertinentes : {', '.join(r['found']) or 'voir mon CV'}. Je souhaite contribuer à vos projets et développer mon expérience.\nCordialement."
    st.download_button('Télécharger la lettre de motivation',letter,'lettre.txt',key='l'+key)
 summary.write(f'**{count} offre(s) affichée(s) sur {len(results)} analysées** · Domaine prioritaire, puis score CV dans chaque groupe.')
 if not count: st.info('Essayez « Toutes les annonces » ou élargissez les mots-clés.')
