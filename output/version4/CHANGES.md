# version4 — thay đổi so với version3

Chủ nhà yêu cầu ngày 2026-12-11:
1. "Bước massing và keyframe thiếu góc nhìn để thấy khu bếp và bàn ăn, làm thêm giúp t."
2. "Hiện tại mình không cần generate video nữa, chỉ cần 1 hình ảnh cho mỗi góc thôi chứ không cần start và end nữa."

## Thay đổi trong `house.json`

- Thêm góc **`s04b-kitchen-dining`** (ống kính 20 mm, đứng gần tường TV nhìn chéo vào trong): bàn ăn 8 người, bệ bếp + quầy rượu, tủ lạnh, chậu rửa dưới cửa sổ, tủ bếp tường sau.
- Thêm góc **`s03b-living-out`** (ống kính 20 mm): đứng cạnh bàn ăn, nhìn ra cửa kính chính, theo ảnh tham khảo chủ nhà gửi ngày 2026-12-12.
- Bỏ `end` (khung cuối) ở mọi góc `s01`–`s08`. Mỗi góc giờ chỉ là 1 ảnh, vị trí máy giữ đúng khung đầu cũ.
- Mặt bằng, tường, cửa, đồ nội thất: **không đổi**.

## Các bước làm lại

- Bước 4: thêm ảnh clay `04-massing/s04b-kitchen-dining.png`. Các ảnh massing khác giữ nguyên vì hình khối không đổi.
- Bước 6: đổi tên thành "Danh sách góc & ảnh Blender" (`06-views/`). Chỉ hai góc `s04b-kitchen-dining` và `s03b-living-out` được render mới. 8 góc còn lại là khung `__start.png` của version3, chép sang và đổi tên thành `<id>.png`; vị trí máy giữ nguyên nên không cần render lại (chủ nhà dặn không chạy Blender lâu). Khung `__end`, `animatic.mp4`, `keyframes-sheet.png`, `shotlist.md` bỏ hẳn. Bảng tổng hợp mới: `views-sheet.png`.
- Bước 7: chuyển từ clip video sang **1 ảnh AI cho mỗi góc** (`07-stills/`). Clip `s01-facade.mp4` và ảnh thử phòng khách vẫn nằm ở `version3/07-clips/` và `version3/07-stills/`.
- Bước 8: đổi từ phim thành **bộ ảnh hoàn chỉnh**.
- Đã xóa trong version4 các bản sao `06-keyframes/`, `07-clips/`, `07-stills/` chép từ version3.
