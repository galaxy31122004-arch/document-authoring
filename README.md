# Skill cá nhân

Đây là thư mục nguồn tập trung của skill cá nhân, chuẩn bị để quản lý chung bằng Git. **Không chứa skill hoặc mã plugin AXON.**

| Skill | Chức năng |
| --- | --- |
| [document-authoring](document-authoring/SKILL.md) | Soạn, định dạng và chỉnh tài liệu Word; có references và nguồn Word MCP đi kèm. |
| [structured-workspace](structured-workspace/SKILL.md) | Tạo workspace, AGENTS.md và file dẫn hướng cho các AI. |
| [presentation-from-reference](presentation-from-reference/SKILL.md) | Làm PowerPoint theo nền mẫu, nội dung và ảnh có nguồn. |
| [tao-slide](tao-slide/SKILL.md) | Tạo bộ slide mới trên claude.ai Slides theo mẫu "Kem – xanh ngọc" khi không có file PPTX mẫu. |
| [thuyet-trinh-pptx](thuyet-trinh-pptx/SKILL.md) | Slide thuyết trình PPTX phong cách xanh dương (Times New Roman, ít chữ, ảnh lớn) dựng bằng python-pptx (`deck_kit.py`), kèm NOI_DUNG, KICH_BAN_THUYET_TRINH, LOI_NOI; render kiểm tra qua PowerPoint. |
| [esp32-wifi-provisioning](esp32-wifi-provisioning/SKILL.md) | Firmware ESP32 dùng WiFi: lưu mạng trong `D:\Secrets` (ngoài git), tự lấy mạng PC khi không có mạng đã lưu ở gần, sinh `wifi_secrets.h` (gitignore), module NVS nhiều mạng + trang cấu hình. |
| [bao-giai-phap](bao-giai-phap/SKILL.md) | Báo giải pháp khi khách xin đổi tính năng: chỉ ra chỗ mâu thuẫn, soạn tin trả lời, PDF phương án trung lập, khách chốt mới code; render Markdown → PDF (logo / tên đơn vị tùy chọn). Không dùng trong repo TMT. |
| [ve-luu-do](ve-luu-do/SKILL.md) | Vẽ lưu đồ, sơ đồ khối, sơ đồ trạng thái bằng Graphviz (DOT → PNG/SVG), đen trắng, chữ tiếng Việt, cho báo cáo. Cần `winget install --id Graphviz.Graphviz -e`. |
| [web-ui-style](web-ui-style/SKILL.md) | Phong cách giao diện web/dashboard: tối giản đơn sắc, viền chuyển sáng mảnh, góc khung ngắm; quy tắc ThingsBoard. |

## Quy tắc bắt buộc cho mọi skill

- Mọi skill trong collection phải tuân theo cấu trúc workspace của [structured-workspace](structured-workspace/SKILL.md): `sandbox/`, `documents/`, `source-code/`, `versions/`, `considerations/`.
- Mọi sản phẩm giao phải có phiên bản `vX.Y.Z` trong thư mục mới `versions/<loại>/<tên>/v<X.Y.Z>/`; không sửa trong `versions/`, không ghi đè bản đã giao.
- Skill mới phải ghi rõ trong SKILL.md đầu ra đặt ở đâu và đánh phiên bản thế nào trước khi được đưa vào collection.
- Quy tắc chung (tải về ổ D, file tạm trên C chỉ để một chỗ, xoá bản cài cũ sau cập nhật, **không xoá file dự án**) chỉ nằm ở [GLOBAL_RULES.md](GLOBAL_RULES.md). Chỉ sửa file đó.

## Mọi AI đều trỏ về đây

| AI | Quy tắc chung | Skill |
| --- | --- | --- |
| Claude | `~/.claude/CLAUDE.md` import `@D:/Personal-Skills/GLOBAL_RULES.md` | `~/.claude/skills/<skill>` → junction |
| Codex | `~/.codex/AGENTS.md` trỏ tới `GLOBAL_RULES.md` | `~/.codex/skills/<skill>` → junction |
| Copilot | `~/.copilot/copilot-instructions.md` trỏ tới `GLOBAL_RULES.md` | `~/.copilot/skills/<skill>` → junction |

| Antigravity | `~/.gemini/GEMINI.md` trỏ tới `GLOBAL_RULES.md` | `~/.gemini/antigravity/skills/<skill>` và `~/.gemini/config/skills/<skill>` → junction |

Thêm skill mới hoặc cài trên máy mới: chạy `powershell -ExecutionPolicy Bypass -File D:\Personal-Skills\setup.ps1` (thêm `-WhatIf` để chạy thử, `-All` để cài cả host chưa có thư mục cấu hình). Script tự bỏ qua host chưa cài và không ghi đè thứ đã có.

## Cấu hình Claude Code (`claude-config/`)

`setup.ps1` gọi thêm `claude-config\install.ps1` cho Claude. Script chỉ **thêm thứ còn thiếu**, không ghi đè:

| File | Làm gì |
| --- | --- |
| `settings.template.json` | Tạo `~/.claude/settings.json` nếu chưa có; nếu đã có thì chỉ thêm key cấp cao còn thiếu (có backup `settings.json.bak-<giờ>`). `remoteControlAtStartup` luôn được đặt `true` theo GLOBAL_RULES. Hook media bar bị bỏ nếu máy không có `D:\Tools\desktop-tweaks\media-controller\venv`. |
| `statusline.ps1` | Chép vào `~/.claude` nếu chưa có. |
| `mcp-servers.json` | Thêm MCP `word_document_server`, `ppt`, `kicad` bằng `claude mcp add -s user`, chỉ khi lệnh của server có trên máy và chưa cấu hình. `{{USERPROFILE}}` được thay bằng thư mục user. |

Không đồng bộ: `.credentials.json` (chạy `/login`), `~/.claude.json`, history, sessions, cache. Plugin `axon` cần repo `D:\TMT\tmt-marketplace`. Sửa cấu hình trên máy này thì cập nhật lại file tương ứng ở đây.

Máy mới: clone repo về `D:\Personal-Skills`, cài Claude Code, rồi chạy `setup.ps1`. Chạy thử riêng phần Claude: `claude-config\install.ps1 -WhatIf`.

### Cài MCP trên máy mới

`setup.ps1` chỉ thêm MCP khi venv đã có. Clone và tạo venv trước (đặt `PIP_CACHE_DIR=D:\Caches\pip` trong cửa sổ đang dùng), rồi chạy lại `setup.ps1`:

| MCP | Repo / thư mục | Venv và cài gói |
| --- | --- | --- |
| `word_document_server` | có sẵn trong repo này: `document-authoring\word-mcp` | `document-authoring\.venv`, `pip install -r document-authoring\word-mcp\requirements.txt` |
| `ppt` | `github.com/GongRzhe/Office-PowerPoint-MCP-Server` → `D:\Tools\Office-PowerPoint-MCP-Server-main` | `.venv` trong thư mục đó, `pip install -r requirements.txt` rồi **`pip install "mcp[cli]<2"`** |
| `kicad` | `github.com/Seeed-Studio/kicad-mcp-server` → `%USERPROFILE%\kicad-mcp-server` | `.venv` trong thư mục đó (Python ≥ 3.10; với 3.14 nâng pip ≥ 26 trước), `pip install -e .`; cần KiCad 10 ở `C:\Program Files\KiCad\10.0` cho `kicad-cli` |

- **PowerPoint MCP cần `mcp<2`.** `requirements.txt` của nó không giới hạn phiên bản; `mcp` 2.x bỏ `mcp.server.fastmcp` nên server tắt ngay khi chạy (`claude mcp list` báo `Failed`, `CONNECTION_CLOSED`). Gặp lỗi 2026-11-27 trên máy thứ hai; laptop chạy được với `mcp` 1.30.0.
- Plugin axon cần `gitlab.com/tmt_ai/tmt-marketplace` clone về `D:\TMT\tmt-marketplace`.
- Kiểm tra sau khi cài: mở lại `claude`, gõ `/mcp`.

## Một nguồn chỉnh sửa

Sửa trực tiếp các thư mục tại đây. Các đường dẫn cùng tên trong `C:\Users\letha\.codex\skills` là junction dẫn về bản gốc này; chúng chỉ phục vụ máy hiện tại, không phải file để đưa vào Git. AXON nằm ở khu vực plugin riêng, không được sao chép vào collection này.

Mỗi skill có `SKILL.md`, kèm `scripts/`, `assets/` hoặc `references/` nếu cần. Collection này phục vụ Codex và Claude, nằm ngoài mọi workspace dự án. Skill local như `workspace-guide` vẫn thuộc project tương ứng.

## Chuẩn bị Git

- Root collection: `D:\Personal-Skills`.
- Lưu mã và tài nguyên cần thiết; bỏ qua môi trường ảo, cache và file máy cá nhân theo `.gitignore`.
- `document-authoring/word-mcp` chứa nguồn server cần cho skill, không chứa môi trường đang chạy. Cài công cụ trên máy mới theo tài liệu của nó.
- Remote: GitHub `galaxy31122004-arch/document-authoring` (**public**). Trước khi push, kiểm tra nội dung staged không có secret, mật khẩu WiFi hay thông tin cá nhân.
