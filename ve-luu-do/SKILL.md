---
name: ve-luu-do
description: Vẽ lưu đồ thuật toán, sơ đồ khối, sơ đồ trạng thái cho báo cáo/đồ án bằng Graphviz (DOT) ra PNG/SVG rõ nét, chữ tiếng Việt, kiểu đen trắng in được. Dùng khi cần "vẽ lưu đồ", "flowchart", "sơ đồ khối", "sơ đồ trạng thái", "lưu đồ firmware" cho tài liệu Word, slide hoặc README.
---

# Vẽ lưu đồ bằng Graphviz

Công cụ: Graphviz `dot` (cài bằng `winget install --id Graphviz.Graphviz -e`; mặc định ở `C:\Program Files\Graphviz\bin\dot.exe`). Script tự tìm `dot` trong PATH hoặc thư mục mặc định.

## Quy trình

1. Đọc nguồn thật (mã, tài liệu) trước khi vẽ. Mỗi khối trong lưu đồ phải truy được về một đoạn mã hoặc tài liệu; không vẽ bước không có trong hệ thống.
2. Viết file `.dot` cạnh hình, bắt đầu từ [templates/luu-do.dot](templates/luu-do.dot) (lưu đồ có nhánh) hoặc [templates/so-do-khoi.dot](templates/so-do-khoi.dot) (sơ đồ khối).
3. Render:

   ```powershell
   powershell -ExecutionPolicy Bypass -File D:\Personal-Skills\ve-luu-do\scripts\render.ps1 -Dot <file.dot> [-Format png|svg] [-Dpi 220]
   ```

   Ra `<file>.png` (hoặc `.svg`) cùng thư mục.
4. Mở ảnh kiểm tra: chữ không tràn khối, mũi tên không đè chữ, nhánh Có/Không đủ nhãn, vòng lặp quay về đúng khối.

## Quy ước hình

- Ký hiệu chuẩn: bắt đầu/kết thúc `shape=box, style=rounded` (hoặc `ellipse`); xử lý `box`; quyết định `diamond`; vào/ra `parallelogram`; chương trình con `box, peripheries=2`.
- Đen trắng, nền trắng, phông Times New Roman 11–12 pt để khớp báo cáo; không dùng màu trừ khi người dùng yêu cầu.
- **Ghi tên phông là `fontname="Times New Roman,"` (có dấu phẩy cuối).** Không có dấu phẩy, Pango hiểu "Roman" là kiểu chữ, báo `couldn't load font "Times New Not-Rotated"` và thay bằng phông Sans (đã gặp 2026-12-03, Graphviz 16.1.2 trên Windows).
- Ghi file `.dot` bằng UTF-8 không BOM.
- **Vòng lặp vô hạn / nhiều nhánh quay về một khối:** dùng ký hiệu nối (vòng tròn `A`, `B`, `shape=circle, fixedsize=true`) ở cuối nhánh và ở điểm vào, thay cho cạnh quay ngược. Với `splines=ortho`, cạnh `constraint=false` kèm `tailport/headport` hay bị vẽ chồng lên khối hoặc biên cluster (đã gặp 2026-12-03). Nhãn cạnh khi dùng `ortho` phải là `xlabel`, không phải `label`.
- Nhãn nhánh quyết định: `Có` / `Không`. Mỗi khối ≤ 2–3 dòng; xuống dòng bằng `\n`.
- Hai tác vụ song song (ví dụ hai lõi FreeRTOS) đặt trong hai `subgraph cluster_*` có tiêu đề.
- Hình đưa vào Word ở 200–300 dpi; chú thích hình viết trong tài liệu, không viết trong ảnh.

## Đầu ra và phiên bản

- Theo `structured-workspace`: file `.dot` và ảnh đặt trong `documents/<ten-tai-lieu>/figures/` (hoặc `sandbox/` khi thử). Giữ `.dot` làm nguồn để sửa lại.
- Lưu đồ không phải sản phẩm giao riêng; được đánh phiên bản cùng tài liệu chứa nó trong `versions/documents/<ten>/vX.Y.Z/`. Nếu người dùng yêu cầu giao riêng bộ hình, chép vào `versions/figures/<ten>/vX.Y.Z/` (bắt đầu 1.0.0).
