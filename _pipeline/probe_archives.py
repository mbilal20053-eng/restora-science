import re, requests
H = {'User-Agent': 'RestoraScienceDocumentary/1.0 (educational video research)'}
seen = set()
for u in ["https://science.nasa.gov/mission/wmap/", "https://science.nasa.gov/mission/wmap/wmap-overview/", "https://science.nasa.gov/mission/cobe/",
          "https://wmap.gsfc.nasa.gov/media/121238/index.html", "https://map.gsfc.nasa.gov/mission/", "https://lambda.gsfc.nasa.gov/product/cobe/",
          "https://science.nasa.gov/mission/wmap/wmap-images/", "https://wmap.gsfc.nasa.gov/resources/imagetopics.html"]:
    try:
        r = requests.get(u, headers=H, timeout=40)
    except Exception as e:
        print(u, e); continue
    imgs = sorted(set(x.split('?')[0] for x in re.findall(r'https://[^"\' )]+/(?:dam/science/missions/(?:wmap|cobe)|wp-content/uploads)[^"\' )]+\.(?:png|jpg|jpeg)', r.text, re.I)))
    new = [i for i in imgs if i not in seen]; seen.update(new)
    print(u, r.status_code, len(new))
    for i in new[:30]:
        print("   ", i)
for q in ["COBE microwave", "Wilkinson Microwave Anisotropy Probe", "cosmic background explorer map", "Big Bang afterglow"]:
    j = requests.get('https://images-api.nasa.gov/search', params={'q': q, 'media_type': 'image'}, headers=H, timeout=60).json()['collection']
    print(q, j['metadata']['total_hits'], [(x['data'][0]['nasa_id'], x['data'][0]['title'][:50]) for x in j['items'][:8]])
