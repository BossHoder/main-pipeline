# W · Dựng bằng CapCut CLI và xuất thủ công

Codex tìm ứng viên khi đã nhận lệnh sản xuất, chọn đúng đoạn, lập EDL và dựng draft có thể sửa. Chủ kênh tải stock, làm GenMax, duyệt trên CapCut Desktop và tự xuất MP4. FFmpeg và ffprobe phục vụ kiểm tra. HyperFrames chỉ làm đồ họa rời khi cần. JP và D giữ nguyên quy trình.

## Chuẩn bị

- Giữ nguyên [vòng kiểm nguồn, quyền và duyệt](controls.md). Sau supply mới đến benchmark 60 giây, hai chương 15–25 phút và episode 90–120 phút. Dùng đúng mã và `--scope` trong mọi lệnh.
- Kiểm tra `python pipeline.py doctor`. Bản đã thử là capcut-cli 0.39.1, Node trên PATH và ffprobe. Đây là công cụ độc lập. Kiểm lại vòng mở, lưu và mở lại sau khi đổi phiên bản Desktop hoặc CLI.
- Kho draft nằm tại `<media>/edit/capcut` theo contract của đúng lượt trên D hoặc UNC. CapCut CLI sao chép nguồn vào draft. Tính cả bản sao, cache, bản giữ, MP4 và dự phòng trước khi nhận lô. Lệnh dựng kiểm thêm dung lượng cho bản sao. Không dùng proxy làm nguồn xuất.
- Dùng thư mục này làm nơi lưu dự án của CapCut Desktop nếu muốn thấy trong danh sách dự án. Ưu tiên project trống do chính Desktop tạo trên máy khi cần tương thích phiên bản mới. Chỉ dùng tên đơn giản như `W01_B01`. Đóng Desktop trước khi CLI ghi. Không sửa kho mặc định trên C, không ép ghi hoặc dùng project đã có nội dung.

## Quyết định dựng

Trong `artifacts/edit_decisions.json`, đặt `render_runtime` bằng `ffmpeg` để qua enum của OpenMontage và `metadata.editor` bằng `capcut-cli`. Giá trị runtime thực trong contract và next là `capcut-cli`. Không gọi FFmpeg để dựng nền hoặc xuất thay chủ kênh.

Ví dụ phần metadata, thay mã Q01 bằng shot thực và đặt âm lượng theo nguồn đã nghe.

```json
{
  "editor": "capcut-cli",
  "capcut": {
    "revision": "v1",
    "clip_volume": {"Q01": 0.25}
  }
}
```

- Đặt cut chính theo đúng thứ tự shots.csv, mỗi id bằng shot. Dùng in_seconds, out_seconds tại nguồn và speed cho phát lại. Căn độ dài theo khung hình 30 fps, giữ khoảng nguồn trong phần đã duyệt. Tất cả chương dùng chung mốc toàn phim. Xem lại hướng chuyển động, nhịp cắt, tỉ lệ khung, SAR và màu SDR.
- Tiếng gốc footage mặc định tắt để tránh lẫn tiếng chưa duyệt. Bật riêng từng shot bằng clip_volume từ 0 đến 1. Đặt giọng trong audio.narration.segments theo lịch GenMax. Đặt nhạc trong audio.music với volume, fade_in_seconds, fade_out_seconds. Nhạc phát từ đầu, dùng bản mix dài nếu có nhiều bài. audio.sfx nhận ambience hoặc hiệu ứng riêng với asset_id, start_seconds và volume. Kiểm lại phần nhạc và hiệu ứng cuối phim vì phần vượt timeline được cắt.
- Dùng overlays cho ảnh hoặc video đồ họa toàn khung có opacity, position.x và y theo hệ tọa độ CapCut từ −1 đến 1, tâm là 0,0. Âm thanh của overlay tắt. Xuất sẵn chuyển động vào asset nếu cần, kiểm alpha trên Desktop. Đoạn chồng được xếp thêm track.
- Bản tự động dùng cắt thẳng. Hòa cảnh, ducking động và chỉnh màu chuyên biệt thực hiện trên Desktop hoặc chuẩn bị lớp riêng. Phụ đề giữ ở publish/final.srt. Nếu chỉnh tay thay đổi thời lượng, thứ tự, nguồn hay nội dung đã duyệt, cập nhật hồ sơ liên quan và duyệt lại trước khi nhận phim.

## Từ EDL đến draft

Ví dụ cho W01 benchmark sau khi đã hoàn thành assets. Codex chạy từng bước, chỉ tiếp tục khi đúng checkpoint.

1. Chạy `python pipeline.py edl w01 --scope benchmark`. Kiểm tra EDL và đặc tả cùng mã `edl-*.capcut.json`. Hoàn thành checkpoint edit theo [mục 4](controls.md#4-checkpoint-và-duyệt). Khi next trả compose và capcut.status bằng build-draft mới được tạo draft.
2. Chạy `python pipeline.py capcut-project w01 --scope benchmark --check` rồi bỏ `--check` để dựng mới. Với một project trống được Desktop tạo sẵn trong kho trên, thêm `--into W01_B01` ở cả hai lệnh. CLI giữ tên và đăng ký có sẵn. Nếu có Timelines/project.json thì dùng timeline đang được chọn. Không chạy đồng thời hai phương án.
3. CLI kiểm đặc tả, tạo draft, đồng bộ tốc độ, chạy lint, đọc lại số khung, mốc nguồn, track, volume và SHA-256 của media. Giữ biên nhận `edl-*.handoff.json` trong artifacts. Chạy lại cùng EDL giữ nguyên chỉnh sửa. Sau khi đã tạo, `--check` đối chiếu timeline và byte media với EDL. Nếu CLI dừng giữa chừng, giữ thư mục cũ để kiểm tra. Dùng project trống khác nếu chưa có biên nhận. Muốn thay bản đã bàn giao, đổi revision và duyệt lại edit.
4. Chạy `python pipeline.py next w01 --scope benchmark`. Khi capcut.status là owner-export, báo rõ project, số khung và đường dẫn output cho chủ kênh. Đây là bản làm việc. Dùng Desktop mở, kiểm tra hình, tiếng, tốc độ, đồ họa, các mối nối, lưu rồi mở lại. Nếu Desktop từ chối template mặc định, dùng project trống của chính Desktop với `--into` trên phiên bản dựng mới. Không xác nhận tương thích chỉ dựa vào lint.
5. Chủ kênh tự xuất MP4 UHD 3840×2160, 30 fps, stereo 48 kHz tới `<media>/renders/final.mp4`. Khi next báo verify-export, chạy `python pipeline.py master w01 --scope benchmark`. Kiểm hash, hình, âm và các mục nghiệm thu. Thêm dòng review.csv có stage capcut và version bằng SHA-256 của MP4, ghi xác nhận mở lại, bản đã xuất và thay đổi tay. Chỉ ghi OK sau kiểm thật. Lưu render-log.txt, REVIEW.md, chi phí và phụ đề. Hoàn tất compose và duyệt theo [mục 5](controls.md#5-timeline-và-bản-giao).

Trường delivery của next vẫn quyết định nghiệm thu. Draft và sự hiện diện của MP4 chưa đủ để chuyển sang lượt tiếp theo.
