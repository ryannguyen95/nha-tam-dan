# version5 — thay đổi so với version4

Chủ nhà yêu cầu ngày 2026-12-12: "Cửa chính ra vào phải có 3 lớp kính, rộng hơn hiện tại. 2 cái cửa phía sau thì nhỏ hơn hiện tại, không cần full tường, tường lên tới tầm đầu gối rồi mới tới kính", kèm một ảnh AI tham khảo (không đúng tỉ lệ, chỉ để lấy ý).

## Thay đổi trong `house.json` (tường mặt tiền)

| Cửa | version4 | version5 |
|---|---|---|
| Cửa kính chính (phòng khách) | rộng 2.4 m, 2 cánh, x 9.6 → 12.0 | **rộng 3.0 m, 3 cánh** 1.0 m, cao 2.7 m, **nằm giữa tường phòng khách** (x 9.35 → 12.35), hai bên là trụ tường 0.75 m |
| 2 cửa kính lối đi nội bộ | rộng 3.8 m, sát sàn (bậu 0.05 m), cao 2.7 m, 3 ô | **rộng 3.0 m, bậu 0.5 m (ngang đầu gối)**, cao 2.2 m, đỉnh kính 2.7 m ngang đầu cửa chính, **4 ô**; giữ nguyên tâm cửa |
| Tam cấp | x 9.3 → 12.3 | x 9.35 → 12.35, thẳng cửa chính |
| Mảng ốp đá xám cạnh cửa chính (`stone_accent`, 1.2 × 3.65 m) | có | **bỏ** (chủ nhà thấy không cần thiết) |

| Cửa sổ bếp (S6, trên chậu rửa) | 1.4 × 1.2 m, bậu 1.1 m | **1.5 × 1.45 m, bậu 1.0 m** (đỉnh kính 2.45 m) |
| Tủ bếp trên | không có | **thêm** dọc tường sau: dài 3.0 m, sâu 0.35 m, treo từ 1.5 m tới 2.4 m |

- Bản vẽ mặt bằng có thêm **mã cửa (C1…, S1…), bảng cửa và bảng tủ & thiết bị** (dài × sâu × cao, cách sàn), ghi cả trong `areas.md` (chủ nhà yêu cầu ngày 2026-12-12).
- Góc `s02-entry` dời vào giữa cửa chính mới (x 10.85).
- Phòng, tường, đồ nội thất và các cửa khác: không đổi.

## Các bước làm lại

- Bước 3: `03-floorplan/` (plan-F1, areas.md).
- Bước 4: `04-massing/` (_front, _aerial, v00-exterior, cutaway-F1, s04b-kitchen-dining, house.blend).
- Bước 6: render lại cả 10 ảnh `06-views/`.
- Bước 7: sinh lại `07-stills/briefs.md`. Ảnh Gemini v1 và review của chúng vẫn ở `version4/07-stills/`; version5 chỉ giữ `refs/`.
