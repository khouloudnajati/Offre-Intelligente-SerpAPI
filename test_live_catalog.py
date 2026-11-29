from bs4 import BeautifulSoup
from live_catalog import parse_jobs,allowed_host

def test_metadata():
 s=BeautifulSoup('<script type="application/ld+json">{"@graph":[{"@type":"JobPosting","title":"Data Analyst","description":"Python SQL","hiringOrganization":{"name":"Test"}}]}</script>','html.parser')
 jobs=list(parse_jobs(s,'https://stage.ma/offres-stage/test','Stage.ma',('stage.ma',)))
 assert len(jobs)==1 and jobs[0]['desc']=='Python SQL'
def test_host():
 assert not allowed_host('https://stage.ma.evil.org/',('stage.ma',))

def test_targeted(monkeypatch):
 import live_catalog as m
 monkeypatch.setenv('SERPAPI_KEY','test-only')
 calls=[]
 class Response:
  status_code=200
  def json(self):
   return {'jobs_results':[{'title':'Data Engineer','description':'SQL Spark','apply_options':[{'link':'https://example.org/job'}]}]}
 def fake(url,params,timeout):
  calls.append(params); return Response()
 monkeypatch.setattr(m.requests,'get',fake)
 jobs,status=m.fetch_targeted_offers(('Data Engineer',))
 assert len(jobs)==1 and calls[0]['q']=='stage PFE Data Engineer Maroc'
 assert m.profile_queries(['SQL','Spark'])==('Data Engineer',)
 assert jobs[0]['url']=='https://example.org/job'
