import json,re,urllib.parse,urllib.request,xml.etree.ElementTree as ET
from datetime import datetime,timezone
from pathlib import Path
queries=['"recherche logement" "La Rochelle"','"cherche location" "La Rochelle"','"hébergement temporaire" "La Rochelle"','"déplacement professionnel" "La Rochelle" logement','"logement saisonnier" "La Rochelle"']
place=re.compile(r'la rochelle|rochelais|aytré|lagord|périgny|puilboreau',re.I)
wrong=re.compile(r'la roche.sur.yon|libourne|anglet|marmande|blaye|saintes|la tremblade',re.I)
housing=re.compile(r'logement|location|hébergement|appartement|maison|meublé|saisonnier|étudiant|stagiaire',re.I)
exclude=re.compile(r'logement social|hlm|attribution|incendie|sinistré|ehpad',re.I)
request=re.compile(r'je cherche|nous cherchons|recherche (un |une |des )?(logement|location|maison|appartement)|cherche (un |une )?(logement|location|maison|appartement)',re.I)
professional=re.compile(r'mission|chantier|mobilité|déplacement professionnel|recrutement|salarié|entreprise|stagiaire|saisonnier',re.I)
items=[];seen=set();errors=[]
for q in queries:
 try:
  url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q,'hl':'fr','gl':'FR','ceid':'FR:fr'})
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20) as r:root=ET.fromstring(r.read(2000000))
  for entry in root.findall('./channel/item'):
   title=(entry.findtext('title') or '').strip();link=(entry.findtext('link') or '').strip()
   if not title or not link.startswith('https://') or link in seen:continue
   seen.add(link)
   if wrong.search(title) or not place.search(title) or not housing.search(title) or exclude.search(title):continue
   cat='demande_a_verifier' if request.search(title) else ('opportunite_professionnelle' if professional.search(title) else 'information_marche')
   items.append({'title':title[:250],'url':link,'category':cat,'date':(entry.findtext('pubDate') or '')[:80]})
 except Exception as e:errors.append(type(e).__name__)
items.sort(key=lambda x:['demande_a_verifier','opportunite_professionnelle','information_marche'].index(x['category']))
Path('feed.json').write_text(json.dumps({'version':2,'updated':datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),'items':items[:100],'errors':errors},ensure_ascii=False,indent=2),encoding='utf-8')
