---
name: bao-giai-phap
description: >-
  Báo giải pháp khi khách / đại lý nhắn muốn đổi tính năng một sản phẩm đã giao (firmware, thiết bị, phần
  mềm): phân tích yêu cầu, chỉ ra chỗ yêu cầu tự mâu thuẫn bằng ví dụ cụ thể, soạn tin nhắn trả lời khách,
  làm PDF phương án trung lập khi khách chưa chốt, khách chốt rồi mới sửa code + tài liệu + PDF giao khách.
  Dùng khi người dùng gửi ảnh chat / tin nhắn khách kèm "báo giải pháp", "khách muốn sửa ...", "làm PDF
  phương án cho khách", "cứu tôi, khách đòi ...", hoặc cần render một file .md thành PDF đẹp có logo.
---

# Báo giải pháp cho khách

> **Bắt buộc:** tuân theo [GLOBAL_RULES.md](../GLOBAL_RULES.md). Ngoài dự án TMT thì theo cấu trúc
> workspace của `structured-workspace` (mục *Đầu ra và phiên bản*). **Trong repo TMT (`D:\TMT\...`) không
> dùng skill này**: repo đó có skill riêng `solution-brief-pdf` (cùng quy trình, mẫu TMT Electronic).

Rút ra từ ca hộp khóa điện thoại (25/11/2026), khách đổi ý qua 4 vòng:
mã nhiễu đổi 10 giây → "cho dùng lại nhiều lần" → "đổi mỗi 1 giờ, nhớ 100 dãy" → PDF 3 phương án → khách
bỏ hết, chốt "mọi dãy nhiễu đều dùng được, không giới hạn thời gian". Mỗi vòng code trước khi hỏi rõ là
một lần làm lại firmware + PDF.

## 1. Đọc yêu cầu, đừng làm theo chữ

1. Đọc tin khách (ảnh chat), code bản khách đang chạy, tài liệu / PDF bản trước, lịch sử git của dự án.
2. Tách **mục đích thật** (vd "bé không mở được hộp") khỏi **cách khách đề xuất** (vd "mã nhiễu dùng
   nhiều lần"). Nếu cách đề xuất triệt tiêu mục đích, nói thẳng bằng một ví dụ "người nhìn trộm bấm gì
   → kết quả", không nói lý thuyết bảo mật.
3. Thông số mơ hồ ("đổi mỗi 1h", "lưu 100 mẫu") gắn được vào nhiều đối tượng (mã thật / dãy nhiễu /
   danh sách) → **nhắc lại bằng bảng ví dụ "Lúc | Bấm | Kết quả" và hỏi xác nhận trước khi code**.
4. Người dùng hỏi kiểu "vậy thì khác gì ...?" là đang cần câu trả lời thẳng: cái gì còn tác dụng, cái gì
   mất, rồi một hướng xử lý. Không liệt kê dài.

## 2. Khách chưa chốt → PDF phương án, KHÔNG code

File `phuong-an-<chu-de>.md` → PDF (mục 5). Khung:

```markdown
# <Chủ đề>: các phương án
<Sản phẩm> · v<X.Y.Z> (chờ chốt) · <YYYY-MM-DD> · <Đơn vị>
## Yêu cầu                    ← nhắc lại đúng lời khách, 2-3 câu
## Cách hoạt động chung       ← phần các phương án giống nhau
## Câu cần khách chốt: ...    ← bảng dòng thời gian: Lúc | Bấm | A | B | C (cùng một chuỗi thao tác)
## So sánh                    ← dễ dùng / an toàn / nhiều người dùng
## Khách cần chốt             ← danh sách câu hỏi đóng
## Giới hạn cần biết          ← giới hạn chung, nói thẳng
```

- **Trung lập**: không mục "Đề xuất của <đơn vị>", không cột "đề xuất" (người dùng yêu cầu bỏ). Khuyến
  nghị nếu có thì nói riêng với người dùng trong chat.
- Luôn để khách có lối chọn "không giới hạn gì" nếu đó là điều khách từng đòi: ca hộp khóa khách đã chọn
  đúng lối đó, bỏ cả A/B/C.

## 3. Khách chốt một lựa chọn kém an toàn → làm theo, nhưng ghi giới hạn bằng chữ

Khách là người trả tiền; việc của mình là để lại dấu vết là đã cảnh báo:
- Soạn sẵn tin nhắn trả lời khách (xưng "em / chị" theo giọng chat của người dùng): xác nhận làm theo ý
  khách + **một** câu lưu ý hệ quả bằng ví dụ + cách khắc phục khách tự làm được (vd đổi mã trên web).
- Ghi đúng lưu ý đó vào mục "Lưu ý khi dùng" của tài liệu sản phẩm và hướng dẫn sử dụng.
- Bỏ hẳn code / giao diện / tài liệu của các phương án không chọn (danh sách, nút xóa, khung giờ...):
  để thừa là nguồn hỏi đáp và lỗi về sau.

## 4. Sửa sản phẩm

1. **Version mới, folder mới** (MINOR khi đổi hành vi); bản khách đang chạy giữ nguyên. Bump mọi chuỗi
   version (header, log khởi động, màn hình, file build, tên tài liệu).
2. Sửa code; cập nhật bộ tự kiểm (selftest / unit test) theo hành vi mới; thời gian dài thì giả lập
   bằng cách lùi mốc thời gian, không chờ thật.
3. Build mọi target; có file giao khách sinh tự động (vd `.ino` bỏ khối test) thì sinh lại và
   compile-check chính file đó.
4. Grep tên biến / khóa lưu trữ / endpoint của phương án cũ để chắc đã gỡ sạch (ca hộp khóa: sót
   `codeLoop()` trong `loop()` làm build lỗi).
5. Cập nhật tài liệu: tài liệu sản phẩm `.md` (nguồn PDF), hướng dẫn sử dụng, sơ đồ đấu dây / bảng phím.

## 5. Render PDF

```bash
python D:/Personal-Skills/bao-giai-phap/scripts/render_brief_pdf.py <file>.md \
    --brand "Tên đơn vị" --logo <logo.png> [-o out.pdf] [--keep-html] [--wait-ms 20000]
```

- Chỉ cần Python chuẩn + Edge/Chrome (tự dò, `--browser` nếu khác). Không `--logo` thì không logo /
  watermark; không `--brand` thì chân trang trái trống.
- Markdown hỗ trợ: `#` (1 lần) + dòng meta ngay dưới (version trong dòng meta thành header trang 2+),
  `##`/`###`, `-`/`1.` (dòng thụt vào là nối ý), bảng `|`, ```` ```mermaid ````, `**đậm**`, `*nghiêng*`,
  `` `code` ``, `\*`.
- **Mở PDF ra xem từng trang trước khi báo xong** (Read file PDF): vỡ bố cục, sơ đồ báo lỗi đỏ, chữ tràn,
  ô sơ đồ chỉ hiện mã nút (vd "W") là lỗi.

### Bẫy đã gặp

- Mermaid tải từ CDN lúc render → cần Internet. Sơ đồ lỗi (offline / sai cú pháp) thì script dừng với mã
  lỗi và in câu lỗi, không xuất PDF. PDF cũ bị xóa trước khi in nên không có chuyện báo OK với bản cũ.
- **Không có danh sách lồng**: `  - ý phụ` thụt vào bị nối vào mục cha. Cần cấp 2 thì dùng bảng hoặc `###`.
- Xóa một dòng mermaid có định nghĩa nút (`W[Sai: đếm lần sai]`) mà dòng khác còn dùng `W` → ô hiện
  chữ "W". Sửa xong sơ đồ phải xem lại ảnh.
- Thanh màu trước `h2` phải vẽ bằng `::before` inline; `border-left` + `break-after: avoid` để lại vệt
  "-" ở chân trang trước.
- Sơ đồ to bị cắt / trống → tăng `--wait-ms`; sơ đồ quá cao → `flowchart LR` hoặc rút bớt nút.

## 6. Nội dung giao khách

- Viết cho người dùng cuối: câu ngắn, ví dụ số cụ thể (mã 2468: bấm 93 2468 51 #), bảng "Bấm gì → Kết quả".
- Không ghi tên file, đường dẫn, lệnh test / Serial, tên task, host nội bộ, giá nhập.
- Giới hạn của giải pháp phải nằm trong "Lưu ý khi dùng".

## Đầu ra và phiên bản

- Ngoài TMT: nguồn `.md` ở `documents/<chu-de>/`, PDF giao khách copy sang
  `versions/documents/<chu-de>/v<X.Y.Z>/` (bắt đầu `1.0.0`; sửa chữ PATCH, đổi phương án / hành vi MINOR),
  không sửa trong `versions/`. Firmware theo quy tắc firmware của `structured-workspace`.
- Dự án đã có quy ước riêng (folder `v<X.Y.Z>/docs/`) thì theo dự án đó.
- Ghi work log sau mỗi lần sửa (theo GLOBAL_RULES).
