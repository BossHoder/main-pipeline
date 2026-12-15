# Đo nhịp dựng trên bản tham khảo

Lô 14/12/2026 có 12 MP4 hoàn chỉnh. Không tính hai file .part thiếu tiếng và có thể thiếu khung hình. Một file trùng ID Okavango. Tên bản Iguana không chứa ID, đối chiếu tiêu đề, thời lượng 267 giây và hình với mẫu BBC đã xem. Tất cả 12 tiêu đề, kênh và thời lượng được đối chiếu bằng YouTube Data API. Phân tích tại máy, không gửi video lên dịch vụ. Các bản tải xuống ở 720p, 1080p hoặc 1440p. Chữ 4K trong tiêu đề không xác nhận chất lượng tải về.

## Cách đọc

- [measures.csv](measures.csv) có một dòng mỗi phim. frames là số mẫu ở 6 Hz. FFmpeg giải mã toàn thời lượng thành YUV420P 128×72. Dùng CPU hoặc tăng tốc phần cứng. Lô này dùng CUDA cho Okavango, QSV cho 5.700 giây đầu Congo và CPU cho phần sau cùng các phim khác. Nội suy khác nhau có thể làm lệch vài mốc. Không suy diễn tiêu cự hay xuất xứ footage từ hình nhỏ.
- [events.csv](events.csv) ghi giây đổi hình khả dĩ. Với JP, BBC và D, tìm chênh lệch luma và màu so với chuyển động lân cận. Với JP đòi hỏi phần giữa thay đổi đáng kể để giảm nhiễu chữ. Với D hạ ngưỡng vì nhiều nền tối. Gom các đỉnh sát nhau. Với Wild Meridian, hòa cảnh chiếm ưu thế tại các đoạn kiểm. Đo độ gần của hình giữa với trung bình hai hình cách nó ±0,5 giây, giữ đỉnh trong vùng ±1 giây. Cách này bỏ sót nhiều cắt thẳng. Cảnh lia nhanh, tối dần và đồ họa lớn cũng có thể tạo mốc giả. Không so số đếm giữa các bộ dò như cùng một chuẩn.
- q25, median và q75 tính trên khoảng giữa mốc liên tiếp, tính bằng giây. first_60 chỉ lấy cặp trong phút đầu. body bỏ phút đầu và 30 giây cuối. sensitive_median và strict_median nhân ngưỡng cường độ và độ phủ với 0,85 và 1,15. Kiểm độ nhạy không thay cho đối chiếu thủ công.
- [windows.csv](windows.csv) ghi từng cửa sổ 30 giây, cuối phim có thể ngắn hơn. LUFS tích hợp và LRA toàn bản đo bằng FFmpeg ebur128 trên luồng gốc. Trong cửa sổ dùng trung vị M lấy mỗi 100 ms, bỏ giá trị không xác định. Phần đuôi Hunting từ khoảng 39:44 có mẫu M không xác định, kiểm lại bằng volumedetect thấy sát sàn đo. Không dùng để đặt mức bản xuất.
- Silero VAD 6.3 chạy ONNX cục bộ trên âm mono 16 kHz, khung 32 ms. speech_pct đếm tỷ lệ khung có xác suất giọng trên 0,5. Tiếng động vật, nhạc, hội thoại và nhiễu có thể gây sai. Đây là phát hiện giọng tự động, chưa nghe duyệt, chưa chép lời, chưa tách nhạc và hiệu ứng. [maps.csv](maps.csv) đo từ 5 giây trước đến 15 giây sau mốc chương công khai, trừ mốc 0.
- [repeats.csv](repeats.csv) đối chiếu độ sáng của hình nhỏ có bố cục tương tự trong cùng phim W, cách nhau hơn 60 giây. Giữ các chuỗi có nhiều mốc một giây gần nhau và sai lệch trung bình dưới 4 mức sáng ở từng mẫu. Đây là ứng viên kiểm lại, không xác nhận nguồn gốc hay toàn bộ đoạn giống hệt.
- [watch.json](watch.json) ghi các mốc chọn bằng mắt sau khi xem chuỗi khung rải đầu, giữa, cuối và chi tiết một số đoạn. Mốc có thể sớm hơn hành động vài giây để thấy ngữ cảnh. Trình xem dùng URL tương đối, giữ file gốc trong mp4. Thư mục .cache chỉ chứa trung gian. Không cần cache để xem kết quả.

## Tái đo cùng lô khi cần

Chạy từ main-pipeline, Python có NumPy, FFmpeg và ffprobe. Lệnh local_media dùng CPU nếu không có tăng tốc. Mô hình chỉ cần khi đo lại giọng. Có thể trích silero_vad/data/silero_vad_16k_sequence.onnx từ wheel silero-vad==6.3 vào research/styles/.cache, giữ nguyên đường dẫn trong wheel. Python của OpenMontage đã có onnxruntime. Không cần tải lại khi chỉ đọc báo cáo.

```powershell
python -X utf8 -m orchestrator.local_media cpu 3
python -X utf8 -m orchestrator.style_audio
& ../OpenMontage/.venv/Scripts/python.exe -X utf8 -m orchestrator.style_voice
python -X utf8 -m orchestrator.style_review
python -X utf8 -m orchestrator.style_repeats
```

Bảng đo là ảnh chụp của lô này. Nếu đổi lô cần cập nhật IDS, quy tắc phân nhóm, watch.json, tiêu đề trang và các kết luận theo lần đo mới. Không tự thay quy tắc từ một chỉ số.
