# The interview site

[Open the archive](https://jdcampolargo.github.io/uiuc-talkshow-transcripts/). The site is static. All transcript text is present in the HTML even when JavaScript is off. The search index loads when a reader starts searching. The YouTube player loads on demand.

## Preview changes

From the repository root, build into a separate directory with Python 3.10 or later.

```sh
python3 site/build.py ../talkshow-preview
python3 -m http.server --directory ../talkshow-preview 8080
```

Open [localhost:8080](http://localhost:8080). Check the interview grid, a multi-guest page, the podcast-only episode, and any search queries that should match your edits.

## Sources

The builder reads the Markdown transcripts from `episodes/` and metadata from `episodes.json`. `media.json` connects each episode number to the [podcast feed](https://anchor.fm/s/844a5e3c/podcast/rss) audio, Apple Podcasts, selected related Substack essays and local images. Most photos are guest portraits from the show's archive. Returning guests can share a portrait. The two early host episodes use the original YouTube thumbnails. The final episode uses a photo of the hosts together.

## Publication

GitHub Pages serves the root of the `gh-pages` branch. Maintainers can check out that branch as a separate worktree and build into it. Review the generated changes and remove any obsolete files before committing the published pages. Updating Markdown on `main` alone does not refresh the live site.
