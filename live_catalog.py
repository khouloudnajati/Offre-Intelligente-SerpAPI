"""Public JobPosting metadata, with robots.txt checks and no CV transmission."""
import hashlib, json, re, time
from urllib.parse import urljoin, urlsplit, urlencode
from urllib.robotparser import RobotFileParser
from concurrent.futures import ThreadPoolExecutor
import requests
from bs4 import BeautifulSoup
SOURCES = {'Stage.ma': ('https://stage.ma/offres-stage', ('stage.ma',)), 'Stagiaires.ma': ('https://www.stagiaires.ma/', ('stagiaires.ma',)), 'ReKrute': ('https://www.rekrute.com/', ('rekrute.com',))}
UA = 'OffreIntelligente/1.0'

def allowed_host(url, domains):
    p = urlsplit(url)
    h = p.hostname or ''
    return p.scheme == 'https' and any((h == d or h.endswith('.' + d) for d in domains))

def postings(obj):
    if isinstance(obj, list):
        for x in obj:
            yield from postings(x)
    elif isinstance(obj, dict):
        t = obj.get('@type', [])
        if 'JobPosting' in ([t] if isinstance(t, str) else t):
            yield obj
        for v in obj.values():
            if isinstance(v, (dict, list)):
                yield from postings(v)

def parse_jobs(soup, url, source, domains):
    from datetime import datetime, timezone
    raw = [script.get_text() for script in soup.select('script[type="application/ld+json"]')]
    if source == 'Stagiaires.ma':
        for payload in next_payloads(soup):
            for m in re.finditer('"__html"\\s*:\\s*', payload):
                try:
                    value, _ = json.JSONDecoder().raw_decode(payload[m.end():])
                    if isinstance(value, str) and 'JobPosting' in value:
                        raw.append(value)
                except ValueError:
                    continue
    for content in raw:
        try:
            data = json.loads(content)
        except (ValueError, TypeError):
            continue
        for j in postings(data):
            title = str(j.get('title') or '').strip()
            desc = BeautifulSoup(str(j.get('description') or ''), 'html.parser').get_text(' ', strip=True)
            link = urljoin(url, str(j.get('url') or url))
            if not title or not desc or (not allowed_host(link, domains)):
                continue
            try:
                if j.get('validThrough') and datetime.fromisoformat(j['validThrough'].replace('Z', '+00:00')).date() < datetime.now(timezone.utc).date():
                    continue
            except (ValueError, TypeError):
                pass
            org = j.get('hiringOrganization') or {}
            loc = j.get('jobLocation') or {}
            loc = loc[0] if isinstance(loc, list) and loc else loc
            addr = loc.get('address', {}) if isinstance(loc, dict) else {}
            kind = j.get('employmentType') or 'Non précisé'
            yield dict(title=title, desc=desc, company=str(org.get('name', 'Non précisée') if isinstance(org, dict) else org), city=str(addr.get('addressLocality', 'Non précisée') if isinstance(addr, dict) else addr), kind=', '.join(map(str, kind)) if isinstance(kind, list) else str(kind), url=link, source=source, slug=hashlib.sha256(link.encode()).hexdigest()[:20])

def next_payloads(soup):
    for script in soup.find_all('script'):
        for match in re.finditer('self\\.__next_f\\.push\\((\\[.*?\\])\\)\\s*;?\\s*$', script.get_text(), re.S):
            try:
                data = json.loads(match.group(1))
                if len(data) > 1 and isinstance(data[1], str):
                    yield data[1]
            except (ValueError, TypeError):
                continue

def stagiaires_links(soup, start):
    for payload in next_payloads(soup):
        for match in re.finditer('"offers"\\s*:\\s*', payload):
            try:
                offers, _ = json.JSONDecoder().raw_decode(payload[match.end():])
            except ValueError:
                continue
            if not isinstance(offers, list):
                continue
            for offer in offers:
                if not isinstance(offer, dict):
                    continue
                ident = str(offer.get('id', ''))
                slug = str(offer.get('slug', ''))
                if re.fullmatch('\\d+', ident) and re.fullmatch('[a-zA-Z0-9-]+', slug):
                    yield urljoin(start, f'/stage-emploi-maroc/{ident}-{slug}')

def collect(source, config):
    start, domains = config
    robots = {}
    session = requests.Session()
    session.headers['User-Agent'] = UA

    def get(url):
        if not allowed_host(url, domains):
            raise ValueError('Domaine non autorisé')
        p = urlsplit(url)
        origin = p.scheme + '://' + p.netloc
        if origin not in robots:
            r = session.get(origin + '/robots.txt', timeout=8, allow_redirects=False)
            if r.status_code != 200:
                raise ValueError('robots.txt indisponible : collecte suspendue')
            rp = RobotFileParser()
            rp.parse(r.text.splitlines())
            robots[origin] = rp
        rp = robots[origin]
        if not rp.can_fetch(UA, url):
            raise ValueError('Collecte interdite par robots.txt')
        time.sleep(max(1, rp.crawl_delay(UA) or 0))
        r = session.get(url, timeout=10, allow_redirects=False)
        r.raise_for_status()
        if r.status_code != 200:
            raise ValueError('Redirection ou réponse non exploitable')
        return BeautifulSoup(r.text, 'html.parser')
    jobs = []
    errors = []
    try:
        soup = get(start)
        jobs.extend(parse_jobs(soup, start, source, domains))
        links = list(dict.fromkeys(stagiaires_links(soup, start))) if source == 'Stagiaires.ma' else []
        for a in soup.select('a[href]'):
            u = urljoin(start, a['href']).split('#')[0]
            path = urlsplit(u).path
            if allowed_host(u, domains) and re.search('/offres-stage/[^/]+|/stage-emploi-maroc/[^/]+|offre-emploi-[^/]+\\.html', path) and (u not in links):
                links.append(u)
        for u in links[:30]:
            try:
                jobs.extend(parse_jobs(get(u), u, source, domains))
            except (requests.RequestException, ValueError) as e:
                errors.append(str(e))
                if isinstance(e, requests.HTTPError) and e.response is not None and (e.response.status_code == 403):
                    break
    except (requests.RequestException, ValueError) as e:
        errors.append(str(e))
    finally:
        session.close()
    return (jobs, f'{len(jobs)} annonce(s) extraite(s)' + (f' ; {len(errors)} erreur(s) : {errors[0]}' if errors else ' ; aucune métadonnée JobPosting trouvée' if not jobs else ''))

def fetch_offers():
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda item: collect(*item), SOURCES.items()))
    unique = {}
    status = {}
    for source, (jobs, msg) in zip(SOURCES, results):
        status[source] = msg
        for j in jobs:
            unique[j['url'].split('?')[0]] = j
    return (list(unique.values()), status)


PROFILE_QUERIES = [
    ('Data Analyst', {'SQL', 'Power BI', 'Tableau', 'Pandas', 'Data Analysis'}),
    ('Data Engineer', {'SQL', 'Spark', 'PySpark', 'ETL', 'Airflow', 'Kafka', 'Data Engineering'}),
    ('Intelligence artificielle', {'Machine Learning', 'Deep Learning', 'NLP', 'PyTorch', 'TensorFlow', 'BERT'}),
    ('Développeur web', {'HTML', 'CSS', 'JavaScript', 'React', 'Django', 'PHP'}),
    ('DevOps', {'Docker', 'Kubernetes', 'Linux', 'CI/CD', 'DevOps'}),
    ('Ressources humaines', {'Recrutement', 'Sourcing', 'Gestion RH', 'Ressources humaines'}),
    ('Design graphique', {'Photoshop', 'Illustrator', 'InDesign', 'Design graphique'}),
    ('Marketing digital', {'Marketing', 'SEO', 'SEA', 'Marketing digital'}),
    ('Comptabilité', {'Comptabilité', 'Audit', 'Fiscalité', 'Finance'}),
]


def profile_queries(skills):
    present = {x.casefold() for x in skills}
    ranked = sorted(PROFILE_QUERIES, key=lambda item: -len(present & {x.casefold() for x in item[1]}))
    return tuple(name for name, terms in ranked if len(present & {x.casefold() for x in terms}) >= 2)[:10]


def relevant(job, query):
    import unicodedata
    def norm(s):
        return ''.join(c for c in unicodedata.normalize('NFKD', s.casefold()) if not unicodedata.combining(c))
    title = norm(job['title']); desc = norm(job['desc'])
    terms = dict(PROFILE_QUERIES).get(query, {query})
    aliases = {'Data Analyst': ['data analyst','analyste data','business intelligence','analyste de donnees'], 'Data Engineer':['data engineer','ingenieur data','ingenieur de donnees'], 'Intelligence artificielle':['intelligence artificielle','machine learning','data scientist','deep learning'], 'Développeur web':['developpeur web','full stack','frontend','backend'], 'DevOps':['devops','cloud engineer']}
    if any(norm(t) in title for t in aliases.get(query,[query])): return True
    # Generic titles need multiple technical signals; exclude clearly unrelated titles.
    if any(t in title for t in ['marketing','ressources humaines','recrutement','commercial','fiscal','tax','graphique','comptabil']) and query in ['Data Analyst','Data Engineer','Intelligence artificielle','Développeur web','DevOps']: return False
    return sum(bool(re.search(r'(?<!\w)'+re.escape(norm(t))+r'(?!\w)',desc)) for t in terms)>=2

# Recherche distante via Google Jobs (SerpAPI), sans transmission du CV.
def fetch_targeted_offers(queries):
    import os
    from dotenv import load_dotenv
    load_dotenv()
    key = os.getenv('SERPAPI_KEY', '').strip()
    if not key:
        return [], {'SerpAPI': 'Clé SERPAPI_KEY absente du fichier .env'}
    unique, status = {}, {}
    for query in queries[:10]:
        label = 'Google Jobs / ' + query
        try:
            response = requests.get('https://serpapi.com/search.json', params={'engine':'google_jobs','q':'stage PFE '+query+' Maroc','gl':'ma','hl':'fr','api_key':key}, timeout=35)
            if response.status_code != 200:
                status[label] = f'Erreur HTTP {response.status_code}'
                if response.status_code in (401,403,429): break
                continue
            data = response.json()
            if data.get('error'):
                status[label] = 'Aucun résultat ou erreur API (voir tableau de bord SerpAPI)'
                continue
            jobs = data.get('jobs_results') or []
            count = 0
            for j in jobs:
                title = str(j.get('title') or '').strip()
                desc = str(j.get('description') or '').strip()
                links = [a.get('link','') for a in j.get('apply_options',[]) if isinstance(a,dict)]
                link = next((u for u in links if isinstance(u,str) and urlsplit(u).scheme in ('https','http') and urlsplit(u).hostname), None)
                if not title or not desc or not link: continue
                job = dict(title=title,desc=desc,company=str(j.get('company_name') or 'Non précisée'),city=str(j.get('location') or 'Non précisée'),kind=str((j.get('detected_extensions') or {}).get('schedule_type') or 'Non précisé'),url=link,source=str(j.get('via') or 'Google Jobs'),slug=hashlib.sha256(link.encode()).hexdigest()[:20])
                if not relevant(job,query): continue
                unique[link]=job; count+=1
            status[label]=f'{len(jobs)} annonce(s) reçue(s), {count} pertinente(s) avec lien'
        except (requests.RequestException, ValueError, TypeError):
            status[label]='Erreur réseau ou réponse API invalide'
    return list(unique.values()),status
def dynamic_queries(cv_text):
    from engine import extract, detect_jobs

    info = extract(cv_text)

    queries = detect_jobs(cv_text)
    queries += list(profile_queries(info['skills']))

    unique = []
    seen = set()

    for query in queries:
        query = query.strip()
        key = query.casefold()

        if query and key not in seen:
            unique.append(query)
            seen.add(key)

    return tuple(unique[:8])
