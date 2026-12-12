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

def collect(source, config, terms=()):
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
        labels = {}
        for a in soup.select('a[href]'):
            u = urljoin(start, a['href']).split('#')[0]
            path = urlsplit(u).path
            labels[u] = a.get_text(' ',strip=True)
            if allowed_host(u, domains) and re.search('/offres-stage/[^/]+|/stage-emploi-maroc/[^/]+|offre-emploi-[^/]+\\.html', path) and (u not in links):
                links.append(u)
        links.sort(key=lambda u: -hits(urlsplit(u).path+' '+labels.get(u,''),terms))
        for u in links[:30]:
            try:
                jobs.extend(parse_jobs(get(u), u, source, domains))
            except (requests.RequestException, ValueError, TypeError, AttributeError) as e:
                errors.append(str(e))
                if isinstance(e, requests.HTTPError) and e.response is not None and (e.response.status_code == 403):
                    break
    except (requests.RequestException, ValueError, TypeError, AttributeError) as e:
        errors.append(str(e))
    finally:
        session.close()
    return (jobs, f'{len(jobs)} annonce(s) extraite(s)' + (f' ; {len(errors)} erreur(s) : {errors[0]}' if errors else ' ; aucune métadonnée JobPosting trouvée' if not jobs else ''))

def fetch_offers(terms=()):
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda item: collect(*item, terms=terms), SOURCES.items()))
    unique = {}
    status = {}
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

def matches(job,terms):
    if not terms: return True
    if hits(job['title'],terms): return True
    if any(hits(job['title'],v.split('|')) for v in FIELDS.values()): return False
    return hits(job['desc'],terms)>=min(2,len(terms))
