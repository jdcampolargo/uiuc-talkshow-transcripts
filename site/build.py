"""Build the standalone static reading site. Usage: python3 site/build.py ../public"""
from pathlib import Path
from html import escape as h
import json, re, shutil, sys, datetime
from guides import GUIDES
from metadata import BASE, head_tags, episode_data, listing, topic_url

site = Path(__file__).resolve().parent
root = site.parent
out = Path(sys.argv[1]).resolve()
assert out != site and out != root
out.mkdir(exist_ok=True, parents=True)
episodes = json.loads((root/'episodes.json').read_text())
media = json.loads((site/'media.json').read_text())
base = BASE
repo = 'https://github.com/jdcampolargo/uiuc-talkshow-transcripts'
for asset in ['site.css','site.js','mast.png','googlee8ab6c11f4dfb59c.html']:
    shutil.copyfile(site/asset,out/asset)
shutil.copytree(site/'photos',out/'photos',dirs_exist_ok=True)
shutil.copyfile(root/'assets/jont-allen.png',out/'photos/jont-allen.png')
(out/'.nojekyll').touch()
# Public IndexNow ownership file, scoped to the archive.
key = (site/'indexnow.txt').read_text().strip()
assert re.fullmatch('[a-f0-9]{32}',key)
(out/(key+'.txt')).write_text(key)

def save(path, title, description, markup, image='mast.png', *, entity):
    hosts = '<div class="credits"><div>A show by <a href="https://www.juandavidcampolargo.com/" target="_blank" rel="noopener noreferrer">Juan David Campolargo</a> &amp; <a href="https://www.aaryamanpatel.com/" target="_blank" rel="noopener noreferrer">Aaryaman Patel</a></div>'
    platforms = '<div class="platforms"><a href="https://podcasts.apple.com/us/podcast/the-uiuc-talkshow/id1611427075" target="_blank" rel="noopener noreferrer">Apple Podcasts</a><a href="https://open.spotify.com/show/3ezoc4xJa4DrGq7N4lhqQn" target="_blank" rel="noopener noreferrer">Spotify</a><a href="https://music.amazon.com/podcasts/73f6ff5a-9bde-423e-974f-76a000535158/the-uiuc-talkshow" target="_blank" rel="noopener noreferrer">Amazon Music</a><a href="https://anchor.fm/s/844a5e3c/podcast/rss" target="_blank" rel="noopener noreferrer">RSS</a></div>'
    credits = hosts + (platforms if path == 'index.html' else '') + '</div>'
    (out/path).write_text(f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
{head_tags(path,title,description,image,entity)}
<link rel="stylesheet" href="site.css"><script defer src="site.js"></script></head>
<body><header><a href="./" aria-label="The UIUC Talkshow · All transcripts"><img width="1400" height="283" src="mast.png" alt="The UIUC Talkshow transcripts · 78 episodes · 2022–2026"></a>
<nav aria-label="The UIUC Talkshow"><a href="https://uiuctalkshow.substack.com/" target="_blank" rel="noopener noreferrer">Substack</a><a href="https://www.youtube.com/@uiuctalkshow" target="_blank" rel="noopener noreferrer">YouTube</a></nav></header>
{credits}
<main>{markup}</main>
<footer><a href="./">All interviews</a><a href="topics.html">Topics</a><a href="guide.txt">Archive guide</a><a href="sitemap.xml">Sitemap</a><a href="{repo}">GitHub</a><a href="{repo}/issues/new?template=correction.md">Suggest a correction</a><a href="#top">Back to top ↑</a></footer></body></html>''')

def prose(text):
    return re.sub(r'\*([^*]+)\*',r'<em>\1</em>',h(text))

def render(text, participants):
    speaker = ''
    lines=[]
    for num,s in enumerate(text.splitlines()):
        s=s.strip()
        if not s: continue
        if s.startswith('## '):
            tag='h2'
            s=prose(s[3:])
        elif re.fullmatch(r'\*\*[^*]+:\*\*',s):
            tag='h3'
            label = s[2:-3]
            candidates = [name for name in participants
                          if name.upper() == label or name.upper().endswith(' '+label)]
            speaker = candidates[0] if len(candidates) == 1 else label
            s=h(label)
        else:
            tag='p'
            s=prose(s)
        if tag=='p':
            s+=f'<a class="permalink" href="#line-{num}" aria-label="Link to paragraph" tabindex="-1"></a>'
        attribution = f' data-speaker="{h(speaker)}"' if tag == 'p' and speaker else ''
        lines.append(f'<{tag} id="line-{num}"{attribution}>{s}</{tag}>')
    return '\n'.join(lines)

def photo(m, name, lazy=True):
    return ''.join(f'<img src="{p}" alt="{h(name)} on The UIUC Talkshow" loading="{"lazy" if lazy else "eager"}">' for p in m['images'])

def search(placeholder):
    return f'''<label><svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="10" cy="10" r="7"/><path d="M15 15L22 22"/></svg>
    <input type="search" aria-label="{placeholder}" placeholder="{placeholder}" autocomplete="off"></label>'''

blurbs={0:'How we met and why we started the show',12:'Our first few months behind the microphones',41:"Inside Buckminster Fuller’s geodesic dome",43.5:'After Hours · Curiosity, failure and faith',46:'Nuclear physics, explosives and Crocs',47:'Leading Illinois football and learning from failure',48:'The stories behind KAMS and Red Lion',49:'AI, love and artful rebellion',50:'Writing a new chapter for Latinos in America',51:'A decade researching Ronald Reagan',52:'Diplomacy, empathy and negotiation',54:'Building a rocket factory in the Midwest',55:'Bankruptcy and the student debt crisis',56:'Curiosity, aliens and astronomy',57:'What archaeology tells us about our future',59:'Should you live for yourself or help others?',61:'The Berlin Wall and making distance disappear',65:'Failure, nihilism and people who change your life',68:'Richard Feynman, Caltech at 16 and pure mathematics',69:'Gravity, black holes and professional soccer',71:'What young people have to believe in',72:'The cost of spending your life playing music',73:'Woodrow Wilson, love letters and World War I',74:'Liquid rockets, Nietzsche and the adventure of life',75:'Wonder, diving and living without a plan',76:'The final episode, hosted by Biren Patel'}
def url(e):return 'episode-'+e['number']+'.html'

cards=[]
index={}
topics=sorted({t for e in episodes for t in e['topics']})
assert set(topics)==set(GUIDES)
records = {}
def topic_links(labels):
    return ' · '.join(f'<a href="{topic_url(t)}">{h(t)}</a>' for t in labels)

def page_title(e):
    n=e['number']
    if n in ('0','12','76'):
        return {'0':'How the show started','12':'Mid-season update','76':'The final interview'}[n]+' transcript (#'+n+')'
    return ' & '.join(e['participants'])+' transcript (#'+n+')'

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
<div class="photo">{photo(m,name,j<72)}</div>
<div class="meta"><span>#{n}</span><span>{duration}</span></div>
<h2>{h(name)}</h2><p>{h(description)}</p><small></small></a>''')
    records[n]=dict(name=name, description=description, body=body, card=cards[-1], episode=e)
    yt=e['youtube']
    player=f'''<div class="player" data-id="{yt.split('=')[-1] if yt else ''}"><div class="photo">{'<img src="photos/jont-allen.png" alt="Jont Allen and Juan David Campolargo">' if n=='3' else photo(m,name,False)}</div>
<button aria-label="Play episode {n}"><svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M6 3L21 12 6 21Z"/></svg></button></div>'''
    audio=f'<audio controls preload="none" src="{h(m["audio"])}"></audio>'
    links=[('YouTube',yt),('Spotify',e['spotify']),('Apple Podcasts',e['apple_podcasts']),('Substack essay',m['substack'])]
    external=''.join(f'<a href="{h(u)}" target="_blank" rel="noopener">{text} ↗</a>' for text,u in links if u)
    chapters=''.join(f'''<a href="{h(c['url'])}" data-time="{c['seconds']}"><time>{c['start'].removeprefix('0:')}</time><span>{h(c['title'])}</span></a>''' for c in e['chapters'])
    neighbors=''.join(f'<a href="{url(episodes[k])}">{arrow} #{episodes[k]["number"]}</a>' for k,arrow in [(j-1,'←'),(j+1,'→')] if 0<=k<len(episodes))
    page=f'''<div class="reader"><aside>
<div class="back"><a href="./">← All interviews</a>{neighbors}</div>
<h1>{h(name)}</h1>
<div class="sub">{h(description)}</div><p class="date">Ep. {n} &nbsp; · &nbsp; <time datetime="{e['published']}">{date}</time> &nbsp; · &nbsp; {duration}</p>
{player}
<div class="links">{external}</div>
{'<details><summary>Listen to audio</summary>'+audio+'</details>' if yt else audio}
<details><summary>About this conversation</summary><p>{prose(summary)}</p></details>
<div class="related">More interviews on {topic_links(e['topics'])}</div>
<details class="chapters" open><summary>Chapters</summary>{chapters}</details>
</aside><section id="transcript" aria-label="Transcript">
<div class="find"><div class="bar">{search('Search in this episode')}<output aria-live="polite"></output><button hidden aria-label="Previous match">↑</button><button hidden aria-label="Next match">↓</button></div></div>
<h2 class="transcript-label">Transcript <a href="#transcript" aria-label="Link to transcript">#</a></h2>
<article>{render(body,e['participants'])}</article>
<p class="note">Edited for readability. Both hosts share the label THE UIUC TALKSHOW. Check the recording before quoting. <a href="{repo}/blob/main/{e['transcript']}">View Markdown ↗</a></p>
</section></div>'''
    ending='' if description.endswith(('.','?','!')) else '.'
    desc=f"{name} — {description}{ending} Read the full transcript and {'watch or listen' if yt else 'listen'} to episode #{n}."
    if n in ('0','12','76'):
        desc=f"Juan David Campolargo and Aaryaman Patel on The UIUC Talkshow. {description}. Read the full transcript of episode #{n}."
    save(url(e),page_title(e),desc,page,m['images'][0],entity=episode_data(e,m,summary))
opts=''.join(f'<option>{h(t)}</option>' for t in topics)
home_desc='Search all 78 transcripts of The UIUC Talkshow, recorded with students, professors and guests at the University of Illinois Urbana-Champaign and beyond.'
save('index.html','All 78 interviews and podcast transcripts',home_desc,f'''
<div class="directory"><h1>All 78 interviews and transcripts</h1><a href="topics.html">Browse by topic →</a></div>
<div class="bar filters">{search('Search guests, topics, or transcripts')}
<select aria-label="Topic"><option value="">All topics</option>{opts}</select>
<select aria-label="Sort"><option>Newest first</option><option>Oldest first</option><option>Guest A–Z</option></select></div>
<div class="result" hidden><output aria-live="polite"></output><button>Reset</button></div>
<div class="grid">{''.join(reversed(cards))}</div>
<section class="about"><h2>What is The UIUC Talkshow?</h2>
<p>Juan David Campolargo and Aaryaman Patel started the show as students at the University of Illinois Urbana-Champaign. From 2022 to 2026 they spoke with students, researchers, artists, coaches and people they met on campus. The archive runs from <a href="episode-0.html">their first conversation</a> to <a href="episode-76.html">the day Biren Patel interviewed them</a>, including an <a href="episode-43.5.html">audio-only conversation with Jolim Chiu</a>.</p>
<h2>How do I cite an interview?</h2>
<p>Include the speaker, episode number, show name and time in the recording. Use the paragraph link in the transcript to share the passage. The text was edited for readability and both hosts generally share a label. Check the recording for the exact words and speaker. <a href="{repo}/blob/main/CONTRIBUTING.md">Editorial notes and corrections ↗</a></p>
<h2>Explore the interviews by topic</h2><p>{topic_links(topics)}</p></section>''',entity=listing([(e['title'],url(e)) for e in reversed(episodes)]))
(out/'search.json').write_text(json.dumps(index,ensure_ascii=False,separators=(',',':')))

# Direct links lead to a paragraph in the edited transcript, never an estimated time.
directory=[]
guide=['# The UIUC Talkshow', '', home_desc, '',
       'Hosts: Juan David Campolargo and Aaryaman Patel. Dates are podcast publication dates.',
       'Both hosts generally share the same speaker label. Verify quotes against the recordings.',
       'Cite the guest, episode number, recording time and link to the passage.',
       '', '## Topic guides', '']
for topic in topics:
    n,phrase,question,answer=GUIDES[topic]
    rec=records[n]
    assert topic in rec['episode']['topics']
    matches=[i for i,line in enumerate(rec['body'].splitlines()) if phrase in line]
    assert len(matches)==1,(topic,phrase,matches)
    link=url(rec['episode'])+'#line-'+str(matches[0])
    group=[e for e in reversed(episodes) if topic in e['topics']]
    feature=f'''<section class="feature"><h2>{h(question)}</h2><p>{h(answer)}</p>
<a href="{link}">Read the passage in episode #{n} →</a></section>'''
    page=f'''<div class="topic"><div class="back"><a href="./">All interviews</a> / <a href="topics.html">Topics</a></div>
<h1>{h(topic)}</h1>{feature}<h2>{len(group)} interviews</h2></div>
<div class="grid">{''.join(records[e['number']]['card'] for e in group)}</div>'''
    save(topic_url(topic),topic+' interviews and transcripts',
         f'{question} Explore {len(group)} interviews on {topic.lower()} with transcripts, audio and chapters.',
         page, media[n]['images'][0],entity=listing([(e['title'],url(e)) for e in group]))
    directory.append(f'''<a href="{topic_url(topic)}"><h2>{h(topic)} <small>{len(group)} interviews</small></h2>
<p>{h(question)}</p></a>''')
    guide.append(f'- [{topic}]({base+topic_url(topic)})')
save('topics.html','Interview topics and questions',
     'Explore 11 subjects from campus life to astronomy. Follow each question to the original interview, recording and transcript.',
     '<div class="topic"><div class="back"><a href="./">← All interviews</a></div><h1>Interviews by topic</h1></div>'
     +'<div class="topics">'+''.join(directory)+'</div>',entity=listing([(t,topic_url(t)) for t in topics]))
guide.extend(['','## Interviews',''])
for e in reversed(episodes):
    n=e['number']
    guide.append(f"- [#{n} · {records[n]['name']} — {records[n]['description']}]({base+url(e)}) ({e['published']})")
guide.extend(['','## Sources','',f'- [Episode metadata]({repo}/blob/main/episodes.json)',
              f'- [Editorial method]({repo}/blob/main/CONTRIBUTING.md)',''])
(out/'guide.txt').write_text('\n'.join(guide))
paths=['','topics.html']+[topic_url(t) for t in topics]+[url(e) for e in episodes]
(out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    +''.join(f'  <url><loc>{base}{path}</loc></url>\n' for path in paths)+'</urlset>\n')
