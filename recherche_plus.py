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

def collect(source, config, terms=(), seeds=()):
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
        pages=[start]
        labels=dict(seeds)
        links=list(labels)
        for page in pages:
            try:
                soup=get(page)
            except (requests.RequestException,ValueError) as exc:
                errors.append(str(exc))
                if getattr(getattr(exc,'response',None),'status_code',0) in (403,429): return jobs, 'Accès refusé ou limité. Collecte interrompue.'
                continue
            jobs.extend(parse_jobs(soup,page,source,domains))
            if source=='Stagiaires.ma':
                links.extend(stagiaires_links(soup,page))
            for a in soup.select('a[href],link[rel=next][href]'):
                u=urljoin(page,a['href']).split('#')[0]
                if not allowed_host(u,domains): continue
                p=urlsplit(u)
                label=a.get_text(' ',strip=True)
                if 'next' in a.get('rel',[]) or re.search(r'(?:[?&](?:page|p)=|/page/)\d+',u) or norm(label) in ('suivant','suivante','next','page suivante','voir toutes les offres'):
                    if len(pages)<5 and u not in pages: pages.append(u)
                elif detail(u):
                    labels[u]=labels.get(u,'')+' '+label
                    links.append(u)
        links=list(dict.fromkeys(links))
        links.sort(key=lambda u: -hits(urlsplit(u).path+' '+labels.get(u,''),terms))
        for u in links[:45]:
            try:
                jobs.extend(parse_jobs(get(u), u, source, domains))
            except (requests.RequestException, ValueError, TypeError, AttributeError) as e:
                errors.append(str(e))
                if isinstance(e, requests.HTTPError) and e.response is not None and (e.response.status_code in (403,429)):
                    break
    except (requests.RequestException, ValueError, TypeError, AttributeError) as e:
        errors.append(str(e))
    finally:
        session.close()
    return (jobs, f'{len(jobs)} annonce(s) extraite(s)' + (f' ; {len(errors)} erreur(s) : {errors[0]}' if errors else ' ; aucune métadonnée JobPosting trouvée' if not jobs else ''))

def fetch_offers(terms=(), expand=False):
    seeds,msg=discover(terms) if expand else ({},'')
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda item: collect(*item, terms=terms,seeds=seeds.get(item[0],{})), SOURCES.items()))
    unique = {}
    status = {'Recherche complémentaire':msg} if msg else {}
    for source, (jobs, msg) in zip(SOURCES, results):
        status[source] = msg
        for j in jobs:
            unique[j['url'].split('?')[0]] = j
    return (list(unique.values()), status)


import unicodedata
from urllib.parse import unquote

def norm(value):
    s = unicodedata.normalize('NFKD', unquote(str(value)).casefold())
    return ' '.join(re.findall('[a-z0-9]+', ''.join(c for c in s if not unicodedata.combining(c))))

FIELDS = {
 'Data et IA': 'data|donnees|intelligence artificielle|ia|ai|machine learning|deep learning|nlp|bert|rag|mlops|spark|power bi|business intelligence|data science|analytics|big data|etl|llm|tensorflow|scientist',
 'Économie et statistiques': 'economie|economiste|economique|economics|econometrie|econometrics|statistiques|statistique|etudes economiques|analyse economique|stata|spss',
 'Finance et comptabilité': 'finance|financier|financiere|comptable|comptabilite|audit|banque|bancaire|fiscalite|controle de gestion|tresorerie',
 'Développement informatique': 'developpeur|developer|developpement web|logiciel|software|full stack|fullstack|frontend|backend|django|react|laravel|javascript|java',
 'Cloud et réseaux': 'cloud|devops|reseaux|kubernetes|cybersecurite|infrastructure|docker',
 'Ressources humaines': 'ressources humaines|rh|recrutement|paie|recruitment',
 'Marketing et communication': 'marketing|community manager|communication digitale|seo|social media',
 'Commerce': 'commerce|commercial|commerciale|ventes|sales|business development',
 'Logistique': 'logistique|supply chain|achats|transport|approvisionnement',
 'Génie civil': 'genie civil|btp|travaux publics|construction',
 'Design': 'design|designer|graphisme|graphiste|illustrator|photoshop',
}
def hits(text, terms):
    s=' '+norm(text)+' '
    return sum(' '+t+' ' in s for t in terms if t)

def suggest(cv,skills):
    text=cv+' '+' '.join(skills)
    scores={k:hits(text,v.split('|')) for k,v in FIELDS.items()}
    return max(scores,key=scores.get) if max(scores.values()) else 'Tous les domaines'

def keywords(field, extra):
    custom=tuple(filter(None,(norm(t) for t in extra.split(','))))
    return custom or tuple(filter(None,FIELDS.get(field,'').split('|')))

import os
def detail(u):
    return bool(re.search(r'/offres-stage/[^/]+|/stage-emploi-maroc/[^/]+|offre-emploi-[^/]+\.html',urlsplit(u).path))

def discover(terms):
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    key=os.getenv('SERPAPI_KEY')
    if not key: return {},'Clé SERPAPI_KEY absente. Collecte directe maintenue.'
    seeds={}
    errors=0
    group=' OR '.join('"'+t+'"' for t in terms[:6])
    for name,(_,domains) in SOURCES.items():
        try:
            resp=requests.get('https://serpapi.com/search.json',params=dict(engine='google',gl='ma',hl='fr',q=f'site:{domains[0]} stage Maroc ({group})',api_key=key),timeout=12)
            if resp.status_code!=200:
                errors+=1
                if resp.status_code in (401,403,429): break
                continue
            data=resp.json()
            if data.get('error'): errors+=1
            for row in data.get('organic_results') or []:
                u=row.get('link') or ''
                if allowed_host(u,domains) and detail(u):
                    seeds.setdefault(name,{})[u]=str(row.get('title',''))
        except (requests.RequestException,ValueError,TypeError,AttributeError):
            errors+=1
    return seeds,f'{sum(map(len,seeds.values()))} liens candidats avant vérification, {errors} erreur(s)'

FIELDS['Data et IA']+='|informatique decisionnelle|data engineering|analytique|bi|datamining|sql|python|tableau|analyse de donnees'
def level(job,terms,field,skills):
    if not terms: return 2
    title=norm(job['title'])
    body=job['desc']
    direct=hits(title,terms)
    technical=[norm(x) for x in skills if norm(x) in terms and len(norm(x))>2]
    common=hits(body,set(technical))
    other=any(hits(title,v.split('|')) for k,v in FIELDS.items() if k!=field)
    if field=='Data et IA' and terms==keywords(field,''):
        strong=hits(title,'data|donnees|machine learning|deep learning|intelligence artificielle|nlp|power bi|business intelligence|mlops|bi|ia generative|ingenieur ia'.split('|'))
        if strong and (not other or hits(title,['data analyst','analyste de donnees','data engineer','data scientist'])): return 2
        if other and not strong and common<2: return 0
    elif direct: return 2
    if direct or common>=1 or hits(body,terms)>=2: return 1
    return 0
