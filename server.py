"""Local API server for the Fieldnotes Research Writer (Python 3.9+, stdlib only)."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parent


def cite(paper):
    author = str(paper.get("authors", "")).strip() or "Author"
    year = str(paper.get("year", "")).strip()
    surname = author.split(",", 1)[0].strip() if "," in author else re.split(r"\s|&", author)[0].rstrip(".")
    return f"({surname}{', ' + year if year else ''})"


def make_draft(data):
    title = str(data.get("title", "")).strip() or "Working title"
    question = str(data.get("question", "")).strip()
    kind = str(data.get("kind", "Research paper"))
    style = str(data.get("citation_style", "APA 7"))
    results = str(data.get("results", "")).strip()
    papers = [p for p in data.get("papers", []) if isinstance(p, dict) and any(str(p.get(k, "")).strip() for k in ("title", "authors", "finding"))]
    lines = [f"{kind} | {style} | Working draft", "", title, "", "INTRODUCTION"]
    if question:
        lines.append(f"This {kind.lower()} examines {question.rstrip('.?')}. The discussion is organized around this research question and the evidence entered for this project.")
    else:
        lines.append(f"This {kind.lower()} brings together the evidence and notes entered for this project. Add a focused research question to clarify its scope.")
    if kind == "Literature review":
        lines.extend(["", "EVIDENCE SYNTHESIS"])
        if papers:
            for p in papers:
                lines.append(f"{str(p.get('finding') or 'Summarize this study’s methods, key results, and limitations.').strip()} {cite(p)}")
        else:
            lines.append("Compare the studies’ methods, results, and limitations here.")
        lines.extend(["", "DISCUSSION AND GAPS", "Compare where the studies converge or differ. Consider whether sample, method, context, or measurement may explain contrasting results. Identify questions the available evidence leaves unanswered."])
    else:
        lines.extend(["", "BACKGROUND AND RELATED WORK"])
        if papers:
            for p in papers:
                lines.append(f"{str(p.get('finding') or 'Add a concise summary of this study’s findings and relevance.').strip()} {cite(p)}")
        else:
            lines.append("Summarize the relevant literature here, linking each claim to a source.")
        lines.extend(["", "METHODS", "Describe the study design, data sources, participants or materials, and analysis approach.", "", "RESULTS", results or "Report your results here. Separate observed results from interpretation, and include relevant measurements or uncertainty.", "", "DISCUSSION", "Interpret the results in relation to the research question and prior work. Explain limitations, implications, and what future research could address."])
    lines.extend(["", "CONCLUSION", "Return to the central question and summarize what the evidence supports. Keep conclusions proportionate to the data and sources available.", "", f"REFERENCES ({style})"])
    if papers:
        for p in papers:
            author = str(p.get("authors", "")).strip() or "Author details needed"
            year = str(p.get("year", "")).strip() or "n.d."
            paper_title = str(p.get("title", "")).strip() or "Title details needed"
            source = str(p.get("journal", "")).strip()
            lines.append(f"{author} ({year}). {paper_title}." + (f" {source}." if source else ""))
    else:
        lines.append("Add source details to create a reference list.")
    return "\n".join(lines), len(papers)


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path == "/api/health":
            return self.send_json(200, {"ok": True, "service": "fieldnotes-research-writer"})
        requested = "/research-writer.html" if self.path in ("/", "") else self.path.split("?", 1)[0]
        file_path = (ROOT / requested.lstrip("/")).resolve()
        if ROOT not in file_path.parents or not file_path.is_file():
            self.send_error(404, "Not found")
            return
        content_type = "text/html; charset=utf-8" if file_path.suffix == ".html" else "text/plain; charset=utf-8"
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/draft":
            return self.send_json(404, {"error": "Unknown API route"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 1_000_000:
                return self.send_json(413, {"error": "Request is too large (1 MB limit)."})
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("Expected a JSON object")
            draft, count = make_draft(data)
            return self.send_json(200, {"draft_text": draft, "source_count": count, "citation_style": data.get("citation_style", "APA 7")})
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            return self.send_json(400, {"error": f"Invalid request: {exc}"})

    def log_message(self, fmt, *args):
        print(f"[{self.log_date_time_string()}] {fmt % args}")


if __name__ == "__main__":
    address = ("127.0.0.1", 8000)
    print(f"Fieldnotes is running at http://{address[0]}:{address[1]}")
    print("Press Ctrl+C to stop.")
    ThreadingHTTPServer(address, Handler).serve_forever()
