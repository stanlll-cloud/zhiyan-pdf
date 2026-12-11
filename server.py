#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any
from urllib.parse import parse_qs, quote, unquote, urlparse

from pdf_engine import PDFDocumentSession

BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(BASE_DIR, "static")
MAX_UPLOAD_BYTES = 200 * 1024 * 1024  # 200 MB

SESSION = PDFDocumentSession()

MIME_MAP = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".json": "application/json; charset=utf-8",
}


class WorkbenchHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt: str, *args: Any) -> None:
        if sys.stderr:
            sys.stderr.write(f"[pdf-workbench] {self.address_string()} - {fmt % args}\n")

    def _send_bytes(
        self,
        status: int,
        data: bytes,
        content_type: str,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _send_json(self, status: int, payload: Any) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send_bytes(status, raw, "application/json; charset=utf-8")

    def _send_error_json(self, status: int, message: str) -> None:
        self._send_json(status, {"ok": False, "error": message})

    def _read_body(self) -> bytes:
        length_hdr = self.headers.get("Content-Length")
        if not length_hdr:
            return b""
        try:
            length = int(length_hdr)
        except ValueError:
            raise ValueError("无效的 Content-Length")
        if length < 0 or length > MAX_UPLOAD_BYTES:
            raise ValueError(f"请求体过大，最大支持 {MAX_UPLOAD_BYTES // (1024 * 1024)} MB")
        return self.rfile.read(length) if length > 0 else b""

    def _read_json(self) -> dict[str, Any]:
        raw = self._read_body()
        if not raw:
            return {}
        try:
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            raise ValueError("JSON 请求体格式无效")
        if not isinstance(data, dict):
            raise ValueError("JSON 根节点必须是对象")
        return data

    def _serve_static(self, rel_path: str) -> None:
        safe_rel = os.path.normpath(rel_path).lstrip("/")
        if safe_rel in ("", "."):
            safe_rel = "index.html"
        full_path = os.path.abspath(os.path.join(STATIC_DIR, safe_rel))
        if not full_path.startswith(os.path.abspath(STATIC_DIR) + os.sep) and full_path != os.path.abspath(os.path.join(STATIC_DIR, "index.html")):
            self._send_error_json(403, "禁止访问该路径")
            return
        if not os.path.isfile(full_path):
            self._send_error_json(404, "静态资源不存在")
            return
        ext = os.path.splitext(full_path)[1].lower()
        ctype = MIME_MAP.get(ext) or mimetypes.guess_type(full_path)[0] or "application/octet-stream"
        with open(full_path, "rb") as fh:
            self._send_bytes(200, fh.read(), ctype)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        try:
            if path == "/" or path == "/index.html":
                self._serve_static("index.html")
                return
            if path == "/favicon.ico":
                self._send_bytes(204, b"", "image/x-icon")
                return
            if path.startswith("/static/"):
                self._serve_static(path[len("/static/"):])
                return

            if path == "/api/doc/info":
                self._send_json(200, {"ok": True, "doc": SESSION.get_info()})
                return

            if path == "/api/doc/fields/json":
                self._send_json(200, {"ok": True, "data": SESSION.export_fields_json()})
                return

            m = re.match(r"^/api/doc/page/(\d+)/(render|thumb|blocks|fields)$", path)
            if m:
                idx = int(m.group(1))
                action = m.group(2)
                if action == "render":
                    zoom = float(qs.get("zoom", ["2.0"])[0])
                    png = SESSION.render_page(idx, zoom=zoom)
                    self._send_bytes(200, png, "image/png")
                    return
                if action == "thumb":
                    max_w = int(qs.get("w", ["240"])[0])
                    png = SESSION.render_thumb(idx, max_w=max_w)
                    self._send_bytes(200, png, "image/png")
                    return
                if action in ("blocks", "fields"):
                    fields = SESSION.get_page_fields(idx)
                    self._send_json(200, {"ok": True, "blocks": fields, "fields": fields})
                    return

            self._send_error_json(404, "接口不存在")
        except ValueError as e:
            self._send_error_json(400, str(e))
        except Exception as e:
            self._send_error_json(500, f"服务器处理失败: {e}")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        try:
            if path == "/api/doc/new":
                body = self._read_json()
                info = SESSION.new_blank(
                    width=float(body.get("width", 595.0)),
                    height=float(body.get("height", 842.0)),
                    filename=str(body.get("filename", "未命名文档.pdf")),
                )
                self._send_json(200, {"ok": True, "doc": info})
                return

            if path == "/api/doc/import":
                raw = self._read_body()
                if not raw:
                    raise ValueError("上传文件内容为空")
                filename = unquote(qs.get("filename", ["document.pdf"])[0])
                mode = qs.get("mode", ["open"])[0]
                page_size = qs.get("page_size", ["fit"])[0]
                insert_after_raw = qs.get("insert_after", [None])[0]
                insert_after = int(insert_after_raw) if insert_after_raw is not None and insert_after_raw != "" else None
                if mode == "insert":
                    info = SESSION.insert_file(raw, filename, insert_after=insert_after, page_size=page_size)
                else:
                    info = SESSION.open_file(raw, filename, page_size=page_size)
                self._send_json(200, {"ok": True, "doc": info})
                return

            if path == "/api/doc/page/blank":
                body = self._read_json()
                after_idx = body.get("after_index")
                after_int = int(after_idx) if after_idx is not None else None
                info = SESSION.insert_blank_page(after_index=after_int)
                self._send_json(200, {"ok": True, "doc": info})
                return

            if path == "/api/doc/fields/json":
                body = self._read_json()
                res = SESSION.import_fields_json(body)
                self._send_json(200, {"ok": True, **res})
                return

            m_field = re.match(r"^/api/doc/page/(\d+)/fields/(update|reset)$", path)
            if m_field:
                idx = int(m_field.group(1))
                action = m_field.group(2)
                body = self._read_json()
                if action == "update":
                    field_id = str(body.get("field_id", "")).strip()
                    if not field_id:
                        raise ValueError("缺少 field_id")
                    updates = body.get("updates") if isinstance(body.get("updates"), dict) else body
                    res = SESSION.update_page_field(idx, field_id, updates)
                    self._send_json(200, {"ok": True, **res})
                    return
                if action == "reset":
                    res = SESSION.reset_page_fields(idx)
                    self._send_json(200, {"ok": True, **res})
                    return

            m = re.match(r"^/api/doc/page/(\d+)/(edit-text|rotate|duplicate)$", path)
            if m:
                idx = int(m.group(1))
                action = m.group(2)
                body = self._read_json()
                if action == "edit-text":
                    info = SESSION.edit_text_in_place(
                        index=idx,
                        bbox=body.get("bbox", []),
                        new_text=str(body.get("new_text", "")),
                        font_size=float(body.get("font_size", 12.0)),
                        color=str(body.get("color", "#161922")),
                        font_family=str(body.get("font_family", "auto")),
                        bold=bool(body.get("bold", False)),
                        italic=bool(body.get("italic", False)),
                        align=str(body.get("align", "left")),
                        bg_color=str(body.get("bg_color", "#ffffff")),
                        origin=body.get("origin"),
                        orig_font_name=str(body.get("orig_font_name", "")),
                        field_id=body.get("field_id"),
                    )
                    self._send_json(200, {"ok": True, "doc": info})
                    return
                if action == "rotate":
                    delta = int(body.get("delta", 90))
                    info = SESSION.rotate_page(idx, delta=delta)
                    self._send_json(200, {"ok": True, "doc": info})
                    return
                if action == "duplicate":
                    info = SESSION.duplicate_page(idx)
                    self._send_json(200, {"ok": True, "doc": info})
                    return

            if path == "/api/doc/reorder":
                body = self._read_json()
                order = [int(x) for x in body.get("order", [])]
                info = SESSION.reorder_pages(order)
                self._send_json(200, {"ok": True, "doc": info})
                return

            if path == "/api/doc/commit-overlays":
                body = self._read_json()
                overlays = body.get("overlays") or {}
                info = SESSION.commit_overlays(overlays)
                self._send_json(200, {"ok": True, "doc": info})
                return

            if path == "/api/doc/watermark":
                body = self._read_json()
                info = SESSION.apply_watermark(
                    text=str(body.get("text", "")),
                    font_size=float(body.get("font_size", 42.0)),
                    opacity=float(body.get("opacity", 0.22)),
                    angle=float(body.get("angle", 35.0)),
                    color=str(body.get("color", "#64748b")),
                    page_range=body.get("page_range"),
                )
                self._send_json(200, {"ok": True, "doc": info})
                return

            if path == "/api/doc/search":
                body = self._read_json()
                res = SESSION.search_text(str(body.get("query", "")))
                self._send_json(200, {"ok": True, **res})
                return

            if path == "/api/doc/undo":
                self._read_body()
                info = SESSION.undo()
                self._send_json(200, {"ok": True, "doc": info})
                return

            if path == "/api/doc/redo":
                self._read_body()
                info = SESSION.redo()
                self._send_json(200, {"ok": True, "doc": info})
                return

            if path == "/api/doc/export":
                body = self._read_json()
                page_range = body.get("page_range")
                overlays = body.get("overlays")
                out_name = str(body.get("filename") or SESSION.filename or "exported.pdf")
                if not out_name.lower().endswith(".pdf"):
                    out_name += ".pdf"
                pdf_bytes = SESSION.export_pdf(page_range=page_range, overlays_by_page_id=overlays)
                encoded = quote(out_name)
                self._send_bytes(
                    200,
                    pdf_bytes,
                    "application/pdf",
                    extra_headers={
                        "Content-Disposition": f"attachment; filename=\"export.pdf\"; filename*=UTF-8''{encoded}"
                    },
                )
                return

            if path == "/api/doc/export-image":
                body = self._read_json()
                page_idx = int(body.get("page_index", 0))
                fmt = str(body.get("format", "png")).strip().lower()
                ext = "jpg" if fmt in ("jpg", "jpeg") else "png"
                mime = "image/jpeg" if ext == "jpg" else "image/png"
                overlays = body.get("overlays")
                base_stem = os.path.splitext(str(body.get("filename") or SESSION.filename or "exported"))[0] or "exported"
                out_name = f"{base_stem}.{ext}"
                img_bytes = SESSION.export_image(
                    page_index=page_idx,
                    fmt=ext,
                    overlays_by_page_id=overlays,
                )
                encoded = quote(out_name)
                self._send_bytes(
                    200,
                    img_bytes,
                    mime,
                    extra_headers={
                        "Content-Disposition": f"attachment; filename=\"export.{ext}\"; filename*=UTF-8''{encoded}"
                    },
                )
                return

            self._send_error_json(404, "接口不存在")
        except ValueError as e:
            self._send_error_json(400, str(e))
        except Exception as e:
            self._send_error_json(500, f"服务器处理失败: {e}")

    def do_DELETE(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        try:
            m = re.match(r"^/api/doc/page/(\d+)$", path)
            if m:
                idx = int(m.group(1))
                info = SESSION.delete_page(idx)
                self._send_json(200, {"ok": True, "doc": info})
                return
            self._send_error_json(404, "接口不存在")
        except ValueError as e:
            self._send_error_json(400, str(e))
        except Exception as e:
            self._send_error_json(500, f"服务器处理失败: {e}")


def create_server(host: str = "127.0.0.1", port: int = 8765) -> tuple[ThreadingHTTPServer, int]:
    for candidate in range(port, port + 11):
        try:
            srv = ThreadingHTTPServer((host, candidate), WorkbenchHandler)
            return srv, candidate
        except OSError:
            continue
    raise RuntimeError(f"端口 {port}~{port + 10} 均被占用")


def create_ephemeral_server(host: str = "127.0.0.1") -> tuple[ThreadingHTTPServer, int]:
    """Bind to port 0 so the OS assigns an unused ephemeral port for desktop mode."""
    srv = ThreadingHTTPServer((host, 0), WorkbenchHandler)
    actual_port = int(srv.server_address[1])
    return srv, actual_port


def main() -> None:
    parser = argparse.ArgumentParser(description="纸砚 PDF 本地网页编辑工作台")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()

    srv, actual_port = create_server(args.host, args.port)
    url = f"http://{args.host}:{actual_port}"
    print(f"纸砚 PDF 工作台已启动: {url}", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n正在关闭服务...", flush=True)
        srv.shutdown()


if __name__ == "__main__":
    main()
