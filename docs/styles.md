# Phong cách dựng · Phiên bản 2

Với W/D, dùng [bài theo cảnh v2.1](wildlife-study.md) cho hình, tiếng và cách triển khai theo trình dựng. Các số đo v2 bên dưới là dữ liệu đối chiếu.

Đọc [phân tích 12 MP4](local-style.md) và [mở trình xem theo mốc](../research/styles/review.html) trước khi chọn nhịp. Bản 2 bổ sung hai cách đặt chữ JP, cách chuyển từ địa lý sang hành vi W và cách dùng chung một bố cục 2D qua nhiều ý D. Phần dưới lưu quan sát trực tuyến của đợt 1 và các gợi ý ban đầu. Khi có khác biệt, dùng bằng chứng tại máy cho đúng video và đúng chức năng.

**Chọn theo câu hỏi của cảnh.** Khi cần biết *ở đâu*, mở rộng khung hoặc dùng bản đồ. Khi cần biết *chuyện gì sắp xảy ra*, cho thấy vị trí tương đối của các chủ thể. Khi cần biết *vì sao*, đổi sang sơ đồ nếu cảnh quay không thể giải thích. Khi cần biết *điều gì đã thay đổi*, trở lại một vật hoặc không gian từng xuất hiện.

## Bằng chứng đến đâu

Ngày 14/12/2026, đã đối chiếu 15 dòng video ở mỗi tab A Wildlife 4K và B Manga 45–67, cộng hai video Wild Meridian và một của BBC Earth. Trong 33 mô tả công khai, chương trình nhận diện được 15 danh sách mốc chương. Xem [bảng đối chiếu](../research/styles/chapters.csv). Cột source dùng chữ cái tên tab và số hàng. Cột sampled_at ghi mốc hình xem trực tiếp, để trống nếu chỉ có dữ liệu API.

Bảy video được xem ở một số mốc, không xem trọn phim hoặc đo mix âm thanh. Các mốc gần đúng theo đồng hồ trình phát. Khung giống cảnh quay chưa xác nhận được xuất xứ. Phụ đề tự bật có thể thuộc trình phát. Số view dùng để chọn mẫu, chưa chứng minh thủ pháp nào gây ra hiệu quả.

| Nguồn và mốc xem | Quan sát hình | Quyết định cho pipeline |
|---|---|---|
| [BBC Earth · 02:07–02:08](https://www.youtube.com/watch?v=el4CQj-TCbA&t=127s) | Cận đầu rắn sát nền đất. Sang cảnh rộng thấy kỳ nhông, rắn xuất hiện trong cùng khung. | Giữ khung quan hệ trước khi cắt nhanh. Nếu footage chỉ có từng con riêng rẽ, không dựng thành một cuộc gặp được ghi nhận. |
| [Wild Meridian · 02:01–02:16](https://www.youtube.com/watch?v=i94Sd25s7gE&t=121s) | Cảnh trên cao và lời mời đăng ký, nền tối ở 02:06, bản đồ có đường sông và tựa chương ở 02:11, trở về địa hình nhìn từ trên ở 02:16. | Giữ liên hệ hình học bản đồ – địa hình. Để lời mời đăng ký sau khi khán giả đã nhận được một câu trả lời. Không mở bản đồ ở mọi chương. |
| [Ali Wildlife Hunt · 00:18–00:22](https://www.youtube.com/watch?v=0ilC6ccFmgw&t=18s) | Thân cây với hốc tối ở giữa, rồi nhìn từ trong hốc thấy hai con cú. | Dùng đường viền hoặc cửa vào để chuyển quy mô. Kiểm tra tính xác thực riêng trước khi mô tả tổ hoặc hành vi. |
| [Nature’s Tether · 00:39–00:44](https://www.youtube.com/watch?v=D2OtEbuzx9M&t=39s) | Hình hành động gần mặt nước, sau đó toàn thân con vật di chuyển trên cạn. Trang có nhãn AI. | Dùng sự đổi môi trường để đặt câu hỏi mới. Không lấy đoạn này làm bằng chứng tập tính, không suy diễn hai ảnh là cùng một cá thể. |
| [ApexMorph · mở đầu](https://www.youtube.com/watch?v=Tm8PtCTt2j8&t=2s) và [03:46–03:53](https://www.youtube.com/watch?v=Tm8PtCTt2j8&t=226s) | Khoảng giây 2 có orca minh họa, tiếp đến góc nhìn từ trên mặt biển, giây 9 là hình so sánh, giây 24 trở lại một cá thể. 03:48 thấy ba thẻ, hai ô còn ẩn. 03:53 hình vẽ mới chiếm gần trọn chiều ngang. | Chọn một câu hỏi cho mỗi đồ họa. Thay thẻ ẩn bằng chỉ báo ngắn trên đường tiến trình nếu cần. Trở lại cảnh quan sát sau khi giải thích. |
| [他人の人生 · 00:59–01:07](https://www.youtube.com/watch?v=W9P7inkrLmU&t=59s) | Nhân vật ở bếp với ô chữ dọc bên trái, chuyển sang xưởng có người làm việc với ô chữ bên phải, sau đó xưởng vắng với máy được phủ. | Chụp lại một địa điểm qua hai trạng thái. Dùng thay đổi trong vật dụng để kể hệ quả. Chỉ đổi vị trí chữ khi trọng tâm tranh đổi. |
| [コマノトビラ · 10:25–10:27](https://www.youtube.com/watch?v=AVsJf1c7t7U&t=625s) | Góc qua vai thấy sổ và ngày ghi. Sau đó một người khác ngồi bên chồng hồ sơ. | Đặt vật chứng trước phản ứng. Giữ ngày tháng đủ lâu để đọc trên điện thoại. |

[BBC Earth kể về quá trình dựng](https://www.bbcearth.com/news/snakes-and-iguanas-as-wed-never-seen-them-before) cho biết ekip điều chỉnh câu chuyện sau khi xem tư liệu, phối nhạc với hành động và tiết chế lời bình. Đây là lời kể của đoàn phim. Mọi đề xuất âm thanh dưới đây cần nghe thử trên bản dựng riêng.

## Ba hướng phối hợp

### W · Hành trình địa lý, câu chuyện ở tầm mắt con vật

**Cấu trúc.** Chọn một biến môi trường xuyên phim. Theo mùa khi có tư liệu cùng nơi ở nhiều thời điểm. Theo không gian khi xác minh được nơi quay của các sinh cảnh nối tiếp. [Okavango](https://www.youtube.com/watch?v=i94Sd25s7gE) và [Congo](https://www.youtube.com/watch?v=IuGcj8ZS5Hw) có trung vị chương ở phần giữa lần lượt 10 phút 28 giây và 11 phút 46 giây. Bản 100 phút có thể thử mở 90 giây, 9 chương trung bình 10 phút 40 giây và kết 150 giây. Giữ thời lượng linh hoạt theo hành vi.

**Nhịp thử trong 60 giây.** 0–8 giây đưa dấu hiệu lạ vào khung. 8–20 giây cho thấy chủ thể và địa hình. 20–40 giây giữ hành động chính. 40–52 giây cho thấy hệ quả. 52–60 giây trả về không gian và âm nền. Có thể chỉ cần ba cú máy. Nếu hành động đang diễn ra, dời điểm cắt. Không cắt ngang để kịp nhịp nhạc.

**Cách giao việc.** Khi tìm stock ghi riêng clip toàn cảnh, clip cùng khung, đoạn hành vi liên tục và cảnh hệ quả. Thiếu cảnh cùng sự kiện thì chuyển lời sang giải thích chung. HyperFrames dựng bản đồ từ dữ liệu đúng địa lý, nối nét sông với hình dạng thực ở cảnh kế. Thử đưa tiếng môi trường cảnh sau vào trước hình 0,4–1 giây khi hợp không gian. Tránh lạm dụng âm thanh động vật sai loài và âm thanh gây hiểu nhầm.

### D · Từ bất ngờ đến bằng chứng

**Cấu trúc.** Dùng ngoại lệ nếu có trường hợp trái dự đoán. Dùng cơ chế nếu có điều khó nhìn thấy. Dùng đối chiếu nếu nhiều loài trả lời được cùng một câu hỏi. Mẫu ApexMorph có 6 mốc, trong đó 01:37 vào trường hợp đầu và 08:05 quay lại câu hỏi chung. Trung vị chương giữa là 121,5 giây. Một tập 15–20 phút cần thêm bằng chứng hoặc ngoại lệ, tránh kéo dài mở bài.

**Nhịp thử trong 30 giây.** 0–5 giây là hành vi quan sát được. 5–10 giây đặt một câu hỏi. 10–19 giây Lemo minh họa một biến như khoảng cách. 19–27 giây quay lại đúng dấu hiệu trên footage. 27–30 giây nêu câu trả lời ban đầu. Nếu khán giả hiểu ngay bằng cảnh thật, bỏ đoạn vẽ. Thử chuyển thật → vẽ bằng cùng hướng chuyển động và cùng điểm nhìn. Không lấy thương hiệu, bố cục thẻ hay hình nhân vật từ video mẫu.

**Kiểm định.** HyperFrames quản lý nhịp chuyển và chữ. Lemo chỉ tạo đoạn giải thích 2D. Dùng một nhãn chính, nêu khi hình không theo tỷ lệ. Hạ nhạc trước lời giải thích rồi trả lại âm môi trường khi về cảnh quan sát. Không dùng hình minh họa làm chứng cứ cho tuyên bố khoa học.

### JP · Một chi tiết thay cho lời giải thích dài

Áp dụng [JP v3](edit.md#jp-v3) cho sản xuất. Lấy bong bóng thoại làm chính, giải thích ngắn bằng đồ họa khi có phép tính hoặc mốc trùng. Các ví dụ v2 dưới đây làm căn cứ chọn nhịp.

**Cấu trúc.** Hai mẫu manga có 8 mốc và vào chương tiếp theo lần lượt ở 00:59 và 01:00. Trung vị chương giữa là 153,5 và 114,5 giây. Chọn chuyện đời thường, hai lựa chọn đối chiếu hoặc một công việc bị bỏ qua. Mở bằng một hệ quả cụ thể, đặt chi tiết có thể nhận ra lần hai và đổi góc khi người xem biết thêm điều gì.

**Nhịp thử trong 24 giây.** 0–6 giây toàn cảnh sinh hoạt. 6–11 giây cận bằng chứng có ngày hoặc số. 11–16 giây giữ người nghe. 16–24 giây trở lại bối cảnh với một thay đổi có nghĩa. Dùng một âm thanh của vật dụng để nối tranh. Chỉ đặt ô chữ dọc vào khoảng trống đã dành sẵn. Kiểm cả phiên bản bật phụ đề YouTube để tránh che số.

## Cách áp dụng và cải thiện

1. Chạy `python pipeline.py style w01`, thay mã theo tập. Lệnh chỉ đọc hướng dựng và bảng shot. Chọn một biến thể theo chất lượng nguồn, ghi vào SPEC.md trước preview. Nếu dùng hai hướng, giải thích chức năng riêng của mỗi hướng.
2. Khi có shots.csv, lệnh tính trung vị độ dài shot dự kiến theo chương, đánh dấu chuỗi ít nhất 5 shot dài bằng nhau, ít nhất 3 shot cùng tài sản hoặc dòng thiếu hành động, lý do cắt, âm thanh. Đây là tín hiệu xem lại. Không tự thay thời gian hay biến trung vị chương thành độ dài cú máy.
3. Xem bản thử một lượt tắt tiếng để kiểm không gian và ý nghĩa. Nghe riêng tiếng để phát hiện câu giải thích thừa. Xem cả hai và ghi rõ mốc khán giả nhận ra câu trả lời. Khi có thể, đối chiếu hai phiên bản chỉ đổi một yếu tố, ví dụ đặt bản đồ trước hoặc sau lần đầu thấy chủ thể.
4. Dùng nhận xét duyệt thật và dữ liệu Studio đúng mốc sau khi người dùng đăng. Ghi thay đổi ở [nhật ký](../research/styles/changes.csv). Một lần rơi giữ chân chỉ gợi câu hỏi. Kiểm lại trên tập khác trước khi nâng thành quy tắc chung. Mỗi lần cập nhật ghi phiên bản cũ, quy tắc mới, dữ liệu ủng hộ và điều kiện quay lại.
5. Mở rộng bằng mốc xem trực tiếp ở video khác của cùng kênh, gồm cả video có kết quả trung bình. Dữ liệu API chỉ cập nhật chương. Phân tích chi tiết độ dài cú máy và âm thanh cần bản video được phép phân tích cùng mốc nghe xem kiểm lại. Không dùng clip tham khảo làm tài sản dựng.

**Cách đọc dữ liệu.** `starts_s` là mốc bắt đầu chương theo giây từ mô tả, dãy bắt đầu ở 0 và tăng dần. `median_inner_s` là trung vị chênh lệch giữa các mốc liên tiếp sau mốc 0, loại phần mở và phần cuối. Giá trị trống nghĩa là chưa đo được. `python -X utf8 -m orchestrator.chapters` làm mới bảng từ danh sách ID ở [references.csv](../research/styles/references.csv). Mốc hình xem tay được giữ riêng. Không có cập nhật trọng số của GPT trong quy trình này.
