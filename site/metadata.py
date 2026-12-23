"""Shared identifiers and schema.org descriptions for the transcript archive."""
import json
import re
from html import escape as h
from pathlib import Path

BASE = 'https://jdcampolargo.github.io/uiuc-talkshow-transcripts/'
SHOW = 'The UIUC Talkshow'
RSS = 'https://anchor.fm/s/844a5e3c/podcast/rss'
VIDEOS = json.loads(Path(__file__).with_name('videos.json').read_text())
HOSTS = [
    {'@type': 'Person', 'name': name, 'url': url, '@id': url+'#person'}
    for name, url in [
        ('Juan David Campolargo','https://www.juandavidcampolargo.com/'),
        ('Aaryaman Patel','https://www.aaryamanpatel.com/')]]
SERIES = {'@type':'PodcastSeries','@id':BASE+'#show','name':SHOW,
          'url':'https://uiuctalkshow.substack.com/', 'creator':HOSTS,
          'webFeed':RSS,'inLanguage':'en','sameAs':[
          'https://www.youtube.com/@uiuctalkshow',
          'https://podcasts.apple.com/us/podcast/the-uiuc-talkshow/id1611427075',
          'https://open.spotify.com/show/3ezoc4xJa4DrGq7N4lhqQn']}
SITE = {'@type':'WebSite','@id':BASE+'#site','name':SHOW+' Transcripts',
        'url':BASE,'inLanguage':'en','about':{'@id':SERIES['@id']}}

def topic_url(t):
    return 'topic-'+re.sub('[^a-z0-9]+','-',t.lower())+'.html'

def listing(entries):
    return {'@type':'ItemList','numberOfItems':len(entries),
            'itemListElement':[{'@type':'ListItem','position':i,'name':name,'url':BASE+url}
                               for i,(name,url) in enumerate(entries,1)]}

def episode_data(e,m,summary):
    n=e['number']
    url=BASE+'episode-'+n+'.html'
    photo=BASE+m['images'][0]
    duration='PT'+str(e['duration_seconds'])+'S'
    episode={'@type':'PodcastEpisode','@id':url+'#episode','url':url,
             'name':e['title'],'episodeNumber':n,'inLanguage':'en',
             'datePublished':e['published'],'duration':duration,
             'partOfSeries':{'@id':SERIES['@id']},'isAccessibleForFree':True,
             'description':summary.replace('*',''),'image':photo,'keywords':e['topics'],
             'sameAs':[e['apple_podcasts'],e['spotify']],
             'mainEntityOfPage':{'@id':url+'#page'},
             'audio':{'@type':'AudioObject','contentUrl':m['audio'],'name':e['title'],
                      'duration':duration,'inLanguage':'en','encodingFormat':'audio/mpeg'}}
    episode['contributor']=[next((host for host in HOSTS if host['name']==name),
                                 {'@type':'Person','name':name}) for name in e['participants']]
    if e['youtube']:
        video=e['youtube'].split('=')[-1]
        info=VIDEOS[video]
        episode['video']={'@type':'VideoObject','@id':url+'#video','name':e['title'],
                          'url':e['youtube'],'description':episode['description'],
                          'thumbnailUrl':'https://i.ytimg.com/vi/'+video+'/hqdefault.jpg',
                          'uploadDate':info['date'],'duration':f"PT{info['seconds']}S",
                          'embedUrl':'https://www.youtube-nocookie.com/embed/'+video,
                          'inLanguage':'en','isAccessibleForFree':True}
    return episode

def head_tags(path,title,desc,image,entity):
    url=BASE+('' if path=='index.html' else path)
    is_episode=entity['@type']=='PodcastEpisode'
    page={'@type':'WebPage' if is_episode else 'CollectionPage',
          '@id':url+'#page','name':title,'url':url,'description':desc,
          'isPartOf':{'@id':SITE['@id']},'inLanguage':'en','isAccessibleForFree':True,
          'mainEntity':entity,'image':BASE+image}
    if is_episode:
        page['hasPart']={'@type':'WebPageElement','@id':url+'#transcript',
                         'name':title,'url':url+'#transcript','cssSelector':'#transcript'}
    if url!=BASE:
        crumbs=[('All interviews',BASE)]
        if path.startswith('topic-'):
            crumbs.append(('Topics',BASE+'topics.html'))
        crumbs.append((title,url))
        page['breadcrumb']={'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':i,'name':label,'item':link}
            for i,(label,link) in enumerate(crumbs,1)]}
    data=json.dumps({'@context':'https://schema.org','@graph':[SITE,SERIES,page]},
                    ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    label=h(title+' | '+SHOW)
    return f'''<title>{label}</title>
<meta name="description" content="{h(desc)}">
<meta name="robots" content="max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/rss+xml" title="{SHOW}" href="{RSS}">
<meta property="og:type" content="{'article' if is_episode else 'website'}">
<meta property="og:site_name" content="{SHOW}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{label}">
<meta property="og:description" content="{h(desc)}">
<meta property="og:image" content="{BASE+image}">
<meta property="og:image:alt" content="{label}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{label}">
<meta name="twitter:description" content="{h(desc)}">
<meta name="twitter:image" content="{BASE+image}">
<script type="application/ld+json">{data}</script>'''
