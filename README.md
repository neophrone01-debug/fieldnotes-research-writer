# Fieldnotes Research Writer

A browser-based workspace for outlining a research paper or literature review from notes about multiple sources. Add papers, findings, and your own results to build a cited first draft.

## Run locally

The local API requires Python 3.9 or later and no additional packages:

```powershell
python server.py
```

Open <http://127.0.0.1:8000>. Draft generation uses the local API when it is available and falls back to the browser draft builder when it is not.

## Publish with GitHub Pages

The included GitHub Actions workflow deploys the site when you push to `main`. In the repository's **Settings → Pages**, set the publishing source to **GitHub Actions**. After the workflow completes, GitHub will show the published site URL in the Pages settings and workflow run.

GitHub Pages serves the static site; it does not host `server.py`. The browser fallback keeps the draft workflow available on the published site. The API source is included for local use.

## API

- `GET /api/health`
- `POST /api/draft`

See [RUNNING-RESEARCH-WRITER.txt](RUNNING-RESEARCH-WRITER.txt) for an example request.

## Research note

Drafts use the source details and summaries entered by the writer. The app does not retrieve full papers or verify citations. Review claims and references against original publications.
