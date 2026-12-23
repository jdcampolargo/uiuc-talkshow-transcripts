"""Check the static archive before publishing. Run python3 site/check.py ../public."""
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET
from metadata import BASE, VIDEOS, topic_url
from guides import GUIDES

root = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1])
episodes = {'episode-'+e['number']+'.html': e for e in json.loads((root/'episodes.json').read_text())}
paths = {'index.html', 'topics.html', *episodes, *map(topic_url, GUIDES)}
verification = 'googlee8ab6c11f4dfb59c.html'
assert (out/verification).read_text().strip() == 'google-site-verification: '+verification
assert paths | {verification} == {p.name for p in out.glob('*.html')}
urls = [loc.text for loc in ET.parse(out/'sitemap.xml').findall('.//{*}loc')]
assert len(urls) == len(set(urls)) == len(paths)
titles, descriptions = set(), set()
video_count = 0

for path in sorted(paths):
    html = (out/path).read_text()
    url = BASE + (path if path != 'index.html' else '')
    assert url in urls and f'<link rel="canonical" href="{url}">' in html, path
    assert html.count('<h1>') == 1 and 'noindex' not in html.lower(), path
    titles.add(re.search('<title>(.+?)</title>', html)[1])
    descriptions.add(re.search('<meta name="description" content="([^"]+)">', html)[1])
    data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html)[1])
    page = data['@graph'][-1]
    assert page['url'] == url and (out/page['image'].removeprefix(BASE)).is_file(), path
    entity = page['mainEntity']
    if path in episodes:
        e = episodes[path]
        assert entity['@type'] == 'PodcastEpisode' and entity['datePublished'] == e['published'], path
        assert entity['audio']['contentUrl'] in html.split('<body>')[1], path
        assert ('video' in entity) == bool(e['youtube']), path
        if e['youtube']:
            video = entity['video']
            info = VIDEOS[e['youtube'].split('=')[-1]]
            assert video['url'] == e['youtube'] and video['uploadDate'] == info['date'], path
            assert video['duration'] == f"PT{info['seconds']}S", path
            video_count += 1
        article = html.split('<article>')[1].split('</article>')[0]
        for line in re.findall('<p id="(line-[0-9]+)"', article):
            assert f'href="#{line}"' in article, (path,line)
    else:
        assert entity['@type'] == 'ItemList'
        for item in entity['itemListElement']:
            assert item['url'] in urls and f'href="{item["url"].removeprefix(BASE)}"' in html, path
        if path.startswith('topic-'):
            target, line = re.search('href="(episode-[0-9.]+.html)#(line-[0-9]+)"',html).groups()
            assert f'<p id="{line}" data-speaker="' in (out/target).read_text(), path

assert len(titles) == len(descriptions) == len(paths)
print(f'{len(paths)} unique pages, {len(episodes)} interviews, {video_count} videos, {len(GUIDES)} cited passages')
