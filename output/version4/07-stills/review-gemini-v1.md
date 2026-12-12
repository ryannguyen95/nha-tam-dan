# Review ảnh Gemini v1 so với thiết kế (2026-12-12)

Chủ nhà tạo 9 ảnh bằng Gemini từ 9 ảnh Blender trong `06-views/` (thiếu `s03b-living-out`), kèm 1 ảnh tham khảo tông màu. Ảnh: `<id>__gemini-v1.png`. Ảnh so cạnh nhau (trái Blender, phải Gemini): `compare-<id>.png`.

Nội thất và tông màu: đạt. Bên dưới chỉ ghi chỗ **sai bố cục** so với `house.json`.

| Góc | Mức | Sai ở đâu | Thiết kế đúng |
|---|---|---|---|
| s01-facade | Nhẹ | Mái thành ngói bitum (shingle) xám. Mất chân đá tối dưới dãy cửa sổ bên trái | Ngói phẳng xanh than; chân đá chẻ tối chạy hết mặt tiền |
| s02-entry | Đạt | Bố cục trong nhà khớp: bàn ăn trái, bếp + tủ lạnh sau, sofa chữ L phải, 3 cửa sổ tường phải | — |
| s03-living | Nhẹ | Giá ly treo thành hộp gỗ trơn, không có ly. Cửa sổ thứ 3 bị rèm che gần hết | Giá ly gỗ treo trên bệ bếp, có ly rượu. 3 cửa sổ 1.2 m, bậu cao 0.45 m |
| s04-tv-dining | Trung bình | Cuối lối đi nội bộ có thêm **cửa gỗ** sau cửa kính. Bàn ăn ngắn, ít ghế | Cuối lối đi là cửa kính 1.4 m ra ngoài, không có cửa gỗ. Bàn ăn 1.6 × 0.8 m, 8 ghế |
| s04b-kitchen-dining | **Nặng** | (1) **Tủ lạnh** dời sang góc trái tường sau. (2) Tường sau thành dãy **tủ cao kịch trần** (tủ lạnh, lam gỗ, tủ rượu kính); mặt bếp chỉ còn khoảng 1.2 m. (3) Bàn ăn **6 ghế** thay vì 8. (4) Giá ly treo thành **máy hút mùi / hộp đèn** | (1) Tủ lạnh 0.7 × 0.7 m ở **bên phải**, giữa bệ bếp và chậu rửa, sát tường phải. (2) Tường sau là **tủ bếp dưới dài 3 m** (cao 0.9 m). (3) Bàn 1.6 × 0.8 m, 3 ghế mỗi bên + 1 ghế mỗi đầu. (4) Giá ly treo có ly |
| s05-passage | **Nặng** | Ngoài vách kính bên trái thành **sân trong** có cỏ, nhìn thấy một phòng khách có TV. Cửa phòng ngủ thành cửa gỗ mở quay | Ngoài vách kính là **sân trước** và nhà thờ cũ, không có sân trong. Cửa phòng ngủ là **cửa trượt** 0.95 m |
| s06-bedroom | Trung bình | Vách kính chỉ còn **2 cánh**. Hành lang vườn thành **ban công có lan can** | Vách kính 3.25 m chia **3 cánh**. Ngoài là hành lang vườn lộ thiên **ngang cao độ sàn**, không lan can |
| s07-corridor | Trung bình | Sau vách kính bên trái là **phòng khách** (TV, sofa, tranh) | Sau vách kính là **phòng ngủ** (giường, bàn làm việc) |
| s08-aerial | Nhẹ | Mái thành ngói bitum xám (giống s01) | Ngói phẳng xanh than |

Các lỗi chung:
- Ảnh Gemini chỉ 1344 × 756, thấp hơn ảnh Blender 1920 × 1080. Muốn in hoặc trình chiếu lớn thì cần upscale.
- Gemini không biết tên công năng của từng phòng, nên đoán sai thứ nằm sau kính (s05, s07). Prompt cần ghi rõ sau mỗi vách kính là gì.

## Câu bổ sung vào prompt cho lần sau (mỗi góc 1 câu, tiếng Anh)

- s04b: `The refrigerator stands on the RIGHT, between the peninsula and the sink window, against the right wall. The back wall has only LOW base cabinets 3 m long with a worktop, no tall cabinets. Dining table seats 8: three chairs per long side plus one at each end. The box hanging above the peninsula is an open wooden wine-glass rack with glasses hanging under it, not a range hood.`
- s05: `Outside the glass wall on the left is the FRONT YARD with a small old single-storey house; there is no courtyard and no other room visible. The bedroom doors on the right are flush SLIDING doors.`
- s06: `The glass wall has THREE equal panels. Outside is an open-air garden corridor at the same floor level, with planters and a plain wall; no railing, no balcony.`
- s07: `Behind the glass walls on the left are BEDROOMS (bed, desk), not a living room.`
- s04: `At the far end of the hallway is a single glass door to the outside, no wooden door. Dining table seats 8.`
- s01, s08: `dark navy flat roof tiles, not asphalt shingles; dark split-stone base along the whole front wall.`
- s03: `the hanging box above the counter is a wooden wine-glass rack with wine glasses hanging under it.`
