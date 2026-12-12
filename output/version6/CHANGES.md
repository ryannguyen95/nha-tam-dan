# version6 — thay đổi so với version5

Chủ nhà yêu cầu ngày 2026-12-12: thêm 1 góc nhìn tổng thể từ cuối phòng bếp ra tới cửa phòng khách (từ trong ra ngoài).

## Thay đổi trong `house.json`

- Thêm camera `s09-overview-out` (lens 20, từ [9.4, 8.25, 2.0] tới [11.0, 0.0, 1.85]): đứng cuối khu bếp, nhìn xuyên bàn ăn + phòng khách ra cửa chính 3 tấm kính.
- Thêm `ai_notes` cho `s04b-kitchen-dining` và `s03-living` (tủ bếp trên treo 1.5–2.4 m; tường sau bếp không có cửa) để prompt Gemini không vẽ sai.
- Mặt bằng, mô hình, 10 view cũ **không đổi**.

## Bước đã làm lại

- Bước 6: render thêm `06-views/s09-overview-out.png`, cập nhật `viewlist.md` và `views-sheet.png` (11 view).
- Bước 7: 10 ảnh Gemini v1 của version5 vẫn đúng với thiết kế nên giữ lại làm gốc (`__v1.png`); sinh thêm ảnh cho view mới và chỉnh các lỗi nhỏ tìm được khi soi lại.

## Bổ sung 2026-12-12 (vẫn trong version6)

- Thêm camera `s10-passage-in` (lens 20, từ [0.5, 1.0, 2.0] tới [11.0, 1.7, 1.75]): đứng cuối lối đi nội bộ nhìn sang phòng khách, kèm `ai_notes` (không vẽ TV, kệ TV, bậc tam cấp vì không thấy từ góc này).
- Render `06-views/s10-passage-in.png`, sinh ảnh AI bằng Gemini Pro, bộ `08-final` còn 12 ảnh.
- Thêm `09-estimate/` (bảng dự toán).
