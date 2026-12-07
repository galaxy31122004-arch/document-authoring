---
name: thuyet-trinh-pptx
description: Làm bộ slide thuyết trình PowerPoint (.pptx) kiểu bài báo cáo trên lớp / bảo vệ đồ án theo phong cách xanh dương đã được người dùng duyệt — nền trắng, chữ Times New Roman, ít chữ, ảnh lớn, thẻ số lớn, chuỗi quy trình có mũi tên — dựng bằng script python-pptx, kèm đủ bộ ba tài liệu NOI_DUNG.md (chữ trên slide + nguồn), KICH_BAN_THUYET_TRINH.md (kịch bản chi tiết: nhắc bài cũ, từ khó, tại sao, chuyển ý, câu hỏi phản biện) và LOI_NOI.md (lời nói liền mạch để đọc). Dùng khi người dùng muốn "làm slide thuyết trình", "slide + kịch bản + lời nói", "làm giống bộ truyền hình số", hoặc cần file PPTX để nộp/trình chiếu kèm lời thoại.
---

# Thuyết trình PPTX (phong cách xanh dương, ít chữ nhiều ảnh)

> **Bắt buộc:** theo cấu trúc workspace của `structured-workspace` (nháp ở `sandbox/`, bản giao có phiên bản ở `versions/`), quy tắc tải về ổ D. Không dùng trong repo TMT.

Rút từ deck "Truyền hình số mặt đất – Phần 3" (`D:\Downloads\Thuyettrinhchahung`, v1.0.0 → v1.14.0), người dùng sửa qua 14 vòng rồi nộp. Hình mẫu: `versions/presentations/phan-3-viet-nam/v1.14.0/` ở đó.

## 1. Đầu ra

Nháp trong `sandbox/presentations/<topic>/`:

```text
NOI_DUNG.md                  chữ trên từng slide + bảng kiểm chứng nguồn (duyệt trước khi dựng)
KICH_BAN_THUYET_TRINH.md     kịch bản chi tiết (tài liệu kỹ thuật cho người trình bày)
LOI_NOI.md                   lời nói liền mạch, chỉ để đọc
scripts/build_deck.py        script dựng PPTX (gọi deck_kit)
images/                      ảnh dùng trên slide (chép từ nguồn, không sửa bản gốc)
preview/                     PNG từng slide + sheet.png (render kiểm tra)
<topic>_draft.pptx
```

Bản giao: thư mục mới `versions/presentations/<topic>/v<X.Y.Z>/` gồm `<topic>_v<X.Y.Z>.pptx`, ba file `.md`, `scripts/`, `images/`. Không sửa trong `versions/`, không ghi đè. Sửa nhỏ tăng PATCH, sửa một phần nội dung/lời nói tăng MINOR, làm lại cả mạch tăng MAJOR. Mỗi bản giao chép đủ ba file `.md` khớp đúng PPTX của bản đó. Repo có quy tắc riêng về tên file giao (AGENTS.md) thì theo repo.

## 2. Quy trình

1. **Đọc nguồn thật** (báo cáo, giáo trình, kết quả đo). Mọi số trên slide phải có nguồn; số tự tính ghi là ước tính.
2. **Viết `NOI_DUNG.md`** theo `templates/NOI_DUNG.md`, gửi người dùng duyệt. Chưa duyệt thì chưa dựng.
3. **Viết `KICH_BAN_THUYET_TRINH.md`** theo `templates/KICH_BAN_THUYET_TRINH.md` và **`LOI_NOI.md`** theo `templates/LOI_NOI.md`.
4. **Dựng** bằng `scripts/build_deck.py` dùng `deck_kit.py` (mục 4). Ghi chú (notes) của slide N = mục `## Slide N` của kịch bản chi tiết + "Nguồn ảnh" (`notes_from_script`).
5. **Render và tự xem** mọi slide: `powershell -ExecutionPolicy Bypass -File D:\Personal-Skills\thuyet-trinh-pptx\scripts\render.ps1 -Source <pptx> -OutDir preview` rồi mở `preview/sheet.png` và các slide nghi ngờ. Sửa chữ tràn, ảnh méo, chữ đè ảnh trước khi gửi.
6. Gửi đường dẫn PPTX + sheet; khi người dùng chốt thì chép sang `versions/` (mục 1) và ghi work-log.

## 3. Phong cách slide

- **Khổ** 16:9 (13,333 × 7,5 in). Có PPTX mẫu của nhóm thì mở mẫu đó (`new_deck(template)`), chép slide mở phần của mẫu (`copy_slide_shapes`), dựng slide nội dung trên layout trống rồi `drop_slides` các slide gốc.
- **Màu** (trong `deck_kit`): BLUE `#0070C0` tiêu đề, mũi tên, số lớn; NAVY `#0B3C73` thẻ điểm nhấn và nền slide kết quả; TEAL `#22B8CF` nhóm phụ; ORANGE `#F2A33A` phần "khác" (chữ tối trên nền cam); thẻ PALE `#E6F1FA`; chữ DARK `#262626`.
- **Chữ** Times New Roman. Tiêu đề 32 pt đậm xanh ở trên cùng (căn giữa; căn trái khi nằm cạnh ảnh cao hết slide). Số lớn 34–40 pt, nhãn thẻ 20–26 pt, mô tả 18 pt. Không dưới 14 pt.
- **Ít chữ, nhiều ảnh:** mỗi slide tối đa khoảng 4 dòng chữ; câu dài, lý do, tính toán đưa vào kịch bản. Tiêu đề có số mục ("3.2 Thông số kỹ thuật").
- **Kiểu bố cục dùng lại** (đều có hàm sẵn):
  - Ảnh cao hết nửa trái (không bo, không bóng) + tiêu đề trái + `timeline` + thẻ NAVY điểm nhấn.
  - Lưới 2×2 thẻ PALE "nhãn nhỏ / giá trị xanh đậm" + ảnh dọc bên phải.
  - `chain`: chuỗi ô vuông ảnh/khối "NÉN" nối mũi tên, nhãn dưới mỗi ô; dưới là 2 thẻ lớn.
  - 3 cột thẻ: ảnh trên, số lớn + một dòng dưới.
  - Slide kết quả nền NAVY: 4 `number_card` trắng + ảnh dọc.
  - Bản đồ/sơ đồ tự vẽ bằng PIL khi cần (màu theo nhóm, viền trắng).
- **Ảnh:** ảnh chụp dùng `picture` (cắt vừa khung, bo góc, đổ bóng, chọn `focus`); sơ đồ, sơ đồ nguyên lý, ảnh chụp màn hình, ảnh sản phẩm nền trắng dùng `fitted_card` (giữ nguyên cả hình). Mỗi ảnh có `alt` và nguồn trong notes. Ảnh lấy từ mạng: chỉ Wikimedia Commons hoặc nguồn có giấy phép, ghi tác giả + giấy phép; không dùng ảnh không rõ nguồn mà không ghi chú.
- Hiệu ứng chuyển slide: fade cho mọi slide (`notes_from_script(..., add_fade=True)`).
- Hiệu ứng xuất hiện (người dùng yêu cầu 2026-12-07): dùng `Steps` trong script, không thêm tay trong PowerPoint (dựng lại sẽ mất). Mỗi slide: `st = Steps(s)` sau tiêu đề (tiêu đề và ảnh nền đứng yên), `st.cut()` sau mỗi khối (thẻ + chữ của nó là một bước), `st.cut_columns()` sau `chain()` để các ô hiện từ trái sang phải, cuối slide `st.apply()` (tự chạy, fade 0,5 s, cách nhau 0,35 s) hoặc `st.apply(on_click=True)` nếu người dùng muốn bấm từng bước. Thứ tự bước theo thứ tự nói trong `LOI_NOI.md`.
- Sau khi dựng, kiểm tra hiệu ứng bằng PowerPoint COM (`Slides(n).TimeLine.MainSequence.Count`); PowerPoint báo "corrupted" nghĩa là XML timing sai (ví dụ `<p:bldLst/>` rỗng — đã chặn trong `animate`).
- Script COM (render, kiểm tra) không gọi `Quit()` khi PowerPoint còn file khác đang mở; file PPTX đang mở thì xuất ra tên khác, không ghi đè.
- Bảng chỉ khi thật cần, ngắn (≤ 7 hàng), hàng đầu nền BLUE chữ trắng (`table`).

## 4. deck_kit

`scripts/deck_kit.py`; chạy bằng python có `python-pptx` (máy này: `D:\Tools\Office-PowerPoint-MCP-Server-main\.venv\Scripts\python.exe`, cần thêm Pillow, lxml — đã có).

```python
import sys; sys.path.insert(0, r"D:/Personal-Skills/thuyet-trinh-pptx/scripts")
from deck_kit import *
prs = new_deck()
s = new_slide(prs); title(s, "1.1 Tiêu đề")
picture(s, IMG / "anh.jpg", 0.5, 1.5, 5.75, 5.3, "mô tả ảnh", focus=(0.45, 0.5))
card(s, 6.6, 1.5, 6.23, 2.55); text(s, 6.85, 1.66, 5.7, 0.5, [("Nhãn", 24, True, NAVY)])
number_card(s, 0.5, 1.45, 3.9, 2.5, "63", "tỉnh, thành phủ sóng")
notes_from_script(prs, WORK / "KICH_BAN_THUYET_TRINH.md", {2: [IMG / "anh.jpg"]}, credits)
prs.save(WORK / "<topic>_draft.pptx")
```

Hàm: `new_deck, new_slide, copy_slide_shapes, drop_slides, dark_background, text, title, block, card, pill, arrow_right, picture, fitted_card, chain, timeline, number_card, table, fade, set_notes, notes_from_script`. Toạ độ tính bằng inch; lề trái/phải 0,5 in, tiêu đề ở y 0,42, nội dung từ y ≈ 1,4 đến ≤ 7,0.

## 5. Kịch bản chi tiết (`KICH_BAN_THUYET_TRINH.md`)

- Đầu file: **Thời lượng** (đọc đủ / bản rút gọn), **Mạch của phần này** (chuỗi câu hỏi → kết quả), **Mạch kiến thức** (chương nào nối chương nào).
- Mỗi slide `## Slide N: <tiêu đề>` (đúng số slide — notes lấy theo số này), các mục theo thứ tự, mục nào không có nội dung thật thì bỏ:
  **Nhắc bài cũ** (chương/mục cụ thể) · **Giải thích từ khó** (thuật ngữ in đậm + một câu lời thường) · **Lời nói** (trong ngoặc kép, khớp chữ trên slide) · **Tại sao …?** (cơ chế, phép tính từng bước, ghi số nào ước tính) · **Liên hệ thực tế** (địa phương / mạch thật của nhóm) · **Nhấn mạnh** (một câu chốt) · **Chuyển ý** (câu dẫn sang slide sau) · **Nếu bị hỏi "…":** (trả lời ngắn).
- Cuối file: **Câu hỏi có thể gặp** và **Lưu ý cho người trình bày** (số ước tính, chỗ slide khác tài liệu gốc, phần chưa kiểm chứng).
- Một ý chỉ giải thích ở một slide; slide khác nhắc lại thì trỏ về ("xem slide 3"). Khi chuyển ý giữa hai slide, xóa đoạn trùng ở slide cũ.

## 6. Lời nói (`LOI_NOI.md`)

- Tài liệu riêng, **không thay** kịch bản chi tiết (người dùng từng phải sửa lại khi bản cũ ghi đè kịch bản bằng lời nói).
- Văn nói liền mạch, mỗi slide 2–6 đoạn; không gạch đầu dòng, không bảng, không chữ đậm. Xưng "em"/"nhóm em", gọi "thầy cô và các bạn"; mở bằng "Thưa thầy cô và các bạn", kết bằng "Em xin hết phần trình bày của mình, cảm ơn thầy cô và các bạn đã lắng nghe."
- Đủ ý, không sơ sài: lồng sẵn câu trả lời "tại sao" quan trọng nhất của slide, có ví dụ thực tế. Câu ngắn, tránh câu dễ hiểu ngược (nói rõ điều kiện: "nếu chưa nén thì…").
- Đọc theo thứ tự thứ người nghe thấy trên slide ("Nhìn vào sơ đồ…", "Trên bản đồ…"); mỗi slide kết bằng một câu chuyển ý.
- Chỉ nói điều có nguồn; điều suy luận thì nói "theo em".

## 7. Khi sửa

- Người dùng nói "không sửa slide" (đã nộp) → chỉ sửa `.md` và notes: mở PPTX bản trước, thay notes slide liên quan, giữ nguyên hình (xem `release_v1140.py` ở thư mục mẫu).
- Sửa một slide thì chỉ đổi slide đó và các đoạn tương ứng trong ba file `.md`; ghi "Thay đổi" ở đầu `NOI_DUNG.md`.
- Mỗi lần giao: kiểm tra ba file `.md` và notes cùng số phiên bản, cùng số slide.
- Bài học mới về bố cục/lời nói: ghi thêm vào file này.
