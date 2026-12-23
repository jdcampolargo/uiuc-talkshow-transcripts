"""Build the standalone static reading site. Usage: python3 site/build.py ../public"""
from pathlib import Path
from html import escape as h
import json, re, shutil, sys, datetime

site = Path(__file__).resolve().parent
root = site.parent
out = Path(sys.argv[1]).resolve()
assert out != site and out != root
out.mkdir(exist_ok=True, parents=True)
episodes = json.loads((root/'episodes.json').read_text())
media = json.loads((site/'media.json').read_text())
base = 'https://jdcampolargo.github.io/uiuc-talkshow-transcripts/'
repo = 'https://github.com/jdcampolargo/uiuc-talkshow-transcripts'
for asset in ['site.css','site.js','mast.png']:
    shutil.copyfile(site/asset,out/asset)
shutil.copytree(site/'photos',out/'photos',dirs_exist_ok=True)
shutil.copyfile(root/'assets/jont-allen.png',out/'photos/jont-allen.png')
(out/'.nojekyll').touch()

def save(path, title, description, markup, image='mast.png'):
    hosts = '<div class="credits"><div>A show by <a href="https://www.juandavidcampolargo.com/" target="_blank" rel="noopener noreferrer">Juan David Campolargo</a> &amp; <a href="https://www.aaryamanpatel.com/" target="_blank" rel="noopener noreferrer">Aaryaman Patel</a></div>'
    platforms = '<div class="platforms"><a href="https://podcasts.apple.com/us/podcast/the-uiuc-talkshow/id1611427075" target="_blank" rel="noopener noreferrer">Apple Podcasts</a><a href="https://open.spotify.com/show/3ezoc4xJa4DrGq7N4lhqQn" target="_blank" rel="noopener noreferrer">Spotify</a><a href="https://music.amazon.com/podcasts/73f6ff5a-9bde-423e-974f-76a000535158/the-uiuc-talkshow" target="_blank" rel="noopener noreferrer">Amazon Music</a><a href="https://anchor.fm/s/844a5e3c/podcast/rss" target="_blank" rel="noopener noreferrer">RSS</a></div>'
    credits = hosts + (platforms if path == 'index.html' else '') + '</div>'
    (out/path).write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{h(title)} · The UIUC Talkshow</title>
<meta name="description" content="{h(description)}">
<meta property="og:title" content="{h(title)} · The UIUC Talkshow">
<meta property="og:description" content="{h(description)}">
<meta property="og:image" content="{base}{image}">
<link rel="canonical" href="{base}{'' if path=='index.html' else path}">
<link rel="stylesheet" href="site.css"><script defer src="site.js"></script></head>
<body><header><a href="./" aria-label="The UIUC Talkshow · All transcripts"><img width="1400" height="283" src="mast.png" alt="The UIUC Talkshow transcripts · 78 episodes · 2022–2026"></a>
<nav aria-label="The UIUC Talkshow"><a href="https://uiuctalkshow.substack.com/" target="_blank" rel="noopener noreferrer">Substack</a><a href="https://www.youtube.com/@uiuctalkshow" target="_blank" rel="noopener noreferrer">YouTube</a></nav></header>
{credits}
<main>{markup}</main>
<footer><a href="./">All interviews</a><a href="{repo}">GitHub</a><a href="{repo}/issues/new?template=correction.md">Suggest a correction</a><a href="#top">Back to top ↑</a></footer></body></html>''')

def prose(text):
    return re.sub(r'\*([^*]+)\*',r'<em>\1</em>',h(text))

def render(text):
    lines=[]
    for num,s in enumerate(text.splitlines()):
        s=s.strip()
        if not s: continue
        if s.startswith('## '):
            tag='h2'
            s=prose(s[3:])
        elif re.fullmatch(r'\*\*[^*]+:\*\*',s):
            tag='h3'
            s=h(s[2:-3])
        else:
            tag='p'
            s=prose(s)
        lines.append(f'<{tag} id="line-{num}">{s}</{tag}>')
    return '\n'.join(lines)

def photo(m, lazy=True):
    return ''.join(f'<img src="{p}" alt="" loading="{"lazy" if lazy else "eager"}">' for p in m['images'])

def search(placeholder):
    return f'''<label><svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="M15 15L22 22"/></svg>
    <input type="search" aria-label="{placeholder}" placeholder="{placeholder}" autocomplete="off"></label>'''

blurbs={0:'How we met and why we started the show',12:'Our first few months behind the microphones',41:"Inside Buckminster Fuller’s geodesic dome",43.5:'After Hours · Curiosity, failure and faith',46:'Nuclear physics, explosives and Crocs',47:'Leading Illinois football and learning from failure',48:'The stories behind KAMS and Red Lion',49:'AI, love and artful rebellion',50:'Writing a new chapter for Latinos in America',51:'A decade researching Ronald Reagan',52:'Diplomacy, empathy and negotiation',54:'Building a rocket factory in the Midwest',55:'Bankruptcy and the student debt crisis',56:'Curiosity, aliens and astronomy',57:'What archaeology tells us about our future',59:'Should you live for yourself or help others?',61:'The Berlin Wall and making distance disappear',65:'Failure, nihilism and people who change your life',68:'Richard Feynman, Caltech at 16 and pure mathematics',69:'Gravity, black holes and professional soccer',71:'What young people have to believe in',72:'The cost of spending your life playing music',73:'Woodrow Wilson, love letters and World War I',74:'Liquid rockets, Nietzsche and the adventure of life',75:'Wonder, diving and living without a plan',76:'The final episode, hosted by Biren Patel'}
def url(e):return 'episode-'+e['number']+'.html'

cards=[]
index={}
topics=sorted({t for e in episodes for t in e['topics']})
for j,e in enumerate(episodes):
    n=e['number']
    m=media[n]
    assert m['images'] and all((site/p).exists() for p in m['images'])
    head,body,_=(root/e['transcript']).read_text().split('\n---\n')
    summary=next(s for s in head.split('\n\n') if len(s)>100 and not s.startswith(('*','#','[','-')))
    name='Juan David & Aaryaman' if n in ('0','12','76') else ' & '.join(e['participants'])
    description=blurbs.get(float(n),e['title'].split(': ',1)[-1])
    duration=e['duration'].removeprefix('00:').lstrip('0') if not e['duration'].startswith('00:0') else e['duration'][3:]
    date=datetime.date.fromisoformat(e['published']).strftime('%b %d, %Y').replace(' 0',' ')
    index[n]=re.sub(r'\s+',' ',body.replace('*','')).lower()
    fields=' '.join([name,*e['participants'],e['title'],description,*e['topics'],*[c['title'] for c in e['chapters']]])
    cards.append(f'''<a class="episode" href="{url(e)}" data-num="{n}" data-name="{h(name)}" data-meta="{h(fields.lower())}" data-tags="{h('|'.join(e['topics']))}">
<div class="photo">{photo(m,j<72)}</div>
<div class="meta"><span>#{n}</span><span>{duration}</span></div>
<h2>{h(name)}</h2><p>{h(description)}</p><small></small></a>''')
    yt=e['youtube']
    player=f'''<div class="player" data-id="{yt.split('=')[-1] if yt else ''}"><div class="photo">{'<img src="photos/jont-allen.png" alt="">' if n=='3' else photo(m,False)}</div>
<button aria-label="Play episode {n}"><svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M6 3L21 12 6 21Z"/></svg></button></div>'''
    audio=f'<audio controls preload="none" src="{h(m["audio"])}"></audio>'
    links=[('YouTube',yt),('Spotify',e['spotify']),('Apple Podcasts',e['apple_podcasts']),('Substack essay',m['substack'])]
    external=''.join(f'<a href="{h(u)}" target="_blank" rel="noopener">{text} ↗</a>' for text,u in links if u)
    chapters=''.join(f'''<a href="{h(c['url'])}" data-time="{c['seconds']}"><time>{c['start'].removeprefix('0:')}</time><span>{h(c['title'])}</span></a>''' for c in e['chapters'])
    neighbors=''.join(f'<a href="{url(episodes[k])}">{arrow} #{episodes[k]["number"]}</a>' for k,arrow in [(j-1,'←'),(j+1,'→')] if 0<=k<len(episodes))
    page=f'''<div class="reader"><aside>
<div class="back"><a href="./">← All interviews</a>{neighbors}</div>
<h1>{h(name)}</h1>
<div class="sub">{h(description)}</div><p class="date">Ep. {n} &nbsp; · &nbsp; {date} &nbsp; · &nbsp; {duration}</p>
{player}
<div class="links">{external}</div>
{'<details><summary>Listen to audio</summary>'+audio+'</details>' if yt else audio}
<details><summary>About this conversation</summary><p>{prose(summary)}</p></details>
<details class="chapters" open><summary>Chapters</summary>{chapters}</details>
</aside><section id="transcript" aria-label="Transcript">
<div class="find"><div class="bar">{search('Search in this episode')}<output aria-live="polite"></output><button hidden aria-label="Previous match">↑</button><button hidden aria-label="Next match">↓</button></div></div>
<article>{render(body)}</article>
<p class="note">Edited for readability. Both hosts share the label THE UIUC TALKSHOW. Check the recording before quoting. <a href="{repo}/blob/main/{e['transcript']}">View Markdown ↗</a></p>
</section></div>'''
    save(url(e),name+' · Episode '+n,description,page,m['images'][0])
opts=''.join(f'<option>{h(t)}</option>' for t in topics)
save('index.html','Interviews & transcripts','Explore all 78 episodes. Search the transcripts, watch video, listen to audio and jump to chapters.',f'''
<h1 class="sr">All 78 interviews and transcripts</h1>
<div class="bar filters">{search('Search guests, topics, or transcripts')}
<select aria-label="Topic"><option value="">All topics</option>{opts}</select>
<select aria-label="Sort"><option>Newest first</option><option>Oldest first</option><option>Guest A–Z</option></select></div>
<div class="result" hidden><output aria-live="polite"></output><button>Reset</button></div>
<div class="grid">{''.join(reversed(cards))}</div>''')
(out/'search.json').write_text(json.dumps(index,ensure_ascii=False,separators=(',',':')))
(out/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+base+path+'</loc></url>' for path in ['']+[url(e) for e in episodes])+'</urlset>')
