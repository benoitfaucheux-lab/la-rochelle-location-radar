import urllib.parse,urllib.request,xml.etree.ElementTree as ET,json
from datetime import datetime,timezone
from pathlib import Path
queries=['"recherche logement" "La Rochelle"','"cherche appartement" "La Rochelle"','"hébergement mission" "La Rochelle"','"logement temporaire" "La Rochelle"','"logement stagiaire" "La Rochelle"']
items=[];seen=set()
for q in queries:
 try:
  url='https://news.google.com/rss/search?'+urllib.parse.urlencode({'q':q,'hl':'fr','gl':'FR','ceid':'FR:fr'})
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=20) as response: root=ET.fromstring(response.read(2000000))
  for entry in root.findall('./channel/item'):
   title=entry.findtext('title') or '';link=entry.findtext('link') or ''
   if not title or not link.startswith('https://') or link in seen:continue
   seen.add(link);items.append({'title':title[:250],'url':link})
 except Exception as e:print('Flux inaccessible:',type(e).__name__)
Path('feed.json').write_text(json.dumps({'updated':datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),'items':items[:100]},ensure_ascii=False,indent=2),encoding='utf-8')
