"""Render một tài liệu giải pháp / phương án dạng Markdown thành PDF giao khách (logo + tên đơn vị tùy chọn).

Chỉ dùng thư viện chuẩn Python + trình duyệt Edge/Chrome chạy headless (in PDF). Sơ đồ ```mermaid``` được
vẽ bằng mermaid tải từ CDN lúc render → máy cần Internet khi có sơ đồ.

Dùng:
    python render_brief_pdf.py <file.md> [-o out.pdf] [--brand "Tên đơn vị"] [--logo logo.png]
                               [--keep-html] [--browser <path msedge/chrome>]
    Không --brand: chân trang trái để trống, dưới logo không có chữ. Không --logo: không logo, không watermark.

Markdown hỗ trợ (đủ cho tài liệu giao khách, không phải CommonMark đầy đủ):
    # Tiêu đề            (dòng đầu, 1 lần)
    dòng meta ngay sau tiêu đề, vd "v1.3.0 · 2026-11-25 · Tên đơn vị"
    ## Mục / ### Mục con
    - gạch đầu dòng (dòng tiếp theo thụt vào = cùng ý), 1. danh sách số
    | bảng | markdown |
    ```mermaid ... ```   sơ đồ
    **đậm**, *nghiêng*, `code`, \\* (ký tự thoát), đoạn văn thường
"""
import argparse
import base64
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MERMAID_CDN = "https://cdn.jsdelivr.net/npm/mermaid@11.4.1/dist/mermaid.min.js"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "google-chrome",
    "chromium",
    "msedge",
]

CSS = r"""
@page { size: A4; margin: 20mm 16mm 18mm 16mm;
  @bottom-left { content: "__BRAND__"; font: 9pt "Segoe UI", Arial, sans-serif; color: #555; }
  @bottom-right { content: "Trang " counter(page) " / " counter(pages); font: 9pt "Segoe UI", Arial, sans-serif; color: #555; }
  @top-right { content: "__RUNNING__"; font: 9pt "Segoe UI", Arial, sans-serif; color: #555; }
}
@page :first { @top-right { content: none; } }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font: 10.5pt/1.6 "Segoe UI", Roboto, Arial, sans-serif; color: #1f2430; }
.wm { position: fixed; top: 50%; left: 50%; width: 120mm; transform: translate(-50%, -50%); opacity: .05; z-index: -1; }
header.top { display: flex; align-items: center; gap: 16px; padding-bottom: 14px; border-bottom: 2.5px solid #2f6fe4; margin-bottom: 22px; }
header.top .logo { width: 96px; text-align: center; flex: none; }
header.top .logo img { width: 64px; height: 64px; display: block; margin: 0 auto 2px; }
header.top .logo span { display: block; font: 800 7pt Arial, sans-serif; color: #2f6fe4; white-space: nowrap; }
header.top h1 { margin: 0; font-size: 21pt; line-height: 1.2; font-weight: 700; }
header.top .meta { color: #6b7280; font-size: 10pt; margin-top: 4px; }
/* Thanh xanh vẽ bằng ::before inline, KHÔNG dùng border-left: h2 có break-after: avoid bị đẩy sang trang sau thì
   Chrome/Edge vẫn vẽ border của nó ở cuối trang trước → vệt "-" lạ trên chân trang (đã gặp 2026-11-25). */
h2 { font-size: 14pt; margin: 22px 0 10px; line-height: 1.3; break-after: avoid; break-inside: avoid; }
h2::before { content: ""; display: inline-block; width: 4px; height: 1.15em; background: #2f6fe4; margin-right: 12px; vertical-align: -0.2em; }
h3 { font-size: 11.5pt; margin: 16px 0 6px; break-after: avoid; break-inside: avoid; }
p { margin: 6px 0 10px; }
ul, ol { margin: 6px 0 12px; padding-left: 22px; }
li { margin: 3px 0; }
li strong { color: #2f6fe4; }
table { width: 100%; border-collapse: collapse; margin: 8px 0 14px; font-size: 10pt; break-inside: auto; }
tr { break-inside: avoid; }
th { background: #eef3fd; text-align: left; padding: 8px 10px; border-bottom: 2px solid #2f6fe4; font-weight: 700; }
td { padding: 8px 10px; border-bottom: 1px solid #dfe3ea; vertical-align: top; }
tbody tr:nth-child(even) td { background: #f8f9fb; }
td:first-child { font-weight: 600; }
code { font-family: Consolas, monospace; background: #f1f3f6; padding: 0 3px; border-radius: 3px; }
.mermaid { text-align: center; margin: 10px 0 12px; break-inside: avoid; }
.mermaid svg { max-width: 100%; max-height: 150mm; height: auto; }
pre.code { background: #f6f7f9; padding: 10px; border-radius: 6px; font-size: 9pt; white-space: pre-wrap; }
"""

JS = r"""
<script src="__MERMAID__"></script>
<script>
(async () => {
  try {
    mermaid.initialize({ startOnLoad: false, securityLevel: 'loose', theme: 'base', flowchart: { htmlLabels: true, curve: 'basis' },
      themeVariables: { fontFamily: 'Segoe UI, Arial, sans-serif', fontSize: '13px', primaryColor: '#eef1f6',
        primaryBorderColor: '#3a3f4b', primaryTextColor: '#1f2430', lineColor: '#3a3f4b', edgeLabelBackground: '#ffffff' } });
    await mermaid.run({ querySelector: '.mermaid' });
    // Ô quyết định (hình thoi) tô vàng nhạt như mẫu
    document.querySelectorAll('.mermaid g.node polygon').forEach(p => { p.style.fill = '#fdf3c4'; p.style.stroke = '#c9a227'; });
  } catch (e) {
    document.querySelectorAll('.mermaid').forEach(d => { d.textContent = 'LOI VE SO DO: ' + (e && e.message ? e.message : e); d.style.color = 'red'; });
    document.body.setAttribute('data-mmd-error', '1');
  }
  document.body.setAttribute('data-ready', '1');
})();
</script>
"""

_INLINE_CODE = re.compile(r"`([^`]+)`")


def inline(text: str) -> str:
    """Định dạng trong dòng: thoát HTML, `code`, **đậm**, *nghiêng*, ký tự thoát \\x."""
    codes = []

    def keep_code(m):
        codes.append(html.escape(m.group(1)))
        return f"\x00{len(codes) - 1}\x00"

    text = _INLINE_CODE.sub(keep_code, text)
    escapes = []

    def keep_esc(m):
        escapes.append(html.escape(m.group(1)))
        return f"\x01{len(escapes) - 1}\x01"

    text = re.sub(r"\\([\\*_`|#\[\]()<>-])", keep_esc, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    text = re.sub(r"\x01(\d+)\x01", lambda m: escapes[int(m.group(1))], text)
    text = re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{codes[int(m.group(1))]}</code>", text)
    return text


def split_row(line: str):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells, cur, i = [], "", 0
    while i < len(line):
        if line[i] == "\\" and i + 1 < len(line) and line[i + 1] == "|":
            cur += "\\|"
            i += 2
            continue
        if line[i] == "|":
            cells.append(cur.strip())
            cur = ""
        else:
            cur += line[i]
        i += 1
    cells.append(cur.strip())
    return cells


def md_to_html(md: str):
    lines = md.replace("\r\n", "\n").split("\n")
    out, title, meta = [], "", ""
    i, n = 0, len(lines)
    seen_title = False
    while i < n:
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
            continue
        if s.startswith("```"):
            lang = s[3:].strip().lower()
            body = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                body.append(lines[i])
                i += 1
            i += 1
            src = html.escape("\n".join(body))
            out.append(f'<div class="mermaid">{src}</div>' if lang == "mermaid" else f'<pre class="code">{src}</pre>')
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", s)
        if m:
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 1 and not seen_title:
                seen_title = True
                title = text
                # dòng không trống kế tiếp là meta nếu nó không phải heading / list / bảng
                j = i + 1
                while j < n and not lines[j].strip():
                    j += 1
                if j < n and not re.match(r"^(#|- |\d+\. |\||```)", lines[j].strip()):
                    meta = lines[j].strip()
                    i = j + 1
                else:
                    i += 1
                continue
            out.append(f"<h{max(level, 2)}>{inline(text)}</h{max(level, 2)}>")
            i += 1
            continue
        if s.startswith("|") and i + 1 < n and re.match(r"^\|?\s*:?-{3,}", lines[i + 1].strip()):
            head = split_row(s)
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            t = ["<table><thead><tr>"] + [f"<th>{inline(c)}</th>" for c in head] + ["</tr></thead><tbody>"]
            for r in rows:
                t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table>")
            out.append("".join(t))
            continue
        lm = re.match(r"^(- |\* |\d+\. )", s)
        if lm:
            ordered = s[0].isdigit()
            items = []
            while i < n:
                cur = lines[i]
                cs = cur.strip()
                im = re.match(r"^(- |\* |\d+\. )(.*)$", cs)
                if im and not cur.startswith((" ", "\t")) or (im and not items):
                    items.append(im.group(2))
                    i += 1
                elif cs and cur.startswith((" ", "\t")) and items:
                    items[-1] += " " + cs
                    i += 1
                else:
                    break
            tag = "ol" if ordered else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        para = [s]
        i += 1
        while i < n and lines[i].strip() and not re.match(r"^(#|- |\* |\d+\. |\||```)", lines[i].strip()):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return title, meta, "\n".join(out)


def build_html(md_path: Path, brand: str = "", logo_path: Path | None = None) -> str:
    title, meta, body = md_to_html(md_path.read_text(encoding="utf-8"))
    if not title:
        raise SystemExit("Thieu dong tieu de '# ...' o dau file")
    version = ""
    vm = re.search(r"\bv\d+(?:\.\d+)+(?:-r\d+)?\b", meta)
    if vm:
        version = vm.group(0)
    running = f"{title} · {version}" if version else title
    logo = base64.b64encode(logo_path.read_bytes()).decode("ascii") if logo_path and logo_path.exists() else ""
    mime = "image/svg+xml" if logo_path and logo_path.suffix.lower() == ".svg" else "image/png"
    logo_img = f'<img src="data:{mime};base64,{logo}" alt="">' if logo else ""
    wm = f'<img class="wm" src="data:{mime};base64,{logo}" alt="">' if logo else ""
    brand_tag = f"<span>{html.escape(brand.upper())}</span>" if brand and logo else ""
    logo_box = f'<div class="logo">{logo_img}{brand_tag}</div>' if logo else ""
    css = CSS.replace("__RUNNING__", running.replace('"', "'")).replace("__BRAND__", brand.replace('"', "'"))
    has_mermaid = 'class="mermaid"' in body
    js = JS.replace("__MERMAID__", MERMAID_CDN) if has_mermaid else '<script>document.body.setAttribute("data-ready","1")</script>'
    return f"""<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><title>{html.escape(running)}</title><style>{css}</style></head>
<body>{wm}
<header class="top">{logo_box}
<div><h1>{inline(title)}</h1><div class="meta">{inline(meta)}</div></div></header>
{body}
{js}
</body></html>"""


def find_browser(explicit: str | None) -> str:
    if explicit:
        return explicit
    for b in BROWSERS:
        if os.path.isabs(b) and os.path.exists(b):
            return b
        if not os.path.isabs(b) and shutil.which(b):
            return shutil.which(b)
    raise SystemExit("Khong tim thay Edge/Chrome. Truyen --browser <duong dan>")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("md")
    ap.add_argument("-o", "--out")
    ap.add_argument("--keep-html", action="store_true", help="giu file .html canh file .pdf de soat")
    ap.add_argument("--brand", default="", help="ten don vi o chan trang trai va duoi logo")
    ap.add_argument("--logo", help="file logo .png/.svg (dau trang + watermark mo)")
    ap.add_argument("--browser")
    ap.add_argument("--wait-ms", type=int, default=20000, help="thoi gian ao cho mermaid ve xong")
    a = ap.parse_args()

    md = Path(a.md).resolve()
    out = Path(a.out).resolve() if a.out else md.with_suffix(".pdf")
    page = build_html(md, a.brand, Path(a.logo).resolve() if a.logo else None)
    browser = find_browser(a.browser)
    with tempfile.TemporaryDirectory(prefix="brief_pdf_") as tmp:
        html_file = Path(tmp) / (md.stem + ".html")
        html_file.write_text(page, encoding="utf-8")
        cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
               f"--user-data-dir={Path(tmp) / 'profile'}", "--no-pdf-header-footer",
               "--run-all-compositor-stages-before-draw", f"--virtual-time-budget={a.wait_ms}",
               f"--print-to-pdf={out}", html_file.as_uri()]
        # Xóa PDF cũ trước: trình duyệt lỗi mà không ghi file thì không được báo OK với bản cũ
        if out.exists():
            out.unlink()
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if a.keep_html:
            shutil.copy(html_file, out.with_suffix(".html"))
        if not out.exists() or out.stat().st_size == 0:
            sys.stderr.write(r.stderr[-2000:])
            raise SystemExit("In PDF that bai")
        # Sơ đồ lỗi (sai cú pháp / offline không tải được mermaid) chỉ hiện chữ đỏ trong PDF -> dò DOM để dừng hẳn
        if 'class="mermaid"' in page:
            dom = subprocess.run(cmd[:-2] + ["--dump-dom", html_file.as_uri()], capture_output=True, text=True,
                                 encoding="utf-8", errors="replace", timeout=180).stdout
            if 'data-mmd-error="1"' in dom:
                out.unlink()
                m = re.search(r"LOI VE SO DO:[^<']{0,300}", dom.split("<script")[0])
                raise SystemExit(f"So do mermaid loi, khong xuat PDF: {m.group(0) if m else ''}")
    print(f"OK {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
