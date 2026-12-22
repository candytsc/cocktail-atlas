"""Discover public competition pages; keep unreviewed discoveries separate."""
import json, re, datetime, hashlib, time
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import requests
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parent
CAT=ROOT/'catalog.json'; STATE=ROOT/'source-state.json'
SOURCES=[
 ('IBA', 'https://iba-world.com/'),
 ('IBA', 'https://iba-world.com/2026/10/24/world-cocktail-championship-2026-macau/'),
 ('Bacardí Legacy','https://www.diffordsguide.com/competition/1082/bacardi-legacy-global/winning-cocktails'),
 ('Patrón Perfectionists','https://www.academiapatron.com/proof-reads/past-perfectionists'),
 ('Diageo World Class','https://www.diageo.com/en/news-and-media/press-releases')]
PAT=re.compile(r'world.cocktail.championship|\bwcc\b|bacard[ií].*legacy|perfectionists?|world.class.*(?:global|winner|final)|global.*(?:bartender|champion)',re.I)
SESS=requests.Session(); SESS.headers['User-Agent']='CocktailAtlas/1.0 (personal recipe source index)'
def get(u):
 r=SESS.get(u,timeout=25); r.raise_for_status(); return r

def extract(soup):
 """Conservative preview: IBA explicit SUPER FINAL RECIPE labels and ingredient lists."""
 previews=[]
 for node in soup.find_all(['p','h2','h3','h4','strong']):
  text=' '.join(node.stripped_strings)
  m=re.fullmatch(r'SUPER FINAL RECIPE\s*[·:–-]\s*(.+)',text,re.I)
  if not m: continue
  ul=node.find_next('ul')
  if not ul: continue
  ingredients=[li.get_text(' ',strip=True) for li in ul.find_all('li',recursive=False)]
  if not ingredients or not all(re.search(r'\d|top up',i,re.I) for i in ingredients):continue
  rec={'name':m.group(1),'ingredients':ingredients}
  if rec not in previews:previews.append(rec)
 return previews

def run():
 data=json.loads(CAT.read_text()); state=json.loads(STATE.read_text()) if STATE.exists() else {}
 candidates={c['url']:c for c in data.get('candidates',[])}
 known={r['source'] for r in data['recipes']}|{r.get('awardSource','') for r in data['recipes']}
 discovered={}; ok=0
 def add(u,t,c):
  u=u.split('#')[0].rstrip('/')+'/' if urlsplit(u).netloc=='iba-world.com' else u.split('#')[0]
  if u not in known and u not in {v for _,v in SOURCES} and u.startswith('https://'):discovered[u]={'url':u,'title':t[:220],'competition':c}
 for comp,u in SOURCES:
  try:
   soup=BeautifulSoup(get(u).text,'html.parser'); main=soup.find('main') or soup.find('article') or soup.body or soup
   content=' '.join(main.stripped_strings); digest=hashlib.sha256(content.encode()).hexdigest()
   if u in state and digest!=state[u] and u not in known: candidates.setdefault(u,{'url':u,'title':comp+' · 来源网页有更新','competition':comp})
   state[u]=digest;ok+=1
   for a in main.select('a[href]'):
    title=a.get_text(' ',strip=True); link=urljoin(u,a['href']); domain=urlsplit(link).netloc
    if domain==urlsplit(u).netloc and PAT.search(title+' '+link) and len(title)>8:add(link,title,comp)
  except Exception as e: print('Source unavailable:',u,str(e))
 # IBA WordPress search, if publicly enabled. Failure is not treated as absence of new recipes.
 try:
  for q in ['world cocktail championship','WCC']:
   for item in get('https://iba-world.com/wp-json/wp/v2/search?per_page=30&search='+requests.utils.quote(q)).json():
    if item.get('url') and item.get('title'):add(item['url'],BeautifulSoup(item['title'],'html.parser').get_text(),'IBA')
  ok+=1
 except Exception as e:print('IBA search unavailable:',str(e))
 for u,c in list(discovered.items())[:40]:
  if u in candidates:continue
  try:
   if c['competition']=='IBA':
    soup=BeautifulSoup(get(u).text,'html.parser'); c['previews']=extract(soup)
   candidates[u]=c
  except Exception as e: print('Candidate fetch failed:',u,str(e)); candidates[u]=c
  time.sleep(.3)
 if ok==0:raise RuntimeError('All sources unavailable; retaining existing catalog.')
 data['candidates']=list(candidates.values());data['updated']=datetime.date.today().isoformat();CAT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');STATE.write_text(json.dumps(state,indent=2)+'\n');print(f'{ok} successful source checks; {len(candidates)} candidates; {len(data["recipes"])} reviewed recipes retained.')
if __name__=='__main__':run()
