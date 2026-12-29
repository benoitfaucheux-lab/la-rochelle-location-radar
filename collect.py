import json,re,urllib.parse,urllib.request,xml.etree.ElementTree as ET
from datetime import datetime,timezone
from pathlib import Path
# Veille publique. Les entreprises sont des cibles de recherche, non des partenaires connectés.
areas=['La Rochelle','Aytré','Lagord','Périgny','Puilboreau','Châtelaillon-Plage','Nieul-sur-Mer','Angoulins','Dompierre-sur-Mer','Salles-sur-Mer']
queries=[('Demandes',f'"{a}" "recherche logement"') for a in areas[:6]]
queries += [('Mobilité professionnelle',f'"{a}" "déplacement professionnel" logement') for a in areas[:4]]
queries += [('Entreprises',f'"{name}" "La Rochelle" recrutement chantier mission') for name in ['Alstom','Fountaine Pajot','Eiffage','VINCI Construction','La Rochelle Université']]
queries += [('Saisonniers / étudiants','"La Rochelle" logement saisonnier stagiaire étudiant'),('Événements','"La Rochelle" congrès salon événement professionnel')]
wrong=re.compile(r'la roche.sur.yon|libourne|anglet|marmande|blaye',re.I)
seen=set();items=[];errors=[]
for group,q in queries:
 try:
  url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q,'hl':'fr','gl':'FR','ceid':'FR:fr'})
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=18) as response:root=ET.fromstring(response.read(1500000))
  for entry in root.findall('./channel/item'):
   title=(entry.findtext('title') or '').strip();link=(entry.findtext('link') or '').strip()
   if not title or not link.startswith('https://') or link in seen or wrong.search(title):continue
   if not any(a.casefold() in title.casefold() for a in areas) and not ('rochelais' in title.casefold()):continue
   seen.add(link)
   items.append({'title':title[:250],'url':link,'date':(entry.findtext('pubDate') or '')[:90],'category':group,'source':'Google Actualités (recherche publique)'})
 except Exception as exc:errors.append(group+': '+type(exc).__name__)
items=items[:150]
Path('feed.json').write_text(json.dumps({'version':3,'updated':datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),'items':items,'errors':errors,'sources_connected':['Google Actualités RSS'],'sources_assisted':['Facebook','LinkedIn','Leboncoin','Sites entreprises']},ensure_ascii=False,indent=2),encoding='utf-8')
print('Signaux:',len(items),'erreurs:',len(errors))
