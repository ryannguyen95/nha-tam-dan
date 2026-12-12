# Nhà Tam Dân — tiến độ thiết kế

**Version hiện tại: version7**

| Version | Ngày | Thay đổi |
|---|---|---|
| version1 | 2026-12-11 | Thiết kế đầu tiên; bố trí được làm lại trực tiếp trong v1 theo các bản phác của chủ nhà (chủ nhà yêu cầu sửa thẳng vào v1) |
| version2 | 2026-12-11 | Dãy WC 1.6 × 2 m + tủ âm tường 1 m giữa hai phòng ngủ 3.5 × 5 m, phòng khách 4.5 × 7 m, cửa trượt, hành lang vườn lộ thiên, bàn ăn 8 người + ghế băng, nhà 13.1 × 8.5 m = 111.35 m², ước tính 1.03–1.50 tỷ (`version2/cost-estimate.md`). Mặt bằng đã duyệt, massing clay xong (xem `version2/CHANGES.md`) |
| version3 | 2026-12-11 | Phòng khách + bếp nới thành 4.5 × 8.5 m, chiếm phần hành lang vườn phía sau; hành lang còn 8.6 m, bếp chữ U (xem `version3/CHANGES.md`). Mặt bằng đã duyệt |
| version4 | 2026-12-11 | Thêm góc bếp + bàn ăn (`s04b-kitchen-dining`). Bỏ video: mỗi góc 1 ảnh Blender + 1 ảnh AI, không còn khung đầu/cuối (xem `version4/CHANGES.md`) |
| version5 | 2026-12-12 | Cửa chính 3 cánh rộng 3.0 m nằm giữa tường phòng khách, bỏ mảng ốp đá xám; 2 cửa kính lối đi thu còn 3.0 m, bậu cao 0.5 m; cửa sổ bếp to hơn + tủ bếp trên; mặt bằng có bảng cửa và bảng tủ (xem `version5/CHANGES.md`) |
| version6 | 2026-12-12 | Thêm góc toàn cảnh từ cuối bếp ra cửa chính (`s09-overview-out`); skill thêm bước soi lỗi + kiểm tra đồng bộ giữa các view (xem `version6/CHANGES.md`) |
| version7 | 2026-12-12 | Chậu rửa dưới cửa sổ; tủ âm tường cửa kéo rộng 1,6 m cao 3,0 m, WC 1,6 × 1,7 m bố trí theo bản phác; thêm góc bàn làm việc nhìn ra cửa (`s12`) và góc tổng quát WC (`s13`) (xem `version7/CHANGES.md`) |

## Các bước (version hiện tại)

| # | Bước | Trạng thái | File chính | Ngày duyệt |
|---|---|---|---|---|
| 1 | Brief | chờ chủ nhà | `version2/01-brief/brief.md` (còn 3 câu hỏi mở), `version2/01-brief/refs/` | |
| 2 | Công năng & ý tưởng | chờ chủ nhà | theo `refs/layout-sketch-2.png` + `refs/bedroom-sketch.png` | |
| 3 | Mặt bằng | chờ chủ nhà | `version7/03-floorplan/plan-F1.png`, `areas.md`, `version7/house.json` | v7 đổi WC + tủ |
| 4 | Khối 3D (clay) | chờ chủ nhà | `version7/04-massing/` (cutaway, front, aerial, house.blend) | Mái chữ L ghép 2 mái 4 mái |
| 5 | Vật liệu & render | bỏ qua (chủ nhà quyết) | `version2/05-renders/` (materials.md, 8 ảnh) | Ngói xanh than, tường trắng ngà, chân đá chẻ; nội thất marble + gỗ óc chó theo 2 ảnh tham khảo |
| 6 | Danh sách góc & ảnh Blender | chờ chủ nhà | `version7/06-views/` (15 ảnh, `viewlist.md`) | Thêm góc bếp + bàn ăn và góc phòng khách nhìn ra cửa chính |
| 7 | Ảnh AI nội thất | chờ chủ nhà | `version7/07-stills/<id>.png` (15 ảnh, chỉ giữ bản đúng cuối cùng mỗi góc) | 8 ảnh đổi trong v7 đã soi |
| 8 | Bộ ảnh hoàn chỉnh | chờ chủ nhà | `version7/08-final/` (15 ảnh đánh số + `contact-sheet.jpg`) | |

Trạng thái: chưa làm · đang làm · chờ chủ nhà · đã duyệt · đang sửa · cũ (cần làm lại)

## Nhật ký quyết định
- 2026-12-11 — Công cụ: Blender 5.3.1 (headless, GPU Metal) + ffmpeg 9.1 + rsvg-convert; `house.json` của version hiện tại là nguồn sự thật duy nhất.
- 2026-12-11 — Phạm vi: chỉ khối nhà mới theo bản phác; nhà thờ cũ không thiết kế, chỉ dựng khối làm bối cảnh.
- 2026-12-11 — Phong cách: phòng khách tường trắng + cửa sổ kính khung đen chia ô; ngoại thất kiểu Nhật hiện đại, mái 4 mái ngói INARI tối, lam gỗ.
- 2026-12-11 — Luật version: mỗi yêu cầu sửa tạo `output/version<N+1>/`, không sửa version cũ. Ngoại lệ: các lần sửa bố trí hôm nay chủ nhà yêu cầu ghi thẳng vào version1.
- 2026-12-11 — **version2:** WC 1.6 × 2.8 m ×2 giữa hai phòng ngủ (cửa mở vào trong, không cửa sổ); phòng ngủ 4 × 5.6 m vách kính full tường; hành lang vườn lộ thiên, nắng từ trời; lối đi 2 tấm kính full tường; nhà 14.6 × 9.1 m = 132.9 m². version1 giữ để so sánh.
- 2026-12-11 — **version2 chỉnh:** WC 1.6 × 2 m + tủ âm tường 1 m; phòng ngủ 3.8 × 5 m, cửa trượt; cửa kính cuối lối đi; tủ rượu áp tường phải, 3 cửa sổ phòng khách nằm giữa tường mặt tiền và tủ rượu; nhà 14.2 × 8.5 m = 120.7 m².
- 2026-12-11 — **version2 chỉnh lần 2 (chủ nhà):** phòng ngủ về lại 4 × 5.6 m, WC giữ 1.6 × 2 m, tủ âm tường dài 1.6 m; hai lối đi dài ra (9.6 m, 14.6 m); phòng khách giữ bố trí, bếp sâu thêm 0.6 m; nhà 14.6 × 9.1 m = 132.9 m².
- 2026-12-11 — **version2 thu nhỏ để giảm chi phí (chủ nhà chốt):** ước tính 132.9 m² ≈ 1.15–1.65 tỷ (thô + hoàn thiện, chưa nội thất, chưa VAT). Phòng ngủ 3.5 × 5 m, phòng khách 4.5 × 7 m, tủ âm tường về 1 m; nhà 13.1 × 8.5 m = 111.35 m².
- 2026-12-11 — Bố trí tổng (bản phác 2): nhà 13 × 8.3 m = 107.9 m² (sau đó nới thành 13 × 9.1 m, xem dưới); phòng khách + bếp bên phải; lối đi nội bộ 1.2 m phía trước hai phòng ngủ; hành lang vườn 1.5 m phía sau chạy hết 13 m; nhà thờ lùi lên phía trước sân trống bên trái.
- 2026-12-11 — Hành lang vườn thông thẳng vào phòng khách qua khoảng 1.6 m sát phòng ngủ 2; **giữa bếp và hành lang là tường** (chủ nhà sửa).
- 2026-12-11 — Phòng ngủ theo bản phác phòng ngủ: cửa kính lớn 2.3 m ra hành lang, bàn làm việc sát kính, WC 1.5 × 2 m ở góc sau (có cửa sổ cao ra hành lang), giường đầu áp tường chung, tủ đồ góc trước; phòng 2 đối xứng để hai WC tựa lưng nhau.
- 2026-12-11 — Bản vẽ chỉ ghi "rộng × dài · diện tích" ở giữa mỗi phòng, không ghi số dọc theo tường (chủ nhà thấy rối).
- 2026-12-11 — **Mọi thứ ghi bằng tiếng Việt** (`house.json` → `language: "vi"`; brief, bảng diện tích, STATUS bằng tiếng Việt).
- 2026-12-11 — **Lối đi nội bộ nới từ 1.2 m lên 2 m** (chủ nhà sửa): dãy phòng ngủ + hành lang vườn lùi về sau 0.8 m, phòng khách + bếp sâu thêm thành 5 × 7.6 m. Nhà thành 13 × 9.1 m = 118.3 m² (vượt mục tiêu 100–110 m²).
- 2026-12-11 — Diện tích phòng có WC bên trong ghi theo **tổng rộng × dài** (vd 4 × 5.6 m = 22.4 m², gồm WC 3.0 m²) cho số cộng khớp; WC không cộng thêm vào tổng nhà.
- 2026-12-11 — **version4:** chủ nhà bỏ video, chỉ cần 1 ảnh cho mỗi góc. Thêm góc bếp + bàn ăn. Video tốn 60 credit/clip, ảnh 4K chỉ 3 credit. Prompt ảnh phải nói rõ keyframe chỉ là blockout và ghi kích thước thật (ảnh thử s03 v1 chép khối vuông, v2 phóng to phòng).
- 2026-12-12 — **version5:** chủ nhà đổi mặt tiền: cửa chính 3 cánh rộng 3.0 m, nằm giữa tường phòng khách; bỏ mảng ốp đá xám cạnh cửa; 2 cửa kính lối đi thôi chạy sát sàn, còn rộng 3.0 m, bậu 0.5 m, đỉnh kính ngang cửa chính.
- 2026-12-12 — Cửa sổ bếp 1.5 × 1.45 m (bậu 1.0 m), thêm tủ bếp trên 3.0 × 0.35 m treo 1.5–2.4 m. Mặt bằng từ nay ghi mã cửa + bảng kích thước cửa và tủ (chủ nhà muốn các bước sau làm đúng kích thước). Lưu ý: 2026-12-11 chủ nhà từng không muốn ghi số dọc tường; mã cửa + bảng bên cạnh giữ bản vẽ gọn.
- 2026-12-12 — Bước 7: prompt Gemini theo `refs/tone.png`. Bộ vật liệu chung ghi ở `house.json` → `design_ai`, vật liệu từng món ở `finish`. Sinh 2 ảnh mốc trước (s03-living, s01-facade), duyệt xong mới đính kèm cho các góc còn lại để mọi góc đồng nhất. Prompt: `version5/07-stills/prompts.md`.
- 2026-12-12 — Bước 7: đã sinh đủ 10 ảnh Gemini v1 (`version5/07-stills/<id>__v1.png`, `stills-sheet.jpg`, `review.md`). Chủ nhà duyệt 2 ảnh mốc rồi cho chạy hết.
- 2026-12-12 — **version6:** thêm góc toàn cảnh từ cuối bếp ra cửa chính. Chủ nhà chỉ ra ảnh s04b có "dư cửa" ở bếp: thật ra cửa kính 1.4 m nằm ở tường trái (chỉ thấy một dải hẹp), Gemini kéo nó ra tường sau. Skill: brief ghi rõ mỗi cửa nằm ở tường nào, thêm `ai_notes`, bước tự soi lỗi bằng `compare_still.sh`, và kiểm tra đồng bộ giữa các view bằng `--matrix`.

- 2026-12-12 — Bước 7/8: soi lại 11 ảnh, sinh lại s02/s03/s04/s04b (tủ trên sát trần, cửa dư, tủ cao bịa); dọn `07-stills` chỉ còn bản đúng cuối, dựng `08-final`. Gemini hết giới hạn ảnh nên s06/s07 chưa sửa lại.
- 2026-12-12 — s06 và s07 sinh lại bằng Gemini Pro (chat mới, đính kèm view + tone + ảnh mốc): ngoài cửa kính s06 là hành lang đá hở trời; s07 còn 3 cây và đầu hành lang ra ngoài. Bộ `08-final` đã cập nhật.
- 2026-12-12 — Dự toán: bảng khối lượng 8 nhóm, ~100 dòng, nhập đơn giá tự tính tổng (`version6/09-estimate/boq-data.js`, artifact https://claude.ai/artifact/QZ6wfntZqdhPsHtQHWVTXE). Khối lượng đo từ `house.json` v6; cột, điểm điện, điều hòa… ghi "tạm tính". Chờ chủ nhà điền đơn giá.
- 2026-12-12 — Artifact thành hồ sơ thiết kế 6 tab (Tổng quan, Mặt bằng, Khối 3D, Góc nhìn, Ảnh hoàn chỉnh, Dự toán), toàn tiếng Việt, xem được trên điện thoại và máy tính. Dựng bằng `build_showcase.py` vào `version6/10-showcase/`, cùng một link. Thêm góc `s10-passage-in` (lối đi nội bộ nhìn sang phòng khách), bộ ảnh cuối còn 12 ảnh.
- 2026-12-12 — Trang giới thiệu chuyển sang thiết kế "kiểu A" do chủ nhà làm trong Claude Design (một trang cuộn, hành trình 12 cảnh có thanh so sánh + chấm camera trên mặt bằng). Theme khoá, các lần cập nhật sau giữ nguyên (SKILL.md bước 9).
- 2026-12-12 — Thêm góc s11-sink-window (từ cửa hành lang vườn nhìn vào cửa sổ chậu rửa), ảnh Gemini Pro 2720×1530; bộ ảnh cuối còn 13 ảnh. Phóng to ảnh trên trang có nút ←/→, phím mũi tên và vuốt để duyệt hết (hành trình, khối 3D).
- 2026-12-12 — Tách hai trang riêng dùng chung một link: `index.html` (tự chọn) → `m.html` (app điện thoại 5 tab, thiết kế bởi Claude Design) hoặc `desktop.html`. Thêm PWA (manifest, service worker, icon). Đồng bộ font: số dạng lining (hết lỗi "1" giống "I"), dùng đủ độ đậm 500/600/700, một quy tắc chữ cho cả hai trang.
- 2026-12-12 — Showcase lên GitHub Pages (repo ryannguyen95/nha-tam-dan, https://ryannguyen95.github.io/nha-tam-dan/), PWA cài độc lập, deploy tự động bằng `deploy_pages.sh`.
- 2026-12-12 — GitHub Pages is the final and only delivery link; claude.ai artifact retired, no longer maintained (user decision)
- 2026-12-12 — **version7:** tủ âm tường 1,6 m, WC 1,6 × 1,7 m (chủ nhà chọn, không đổi diện tích nhà). Chủ nhà yêu cầu làm liền từ mặt bằng tới web showcase.
