---
name: wildlife-edit
description: Chọn góc, nhịp cắt, mốc lời và âm thanh cho phim thiên nhiên W hoặc đoạn giải thích D trong main-pipeline. Dùng khi lập cảnh, ra quyết định dựng hay duyệt. Không mở tập khi chỉ nghiên cứu.
---

# Dựng theo câu hỏi của người xem

Từ gốc main-pipeline, theo phạm vi trong [MASTER](../../../orchestrator/MASTER.md). Đọc `python pipeline.py style <id> --scope <scope> --lesson list` nếu cần danh mục, sau đó thay `list` bằng mã phù hợp. Mỗi bài chỉ in một tình huống. Dùng lệnh style không kèm bài để rà bảng shot. Chỉ mở [ghi chép gốc](../../../docs/wildlife-study.md) khi cần kiểm chứng hoặc sửa quy tắc.

1. Hỏi người xem còn thiếu thông tin gì. Quy mô dùng `scale`, vị trí tương đối dùng `distance`, góc bị che dùng `angle`, đuổi bắt dùng `pursuit`, kết quả dùng `release`. W đổi vùng dùng `region`. D giữ trục minh họa dùng `axis`, kiểm chứng dùng `evidence`. Chọn theo chức năng, có thể bỏ qua bài khi hình đã rõ.
2. Trước khi khóa lời, xác định cảnh bắt buộc và góc thay thế. Kiểm cùng nơi, loài, cá thể, hướng, trình tự và nguồn. Thiếu khung nối đáng tin thì kể tập tính chung, tách hai sự kiện hoặc nêu giới hạn. Phim mẫu chỉ dùng nghiên cứu.
3. Trong SPEC.md ghi phiên bản, hai mốc nguồn, câu hỏi, dấu hiệu trả lời, ý định về tiếng, ngoại lệ và cách thử. Với mỗi shot, ghi chuyển động và điểm kết vào `action`, thông tin mới ở điểm cắt vào `cut_reason`, mốc lời, nền và nhạc vào `sound`. Gắn `fact_id` cho luận cứ. Ưu tiên trọn hành vi hơn số giây trung vị. Chỉ căn chính xác sau khi có GenMax và nguồn thật.
4. Giữ quyết định sáng tạo trong hồ sơ chung. Dùng [bảng chuyển sang công cụ dựng](../../../docs/wildlife-study.md#timeline) cho EDL. W theo [CapCut](../../../docs/capcut.md), D theo [HyperFrames](../../../docs/edit.md). Giữ các việc cần làm tay có shot, mốc và kết quả mong muốn trong SPEC.md.
5. Khi có bản xem được, tắt tiếng để kiểm đường đi và kết cục, nghe riêng để tìm lời thừa và nền bị đứt, rồi xem đồng bộ. Thử thay một biến ở đoạn còn yếu. Ghi mốc, lỗi và kết quả thật vào hồ sơ duyệt. Chỉ cập nhật bài chung khi có bằng chứng, ghi lý do và điều kiện hoàn tác vào research/styles/changes.csv.
