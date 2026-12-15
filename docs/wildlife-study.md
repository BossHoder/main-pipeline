# Học dựng phim thiên nhiên · W/D v2.1

**15/12/2026** · Tám bài từ sáu phim tại máy. [Skill điều phối](../.agents/skills/wildlife-edit/SKILL.md) chọn bài theo điều người xem còn thiếu. [Thư viện](../orchestrator/wildlife.json) giữ mỗi bài một lần, kèm hướng áp dụng riêng cho W hoặc D. Đây là hướng dẫn dùng lại trong dự án. Chưa đánh giá hiệu quả trên tập mới.

| Muốn làm gì | Lệnh đọc riêng |
|---|---|
| Xem các bài áp dụng được cho W | `python pipeline.py style w01 --scope benchmark --lesson list` |
| Giữ nhịp truy đuổi | `python pipeline.py style w01 --scope benchmark --lesson pursuit` |
| Trở lại bằng chứng sau minh họa | `python pipeline.py style d01 --scope pilot --lesson evidence` |

## Quan sát tại máy

Mỗi dòng là một cụm cảnh 16 giây. Đối chiếu [mốc đã đo](../research/styles/events.csv) và [cửa sổ âm thanh](../research/styles/windows.csv) với 8 hình cách nhau 2 giây và nghe 16 giây liên tục từ bản mix từng đoạn. Tổng cộng 64 hình và 128 giây tiếng. Liên kết mở đúng phim trong trình xem, tua theo mốc ở bảng. Không suy ra tốc độ phát, thiết bị, đường máy chính xác hay nguồn gốc âm thanh từ mẫu thưa. VideoAnalyzer chạy trên đoạn thu nhỏ không tiếng, trả motion_type là unknown và bỏ sót một số góc. Dùng hình gốc lấy mẫu để đối chiếu thay đổi bố cục. Các nhóm dưới đây mô tả điều thấy và nghe được, các bài trong CLI là giả thuyết để thử.

| Bài và mốc | Subject · chủ thể | Subject Motion · diễn biến | Scene · bối cảnh và lớp chữ | Spatial Framing · cỡ và vị trí | Camera · điểm nhìn | Tiếng và lời |
|---|---|---|---|---|---|---|
| [scale](../research/styles/review.html#hunt) 00:00–00:16 | Đàn linh dương đầu bò | Đàn trải rộng, một con cúi ăn | Đồng cỏ, logo BBC | Rất rộng → đàn rõ ở tiền cảnh → cận đầu và cỏ | Cao rồi thấp gần tầm cỏ, hậu cảnh mờ | Lời từ số lượng sang thức ăn và khoáng chất, nhạc nhẹ liên tục |
| [distance](../research/styles/review.html#chase) 02:03–02:19 | Rắn và kỳ nhông non | Một con tiến gần, con kia gần như giữ vị trí | Nền đất sỏi, logo BBC | Hai cận riêng → khung chung có khoảng cách → đặc tả mắt | Tầm đất rồi nhìn chéo xuống, trở lại sát mặt | Giọng giải thích khả năng phát hiện chuyển động, có khoảng ngắt trên nền trầm |
| [pursuit](../research/styles/review.html#chase) 02:51–03:07 | Kỳ nhông và nhiều rắn | Chạy qua bãi trống, các đường đuổi cắt nhau | Cát và đá tối, logo BBC | Từ gần chủ thể đến khung rộng có nhiều đường đi | Tầm thấp, có nhòe chuyển động, sau đó thấy nhiều địa hình | Không nghe lời, các tiếng trầm rời chuyển thành nhịp dồn |
| [release](../research/styles/review.html#chase) 03:41–03:57 | Kỳ nhông trên đá | Leo qua khe, xuất hiện cạnh con khác | Vách đá, trời sáng, logo BBC | Khe tối → đường viền trên đỉnh → cận hai con | Góc sát mặt đá rồi ngang thân, nền trời tách chủ thể | Nhạc dâng rồi rút rõ, nền nhỏ còn lại trước câu kết |
| [angle](../research/styles/review.html#sea) 01:27–01:43 | Nhóm cá heo | Dồn về bờ, nước bắn che thân rồi lộ đội hình | Mép bùn, nước, logo BBC | Bọt nước chiếm khung → thấy nhiều thân cùng bờ | Ngang mặt nước rồi cao nhìn xuống | Lời giải thích sóng, khoảng nhạc và tiếng nước nổi lên, lời trở lại nói hệ quả |
| [region](../research/styles/review.html#forest) 45:48–46:04 | Tán rừng, bản đồ và sông | Lá nhường chỗ cho đường sông và điểm vùng | Rừng, tựa chương và nhãn trên bản đồ | Vòm cây → toàn bản đồ → khúc sông rộng | Ngước lên, góc đồ họa phẳng, rồi nhìn từ trên | Tiếng kêu và nền rừng rút xuống, nhạc nối rồi nền mở lại, không nghe lời trong mẫu |
| [axis](../research/styles/review.html#whale) 00:12–00:28 | Orca, vật mang theo và thuyền | Thả vật, lùi, hướng về phía thuyền | Mặt nước vẽ, thẻ nhận dạng và chữ nhấn | Chính diện → tương quan với thuyền → cận vật → trở lại trục ngang | Góc đồ họa chính diện và cắt ngang mặt nước | Giọng nối hành động theo thứ tự, nhạc duy trì dưới câu kể |
| [evidence](../research/styles/review.html#deep) 00:32–00:48 | Tàu, máy quay, xác bò và cá mập | Từ giả định đến bố trí quan sát rồi chủ thể hiện trong vùng sáng | Biển và đáy tối, chú thích nguồn, lớp đếm | Toàn mặt nước → sơ đồ máy và vật thể → khung tối → minh họa | Góc ngang sơ đồ rồi góc được chú thích là máy nghiên cứu | Lời có nhịp chờ trước khi gọi tên và đếm. Không dùng con số trong minh họa làm nguồn khoa học |

**Điểm đáng thử.** Trong chase, hai cửa sổ 02:30–03:00 và 03:00–03:30 đều có 6 mốc đổi hình ước tính, tỷ lệ phát hiện giọng 0%. Trung vị âm lượng tức thời lần lượt −32,0 và −18,1 LUFS. Đoạn nghe 02:51–03:07 cho thấy nhịp gõ thay đổi. Hãy thử giữ nguyên cut và thay diễn biến nhạc trước. Số mốc bằng nhau chưa chứng minh nhịp cắt hoàn toàn giống nhau. Mức đo là toàn bản mix.

Chưa có mẫu Nat Geo hoàn chỉnh trong kho. Khi có phim do chủ kênh cung cấp, chọn đoạn cùng chức năng và một phản ví dụ. Đo tại máy, lấy ít mẫu, ghi khác biệt có timecode trước khi đổi bài chung. Không gán quan sát của BBC Earth, Wild Meridian hoặc ApexMorph cho Nat Geo.

## Timeline

**Dùng chung quyết định, tách cách thực hiện.** Giữ `shots.csv` và SPEC.md cho ý định, `edit_decisions.json` cho nguồn, giọng, nhạc, hiệu ứng và lớp hình. EDL từ [timeline.py](../orchestrator/timeline.py) cung cấp mốc hình đã căn. Khi chuyển trình dựng, cần đọc cả quyết định và EDL cùng phiên bản vì phần chapters riêng lẻ thiếu lịch tiếng và overlay.

| Ý định chung | W qua [CapCut CLI](capcut.md) | D qua [HyperFrames](edit.md) |
|---|---|---|
| Theo hành động đến kết quả | Cut thẳng trên Wildlife, giữ shot ID, source in/out và speed. Ghi hòa cảnh cần làm tay | Dựng tay theo mốc chương của EDL, giữ trục qua đoạn 2D |
| Để nền tiếp tục qua cut | Tiếng clip mặc định tắt. Dùng audio.sfx riêng trên Ambience hoặc bật clip_volume theo shot sau khi nghe. Tránh nhân đôi | Đặt tiếng riêng theo mốc thật, kiểm lớp video trùng tiếng |
| Rút nhạc trước lời kết | GenMax giữ nguyên segment. Music nhận âm lượng và fade. Ducking động hoặc chuyển nhiều bài cần bản phối sẵn hay chỉnh Desktop | Căn đường âm lượng theo giọng thật, nghe lại ở mối nối |
| Giữ bản đồ hoặc chú thích độc lập | Overlay Graphics trên footage gốc, kiểm alpha và vị trí trong Desktop | Đặt minh họa đúng mốc, tách nhãn mô phỏng và nguồn |

**Khi nối Premiere MCP sau này.** Chưa có bộ chuyển được kiểm chứng. Kiểm tra công cụ MCP thực tế trước khi ghi. Dùng shot, asset, SHA-256 và fps của EDL làm điểm đối chiếu. Source in/out là giây tại nguồn. Start/end là khung toàn phim theo khoảng [start, end), local_start chỉ tính trong chương. Giữ số hữu tỷ đến khi đổi sang đơn vị của trình dựng. Tách vai trò track hình, đồ họa, giọng, nhạc, môi trường. Chuyển riêng mức tiếng gốc theo shot và tọa độ lớp hình của CapCut nếu có. Không giả định hai ứng dụng dùng cùng thang âm lượng hoặc tọa độ.

Thử trong sequence tạm khi có lệnh tích hợp. Đọc ngược số khung, thứ tự, nguồn, tốc độ, vị trí, đoạn âm chồng và fade. Liệt kê phần chưa chuyển được theo shot và mốc thời gian. Giữ nguyên hợp đồng hiện tại đến khi có kiểm chứng và lệnh đổi. Với W, chủ kênh vẫn xuất trên Desktop.
