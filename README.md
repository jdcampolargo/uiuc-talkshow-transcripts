![The UIUC Talkshow transcript archive. Each bar shows the duration of one episode from 2022 to 2026.](assets/archive.png)

**[Search, watch & read](https://jdcampolargo.github.io/uiuc-talkshow-transcripts/)**  ·  **[Episode list](episodes/README.md)**  ·  **[Browse 11 topics](index/topics.md)**  ·  **[Overrated or Underrated?](index/overrated.md)**  ·  **[Download the ZIP](https://github.com/jdcampolargo/uiuc-talkshow-transcripts/archive/refs/heads/main.zip)**

[Apple Podcasts](https://podcasts.apple.com/us/podcast/the-uiuc-talkshow/id1611427075) · [Spotify](https://open.spotify.com/show/3ezoc4xJa4DrGq7N4lhqQn) · [Amazon Music](https://music.amazon.com/podcasts/73f6ff5a-9bde-423e-974f-76a000535158/the-uiuc-talkshow) · [YouTube](https://www.youtube.com/playlist?list=PL1H9UJqXvJXr3qlx9c89Rv76c6IpnwGeC) · [Substack](https://uiuctalkshow.substack.com/) · [RSS](https://anchor.fm/s/844a5e3c/podcast/rss)

We met in a residence hall at the University of Illinois Urbana-Champaign. We went to dinner and spent two or three hours talking about life, physics, and what we wanted to do. We figured there had to be other people on campus we'd love talking to for that long.

One of them [drove the late-night Silver bus](episodes/008.md). Another [won the Nobel Prize in Physics](episodes/033.md).

In [episode zero](episodes/000.md), we said we were optimizing for “interesting ideas and interesting stories per minute.” By the [last episode](episodes/076.md), Aaryaman's dad was asking the questions and we were the guests.

Here are all 126 hours and 33 minutes of The UIUC Talkshow in text. Each bar above is one episode. **Find something interesting and do something with it.** We'd love to [see what you make](https://github.com/jdcampolargo/uiuc-talkshow-transcripts/issues/new?template=project.md).

— <a href="https://www.juandavidcampolargo.com/" target="_blank" rel="noopener noreferrer">Juan David Campolargo</a> &amp; <a href="https://www.aaryamanpatel.com/" target="_blank" rel="noopener noreferrer">Aaryaman Patel</a>

## Start with a question

Click a name to read the transcript or a time to jump into the recording.

Question | Conversation | Watch
:--|:--|:--
What does a black hole sound like? | [Carla Scaletti & Kurt Hebel](episodes/045.md) | [22:07](https://www.youtube.com/watch?v=vYH903J0dbI&t=1327s)
How do you photograph one? | [Charles Gammie](episodes/042.md) | [1:28:35](https://www.youtube.com/watch?v=Roy_vx2J0hA&t=5315s)
How do you find a hard problem worth working on? | [Jont Allen](episodes/003.md) | [00:16](https://www.youtube.com/watch?v=7u7vIZMoXXo&t=16s)
Can you see a single photon? | [Paul Kwiat](episodes/020.md) | [37:26](https://www.youtube.com/watch?v=vJboh3aUhzc&t=2246s)
How would you know if you were the one who was wrong? | [Daniel Simons](episodes/066.md) | [25:34](https://www.youtube.com/watch?v=-3OD-jGz444&t=1534s)
What happens if you knock on a professor's door? | [Stephen Wolfram](episodes/029.md) | [24:15](https://www.youtube.com/watch?v=cShewypo7PY&t=1455s)
Which failures are you grateful for? | [Bret Bielema](episodes/047.md) | [19:29](https://www.youtube.com/watch?v=6jyllDV0pH4&t=1169s)
What would we tell a freshman now? | [Biren Patel interviews us](episodes/076.md) | [41:59](https://www.youtube.com/watch?v=dEJ6dSXyaos&t=2519s)

## Make something we haven't thought of

- **Make a walking tour.** Start on the [Silver bus](episodes/008.md), get off at the [Quad](episodes/009.md), and end at [Krannert Center](episodes/070.md). Put a short story from each stop on a map.
- **Build a class you wish existed.** Pick one question and put three guests on the syllabus. For a class on curiosity, try [a bee researcher](episodes/031.md), [a mathematician](episodes/068.md), and [a jazz musician](episodes/072.md).
- **Make a party game.** Play [Overrated or Underrated](index/overrated.md). Pause before the answer. See who can predict what a Nobel laureate or a football coach will say.
- **Find a disagreement.** Ask a model what college is for. Make it find two guests who would give different answers, quote their words, and link to the evidence. Then read the paragraphs around each quote.
- **Start your own show.** Find the question we forgot to ask. Invite someone on your campus to answer it.

[Share a project, a strange connection, or your favorite passage →](https://github.com/jdcampolargo/uiuc-talkshow-transcripts/issues/new?template=project.md)

## Search the conversations

[Download and unzip the archive](https://github.com/jdcampolargo/uiuc-talkshow-transcripts/archive/refs/heads/main.zip) or clone it. Run these examples from the archive folder with Python 3. No packages, account, or API key needed.

```sh
git clone https://github.com/jdcampolargo/uiuc-talkshow-transcripts.git
cd uiuc-talkshow-transcripts
python3 search.py "curiosity"
python3 search.py "Ramanujan" --list
python3 search.py "black hole" --chapters
python3 search.py --random
```

Phrase searches show a snippet and a link to the matching line. Use `--chapters` for playback links or `--random` to pick a chapter from anywhere in the show.

## Inside the archive

- [`episodes/`](episodes/README.md) has one Markdown file per episode, from #0 through #76, including [#43.5, After Hours with Jolim Chiu](episodes/043.5.md). Each starts with a summary, links, and chapters. The conversation follows the first horizontal rule.
- [`episodes.json`](episodes.json) is a list of 78 records in episode order. Each has a string `number`, `title`, featured `participants`, `published` date, `duration_seconds`, `topics`, `transcript` path, transcription source, YouTube, Spotify and Apple Podcasts links, and `chapters`. Each chapter has a title, start time, seconds, and URL. The audio-only episode has a null `youtube` value and its chapter URLs open the episode.
- [`index/`](index/topics.md) includes the topic guide, [75 chapters of Overrated or Underrated](index/overrated.md), and [passages you can help us transcribe](index/unclear.md).

For example, here's how to find chapters about honeybees in the catalog.

```python
import json
from pathlib import Path

episodes = json.loads(Path("episodes.json").read_text(encoding="utf-8"))
for episode in episodes:
    for chapter in episode["chapters"]:
        if "honeybee" in chapter["title"].lower():
            print(episode["number"], chapter["title"], chapter["url"])
```

These transcripts were edited for readability. The two hosts generally share the label **THE UIUC TALKSHOW**. Please check the recording before quoting someone, credit the guest and the show, and link to the original episode. [How we made the transcripts and how to correct them](CONTRIBUTING.md).
