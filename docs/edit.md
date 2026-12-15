# Đạo diễn và dựng bằng HyperFrames và CapCut CLI

Áp dụng [quy tắc v3](controls.md) trước các hướng dẫn bên dưới. Dựng JP/D theo HTML viết tay và kiểm thuộc tính từ EDL. W theo [quy trình CapCut CLI](capcut.md), đồ họa riêng khi cần. Không dùng phép chuyển tự động từ cut của OpenMontage.

[Hướng dựng v2 theo mẫu MP4](local-style.md) bổ sung cách chọn khoảng nghỉ và tần suất đổi hình. Các ví dụ thời lượng dưới đây là phương án ước lượng riêng. Với D, 3–5 đoạn chỉ là phương án phối footage, có thể dùng nhiều cảnh giải thích hơn khi cần. Với W, ví dụ 500 lượt đặt cảnh chỉ đúng khi thật sự đạt trung bình 12 giây.

Dùng [thư viện phong cách](styles.md) để chọn cách dựng theo mục đích từng cảnh. Lệnh `python pipeline.py style <id>` chỉ đọc, kể cả khi tập chưa mở.

Mọi con số dưới đây là điểm xuất phát cho bản thử. Ghi lại thay đổi sau khi nghe giọng thật. Thời lượng lẫn âm thanh thuộc một timeline chung. Dựng thử theo chương, chỉ render lại phần thay đổi.

## JP v3

**Bong bóng thoại là cách kể chính.** Mốc thử theo thời lượng là 60% thoại trong bóng, 20% đồ họa giải thích, 10% dải dưới và 10% tranh không lời. Đây là điểm xuất phát. Ghi ngoại lệ trong SPEC.md theo nội dung và thời gian đọc. Khi có nhiều lớp, tính mỗi khoảng một lần theo chức năng chính.

1. **Trước khi vẽ** · Mỗi lượt hình ghi vai, hướng nhìn, khoảng dành cho chữ, thứ tự hiện, vật cần thấy và đoạn cần im. Trong prompt chỉ định vùng nền thoáng cạnh người nói, giữ mắt, tay và vật chứng ở vùng khác. Tranh gốc sạch chữ và bóng. Dựng lớp thoại riêng bằng HTML/SVG trong HyperFrames.
2. **Đối thoại** · Bóng nền ngà, viền mực, đuôi hướng về người nói. Với giọng ngoài khung, hướng ra cạnh tương ứng và dùng dấu vai nếu dễ nhầm. Tiếng Nhật dọc đọc từ trên xuống, cột phải trước. Giữ cụm nghĩa, dấu câu, giờ và đơn vị. Dùng số ngang trong đồ họa. Tách trang hoặc dùng bóng ngang cho câu dài. Hình bầu cho thoại thường, răng cưa cho tiếng bật bất ngờ. Chỉ dùng bóng suy nghĩ khi có độc thoại. Bật theo giọng thật, có thể đổi lời nhiều lần trên một tranh.
3. **Giải thích** · Chọn một câu hỏi cụ thể. Dùng lịch chung trục cho các ca, đánh dấu lúc trùng hẹn. Với tiền, ghi đơn vị, cùng kỳ so sánh, tách lương và phụ cấp theo facts.csv. Lộ phép tính trước kết quả, giữ đủ lâu rồi cắt về hậu quả. Không thêm giả định để làm phép tính gọn hơn.
4. **Dải dưới và im lặng** · Dành dải cho lời kể, trích dẫn hoặc lúc bóng sẽ che thông tin. Không chép cùng lời lên hai lớp. Giữ SRT đầy đủ riêng. Rút lớp thoại ở nhịp phản ứng và cuối cảnh, giữ chữ trên đạo cụ.
5. **Rà bản dựng** · Tắt tiếng ở 360 px để thử thứ tự đọc, phân vai, số tiền và mốc giờ. Xem lại có tiếng để rà điểm đổi trang, khoảng nghỉ và lời đã duyệt. Tránh chữ quá nhỏ, đuôi trỏ nhầm, bóng bám vào người đã ra khỏi khung và đồ họa chiếm mặt. So với bản trước bằng cùng âm thanh khi có thể.

### Nhịp tranh tĩnh

- 0–30 giây cho người xem thấy một việc đang xảy ra, tuổi hoặc hoàn cảnh và một lựa chọn. Trong 2 phút đầu cho thấy chi phí của một ngày bình thường. Sau đó mỗi chương phải thay đổi điều nhân vật có thể làm. Kết thúc bằng một hành động cho thấy hậu quả.
- Khóa hình nhân vật, tuổi, tóc, áo, tay cầm đồ, vị trí cửa, trục nhìn, màu theo thời điểm. Tạo tranh sạch chữ bằng ImageGen, giữ khoảng trống. Đặt chữ Nhật và số tiền trong HyperFrames với font có glyph tiếng Nhật, kiểm tra số, đơn vị và ngắt dòng. Rà cả màn hình nhỏ.
- Ví dụ nhịp 18 giây để kiểm kỹ thuật sau này. Giữ toàn cảnh 4 giây, cắt cận đồ vật 3 giây khi người nói nhắc tới, giữ phản ứng người nghe 5 giây, để giọng câu tiếp theo vào trước hình 0,25 giây, chuyển sang khung đôi 6 giây. Nếu vật chứng có số, cho đọc trọn số trước khi lộ phản ứng. Không cần vẽ lại cả căn phòng để đổi một cỡ cảnh.
- Thay đổi hình có lý do sau khoảng 4–9 giây, xen khung tĩnh lâu hơn cho thoại khó. Đổi góc, lộ ô tranh theo thứ tự đọc, cắt theo âm thanh, chỉ đẩy máy 3–6% khi đổi trọng tâm. 22 phút ở trung bình 7 giây là khoảng 189 nhịp hình. Lập danh sách tranh gốc và các crop riêng, tránh coi 189 nhịp là 189 ảnh mới. Không làm méo mặt, giả cử động miệng hay phóng thu liên tục.
- Short Drama lo xung đột, nhịp thay đổi và kiểm liên tục. Fiction Prose Style lo giọng từng người. Đọc đầy đủ PROSE_PREFERENCES trước khi viết. Kiểm cách xưng hô và cách đọc tiếng Nhật, không ép quy tắc văn Anh vào thoại Nhật. Tách giả định hư cấu khỏi số liệu thật, nêu nguồn và kỳ tính.

## W · Phim thiên nhiên 4K

- Cấu trúc thử 100 phút bằng 8 chương trung bình 12 phút 30 giây, đã tính mở và kết. Mỗi chương có một thay đổi môi trường, một hành vi thấy được và một câu nối. Lập bản đồ địa điểm và mùa trước khi viết lời. Mốc chương bám diễn biến thật.
- Mở bằng hành vi trong môi trường cụ thể, sau đó mới cho thấy quy mô. Luân phiên toàn địa hình → trung loài → chi tiết → hệ quả → không gian mới. Để hành vi hoàn tất ngay cả khi dài hơn nhạc. Tạo khoảng thở 15–40 giây có âm nền hiện trường khi hình tự kể được. Cắt khi chuyển động khớp hướng. Hạn chế bảng chữ, dành đồ họa cho định vị và tên loài.
- 100 phút với trung bình 12 giây/cú cần khoảng 500 lượt đặt cảnh. Trước khi khóa lời, đo tổng thời lượng độc nhất dùng được theo chương, trừ phần trùng khoảng vào/ra của cùng clip. Nếu thiếu, đổi phạm vi câu chuyện. Không lặp vòng hay ghép cảnh từ nhiều vùng thành diễn biến của một cá thể.
- Với bitrate giả định 60 Mb/s, bản xuất 120 phút chiếm khoảng 54 GB thập phân. Nếu nguồn 100 Mb/s dài gấp đôi bản này thì riêng nguồn khoảng 180 GB. Còn proxy, cache và các chương trung gian. Đo bitrate mẫu, tính `GB = Mb/s × giây / 8000` và so với dung lượng trống thực trước khi tải. Làm từng W. Chỉ di chuyển kho gốc sang ổ khác khi đã thống nhất vị trí.
- Duyệt proxy 1080p. Ráp lại từ nguồn UHD, xác nhận 3840×2160, cadence của phần lớn nguồn, chế độ màu và crop còn đủ điểm ảnh. Dùng HyperFrames cho bản đồ, tiêu đề, chú thích và đoạn cần compositing. CapCut CLI ghép các chương theo mốc toàn phim, tách track hình, giọng, nhạc và âm nền. Tính thêm dung lượng bản sao media trong draft. Chủ kênh tự xuất trên CapCut Desktop từ nguồn UHD. Đo mẫu 60 giây trước khi ngoại suy.

## D · Tài liệu động vật có hình giải thích

- Giây 0–20 nêu một quan sát có vẻ mâu thuẫn. Đến phút 2 cho xem bằng chứng và hai cách giải thích. Phút 2–7 đi vào cơ chế. Phút 7–12 kiểm tra trên trường hợp khác. Phần còn lại trả lời ngoại lệ và quay lại quan sát ban đầu. Rút hoặc mở rộng theo dữ liệu.
- Lemo-Opuscar chỉ phụ trách đoạn minh họa. Chọn ngôn ngữ hình khi đề tài đã có thật. Gợi ý `hardcore-info` cho mặt cắt nét, `flat-space-explainer` cho thay đổi tỷ lệ 2D. Xem [thư viện](https://lemomo-ai.github.io/lemo-opuscar/). Đọc STYLE.md, viết TREATMENT.md trước khi xem demo và theo hướng dẫn trong thư viện. Tạo từng đoạn riêng tại `edit/lemo/<slug>` bằng đường dẫn tuyệt đối. Xuất đoạn không lời, cùng fps, đưa vào tài sản của HyperFrames. Không bật TTS của Lemo.
- Thử 3–5 đoạn, mỗi đoạn 8–18 giây, một câu hỏi mỗi đoạn. Từ khung thật cắt sang đường bao tương ứng, hiện một quan hệ nhân quả, giữ nhãn để đọc, trở về footage có dấu hiệu vừa giải thích. Không dùng sơ đồ để khẳng định chuyện chưa quan sát. Ghi chú hình mô phỏng, tỷ lệ, độ bất định, nguồn và đơn vị. Nhạc hạ trước phần giải thích, giữ âm môi trường liền mạch.
- Hình không cần 4K theo cấu hình hiện tại. Tránh đặt text trực tiếp lên vùng mắt và chi tiết cần so sánh. Thử ở 360 px và trên màn hình lớn.

## Hợp đồng dựng và nghiệm thu

Riêng dự án HyperFrames, trước khi gửi thư mục để người dùng chỉnh hoặc tự xuất MP4, Codex chạy [kiểm tra HyperFrames desktop](controls.md#5-timeline-và-bản-giao) bằng `hf-project` cho từng thư mục sẽ giao. Giữ cả ba tệp JSON ở cùng cấp với `index.html` khi sao lưu, phục hồi hay đóng gói.

1. Sau khi có lệnh làm tập, đọc skill HyperFrames và các mục motion, format, sound, review. Dùng launcher từ thư mục dự án, kiểm tra memory, doctor và usage trước khi thiết kế. Tra registry trước khi viết hiệu ứng. Lập SPEC.md gồm fps, timebase, vùng an toàn, bố cục, cue âm thanh và mốc khung hình. Lưu lịch sử trước khi sửa dự án cũ.
2. Trong `edit/hyperframes/<chapter>`, dùng index.html làm composition gốc, mỗi cảnh trong compositions, giữ media/font cục bộ dưới assets. Mỗi clip có id, data-start, data-duration, data-track-index. Tạo timeline GSAP paused, đăng ký window.__timelines theo composition id. Chuyển động trên phần tử con, seek được tại mọi frame. Audio phải có id. Tránh timer, truy xuất mạng khi render và random không có seed. Vùng nội dung 90%, chữ quan trọng 80%.
3. Căn trục theo file tiếng thực, thêm khoảng không lời bằng gap hoặc mốc hình đã khóa. Chuyển từng mốc tuyệt đối thành `round(ms × fps / 1000)`. Dùng hiệu của hai mốc để tính số khung từng đoạn. Kiểm phụ đề và thời gian nghỉ theo tai. Không co giọng để đủ số phút. Một nguồn âm thanh trên mỗi vai, tắt tiếng video nếu đã có track rời. Kiểm rõ thoại, không clipping, ambience không đổi phòng khi cắt. Đo loudness, peak và thử loa điện thoại.
4. Chọn mẫu sau khi được phép sản xuất. JP có thoại, phản ứng và số. W có chuyển cảnh, chuyển chương và đoạn chi tiết chuyển động nhanh. D có chuyển thật → 2D → thật. Chạy check --json, snapshot --review và lập REVIEW.md. Kiểm ở đầu, cuối, giữa chuyển động, mối nối, tràn chữ và lỗi ánh nhìn. Mở preview trước bản xuất. Ghi timecode, lỗi, cách sửa, phiên bản kiểm lại trong review.csv.
5. Bản cuối kiểm frame, audio lệch, mất tiếng, đen hình, cảnh lặp, phát âm, địa lý và bản quyền. `master` giải mã, đối chiếu frame, PTS hai đầu, đo loudness, peak và đánh dấu các đoạn cần xem. Cần duyệt mọi điểm nối, lời và cảm nhận nghe nhìn trên đúng bản. Đọc phụ đề, nghe xem bản thật, so tiêu đề với 30 giây đầu, kiểm chapter và thumbnail. Gói đăng ở publish gồm metadata, SRT, ảnh, nguồn và ghi công. Không tự đăng.
