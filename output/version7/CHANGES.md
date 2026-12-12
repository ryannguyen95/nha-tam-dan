# version7 — thay đổi so với version6

Chủ nhà yêu cầu ngày 2026-12-12: chậu rửa phải ở phía cửa sổ; làm lại khối WC và tủ âm tường (tủ rộng, cao gần full tường, cửa kéo);
bố trí WC theo bản phác; thêm góc từ bàn làm việc nhìn ra cửa phòng ngủ và góc tổng quát phòng WC.
Chủ nhà chốt: **tủ rộng 1,6 m, WC 1,6 × 1,7 m** (không đổi diện tích nhà).

## Thay đổi trong `house.json`
- Tủ âm tường 1 → 1,6 m, cao 3,0 m, 2 cánh cửa kéo; WC 2 → 1,7 m.
- WC: bồn cầu + tủ lavabo + tủ gương treo trên tường giáp tủ, vách kính và sen ở đầu kia; hai WC đối xứng tâm.
- Bếp: thêm chậu rửa, vòi (dưới cửa sổ) và bếp từ vào mô hình để ảnh AI không đặt sai.
- Camera mới `s12-desk-wardrobe`, `s13-wc` (cắt tường ở 2,3 m).

## Script
- `build_house.py`: đồ vật hình oval (`shape: round`), góc cắt ngang (`section`). `plan2d.py`: vẽ hình oval.

## Bước đã làm lại
- Mặt bằng, khối 3D, 15 góc Blender.
- Ảnh AI: sinh/sửa s03, s04, s04b, s11 (chậu rửa), s06, s07 (tủ), s12, s13 (mới). s01, s02, s03b, s05, s08, s09, s10 giữ từ version6.
- Bộ ảnh cuối 15 ảnh, dự toán cập nhật khối lượng, trang web.
