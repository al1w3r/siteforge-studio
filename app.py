"""Local HTTP server for SiteForge Studio (zero external dependencies)."""

import json
import re
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional
from urllib.parse import parse_qs, urlparse

from generator import normalize_project, render_landing_html
from presets import PRESETS, THEMES
from studio_ui import STUDIO_HTML

BASE_DIR = Path(__file__).resolve().parent
PROJECTS_DIR = BASE_DIR / "projects"
PROJECTS_DIR.mkdir(exist_ok=True)


def sanitize_slug(slug: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", slug.strip()).strip("-")
    return cleaned[:64] or "project"


class StudioHandler(BaseHTTPRequestHandler):
    projects_dir: Path = PROJECTS_DIR

    def log_message(self, format: str, *args) -> None:
        # Suppress noisy access logs in normal runs
        pass

    def _send_bytes(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status: int, payload: dict) -> None:
        self._send_bytes(
            status,
            "application/json; charset=utf-8",
            json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        )

    def _read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self._send_bytes(HTTPStatus.OK, "text/html; charset=utf-8", STUDIO_HTML.encode("utf-8"))
        elif parsed.path == "/api/bootstrap":
            self._send_json(HTTPStatus.OK, {"presets": PRESETS, "themes": THEMES})
        elif parsed.path == "/api/projects/list":
            slugs = sorted(p.stem for p in self.projects_dir.glob("*.json"))
            self._send_json(HTTPStatus.OK, {"projects": slugs})
        elif parsed.path == "/api/projects/load":
            qs = parse_qs(parsed.query)
            slug = sanitize_slug(qs.get("slug", [""])[0])
            target = self.projects_dir / f"{slug}.json"
            if not target.exists():
                self._send_json(HTTPStatus.NOT_FOUND, {"ok": False, "error": "Project not found"})
                return
            data = json.loads(target.read_text(encoding="utf-8"))
            self._send_json(HTTPStatus.OK, {"ok": True, "slug": slug, "data": normalize_project(data)})
        else:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            body = self._read_json()
        except Exception as e:
            self._send_json(HTTPStatus.BAD_REQUEST, {"ok": False, "error": str(e)})
            return

        if parsed.path == "/api/render":
            html_out = render_landing_html(body)
            self._send_bytes(HTTPStatus.OK, "text/html; charset=utf-8", html_out.encode("utf-8"))
        elif parsed.path == "/api/projects/save":
            slug = sanitize_slug(str(body.get("slug", "my-landing")))
            data = normalize_project(body.get("data") or {})
            target = self.projects_dir / f"{slug}.json"
            target.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            self._send_json(HTTPStatus.OK, {"ok": True, "slug": slug})
        else:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})


def create_server(host: str = "127.0.0.1", port: int = 8765, projects_dir: Optional[Path] = None) -> ThreadingHTTPServer:
    class CustomHandler(StudioHandler):
        pass

    if projects_dir is not None:
        projects_dir.mkdir(parents=True, exist_ok=True)
        CustomHandler.projects_dir = projects_dir
    return ThreadingHTTPServer((host, port), CustomHandler)


def main() -> None:
    host = "127.0.0.1"
    port = 8765
    server = create_server(host, port)
    url = f"http://{host}:{port}/"
    print(f"SiteForge Studio запущен: {url}")
    print("Нажмите Ctrl+C для остановки.")
    threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nОстановка сервера...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
