import json, re, sys, html as H
from datetime import date
import os
REPO=os.environ.get('FXV_REPO','.')
def publish(slug, draft, seo_title, meta, h1, cat, cat_id, minutes, alt, card_title, card_desc, related, date_iso, date_fr):
    tpl=open(f'{REPO}/blogue/ozempic-perte-musculaire.html').read()
    body=open(draft).read()
    body=re.sub(r'^<!--.*?-->\n','',body,flags=re.S)
    # FAQ
    faq=body.split('<h2>Questions fréquentes</h2>')[1].split('<h2>')[0]
    qa=re.findall(r'<h3>(.*?)</h3>\s*<p>(.*?)</p>',faq,flags=re.S)
    strip=lambda s:H.unescape(re.sub('<[^>]+>','',s)).strip()
    url=f'https://fxvsolution.com/blogue/{slug}'
    head_ld=json.loads(re.search(r'<script type="application/ld\+json">\n(.*?)\n</script>',tpl,re.S).group(1))
    org=head_ld['@graph'][0]
    graph={"@context":"https://schema.org","@graph":[org,
      {"@type":"BlogPosting","headline":h1,"description":meta,"inLanguage":"fr-CA","datePublished":date_iso,"dateModified":date_iso,
       "mainEntityOfPage":url,"url":url,"image":{"@type":"ImageObject","url":f"https://fxvsolution.com/img/blogue/{slug}.jpg","width":1200,"height":630},
       "articleSection":cat,"author":head_ld['@graph'][1]['author'],"publisher":{"@id":"https://fxvsolution.com/#gym"}},
      {"@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"Accueil","item":"https://fxvsolution.com/"},
        {"@type":"ListItem","position":2,"name":"Blogue","item":"https://fxvsolution.com/blogue/"},
        {"@type":"ListItem","position":3,"name":h1,"item":url}]},
      {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":strip(q),"acceptedAnswer":{"@type":"Answer","text":strip(a)}} for q,a in qa]}]}
    ld=json.dumps(graph,ensure_ascii=False,indent=1)
    s=tpl
    s=re.sub(r'(<script type="application/ld\+json">\n).*?(\n</script>)',lambda m:m.group(1)+ld+m.group(2),s,count=1,flags=re.S)
    e=lambda x:H.escape(x,quote=True)
    s=re.sub(r'<title>.*?</title>',f'<title>{e(seo_title)}</title>',s,count=1)
    s=re.sub(r'<meta name="description" content=".*?">',f'<meta name="description" content="{e(meta)}">',s,count=1)
    s=re.sub(r'<meta property="og:title" content=".*?">',f'<meta property="og:title" content="{e(seo_title)}">',s,count=1)
    s=re.sub(r'<meta property="og:description" content=".*?">',f'<meta property="og:description" content="{e(meta)}">',s,count=1)
    head,rest=s.split('</head>',1)
    head=head.replace('ozempic-perte-musculaire',slug); s=head+'</head>'+rest
    s=re.sub(r'<p class="crumbs-dark">.*?</p>',f'<p class="crumbs-dark"><a href="/">Accueil</a> / <a href="/blogue/">Blogue</a> / {cat}</p>',s,count=1)
    s=re.sub(r'<h1 class="post__title">.*?</h1>',f'<h1 class="post__title">{e(h1)}</h1>',s,count=1)
    s=re.sub(r'<p class="post__meta">.*?</p>',f'<p class="post__meta">Par Mathieu Savoie, kinésiologue. Publié le {date_fr}. Lecture de {minutes} minutes.</p>',s,count=1)
    s=re.sub(r'<figure class="post__hero">.*?</figure>',f'<figure class="post__hero"><img src="/img/blogue/{slug}.jpg" srcset="/img/blogue/{slug}-800.webp 800w, /img/blogue/{slug}.jpg 1200w" sizes="(min-width: 800px) 46rem, 100vw" alt="{e(alt)}" width="1200" height="630" fetchpriority="high"></figure>',s,count=1,flags=re.S)
    a=s.index('<div class="post__body">')+len('<div class="post__body">'); b=s.index('</div>\n      <aside class="post-cta">')
    s=s[:a]+'\n'+body.strip()+'\n      '+s[b:]
    idx=open(f'{REPO}/blogue/index.html').read()
    cards={}
    for m in re.finditer(r'      <li class="post-card">\n        <a href="/blogue/([^"]+)">.*?</li>\n',idx,re.S): cards.setdefault(m.group(1),m.group(0))
    g0=s.index('<ul class="post-grid">')+len('<ul class="post-grid">\n'); g1=s.index('      </ul>',g0)
    s=s[:g0]+''.join(cards[r] for r in related)+s[g1:]
    open(f'{REPO}/blogue/{slug}.html','w').write(s)
    # index card
    card=f'''      <li class="post-card">
        <a href="/blogue/{slug}">
          <img class="post-card__img" src="/img/blogue/{slug}-800.webp" alt="" width="800" height="450" loading="lazy">
          <span class="post-card__cat">{cat}</span>
          <span class="post-card__title">{e(card_title)}</span>
          <span class="post-card__desc">{e(card_desc)}</span>
          <span class="post-card__meta">{minutes} min de lecture</span>
        </a>
      </li>
'''
    if f'href="/blogue/{slug}"' not in idx:
        p=idx.index(f'<h2 id="{cat_id}"'); p=idx.index('<ul class="post-grid">',p)+len('<ul class="post-grid">\n')
        idx=idx[:p]+card+idx[p:]
        # blogPost schema
        m=re.search(r'"blogPost": \[\n',idx)
        if m:
            ent='    {\n     "@type": "BlogPosting",\n     "headline": '+json.dumps(h1,ensure_ascii=False)+',\n     "url": "'+url+'",\n     "datePublished": "'+date_iso+'"\n    },\n'
            idx=idx[:m.end()]+ent+idx[m.end():]
        open(f'{REPO}/blogue/index.html','w').write(idx)
    sm=open(f'{REPO}/sitemap.xml').read()
    if url not in sm:
        k=sm.index('<url><loc>https://fxvsolution.com/blogue/</loc>'); k=sm.index('\n',k)+1
        sm=sm[:k]+f'  <url><loc>{url}</loc><lastmod>{date_iso}</lastmod></url>\n'+sm[k:]
        sm=re.sub(r'(<loc>https://fxvsolution.com/blogue/</loc><lastmod>)[^<]*',r'\g<1>'+date_iso,sm)
        open(f'{REPO}/sitemap.xml','w').write(sm)
    print('ok',slug,len(qa),'faq')
