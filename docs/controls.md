# Điều phối v3 · Hướng dẫn dùng sau kiểm toán

Dùng [bảng tình trạng](remediation.md) để phân biệt phần đã kiểm bằng mã và phần chờ tư liệu thật. Mẫu nghiên cứu là v2. Hướng dựng JP [v3](edit.md#jp-v3) áp dụng từ phân cảnh tới preview, W và D dùng [v2.1](wildlife-study.md). Phiên bản 3 áp dụng cho quy trình giao nhận và duyệt.

## 1. Phạm vi của từng lần làm

Mặc định chỉ chuẩn bị. Chỉ sau lệnh riêng mới chạy start. Ghi rõ mục tiêu, người chịu trách nhiệm, trần phút thao tác, chi phí phát sinh, cách sao lưu và điều kiện dừng trước khi tạo tài sản. Lệnh mở tập không tự tạo hoặc tự mua bất kỳ nội dung nào. Chi phát sinh mặc định 0 USD. Nếu có chi mới phải xét lại hợp đồng. Giới hạn thử dưới đây lấy theo đề xuất kiểm toán, có thể hiệu chỉnh bằng kết quả thử.

| Lượt | Cách gọi | Căn cứ để chuyển tiếp |
|---|---|---|
| JP01 | `--scope pilot` | 90–120 s, hai vai, 12–20 lượt hình. Kiểm số tiền, xưng hô, tay, vật lặp, đổi bối cảnh, khoảng im và đọc trên điện thoại. Người Nhật duyệt |
| D01 | `--scope pilot` | 90–120 s. Một quan sát có nguồn, ngoại lệ, footage → Lemo → footage. Kiểm đơn vị, trục nhìn, mô phỏng và độ chắc chắn với người có chuyên môn |
| W01 hoặc W02 | `supply` trước khi mở | 20 yêu cầu khó trong artifacts/supply.csv ở tập gốc. Có must, nguồn và dự phòng. Đo công tìm. Không có bằng chứng đúng loài, mùa hoặc địa điểm thì thu hẹp lời |
| W tiếp | `--scope benchmark` rồi `--scope chapters` | 60 s, sau đó hai chương liền nhau tổng 15–25 phút. Ghi tốc độ, RAM, VRAM, đỉnh cache, đồng bộ, màu và khôi phục sau gián đoạn |
| Một tập | `--scope episode`, cũng là mặc định | JP/D cần pilot cùng tập hoặc của tập đầu cùng nhóm. W cần chapters của chính tập và dự phòng 1,2× mỗi chương. Tập sau cần tập đầu đã nghiệm thu. Vẫn cần lệnh riêng |

Bản thử ở `projects/<id>/pilots/<scope>`, tập chính ở `projects/<id>`. Chạy cùng --scope cho mọi lệnh trong một lượt. Bản thử có project.json độc lập để không ghi đè duyệt toàn tập. Ví dụ sau chỉ dùng khi có lệnh thử.

```powershell
python pipeline.py start jp01 --scope pilot --title "Tên đã chọn"
python pipeline.py next jp01 --scope pilot
python pipeline.py checkpoint jp01 --scope pilot
```

Sau thử JP/D, hỏi 5 người phù hợp kể lại tình huống hoặc cơ chế bằng lời của họ. Đề xuất đạt từ 4/5 và không còn lỗi sự thật, quyền hoặc ngôn ngữ nghiêm trọng. Ghi kết quả, giờ thực, lượt sửa, ngân sách phần còn lại trong REVIEW.md. Đây là đánh giá thủ công. Khi chưa có phép thử, để N/A. Không suy rộng ra cả kênh.

## 2. Kho media và khôi phục

Hồ sơ, CSV, handoff, publish và checkpoint nằm ở thư mục của lượt làm việc. Với JP/D, media ở ngay đó. Với W, đọc trường media trong contract.json. Mặc định D:\main-pipeline\w01 hoặc w02, thêm pilots\benchmark hay pilots\chapters nếu đang thử. Các đường `inbox`, `assets`, `edit`, `renders`, `cache` tính từ media. Những thư mục rỗng do OM tạo ở C không phải địa chỉ nhận file W. Không tự di chuyển file cũ.

```powershell
python pipeline.py storage w01
python pipeline.py storage w01 --remaining-gb 288
```

Mặc định kiểm kịch bản cao 620 GB cho một W, cộng 15% dự phòng nội bộ thành 713 GB. Dùng --remaining-gb khi đã tính lại phần còn phải ghi, bao gồm tải mới, staging, cache, proxy, bản chương, master và bản giữ. 288 chỉ minh họa cú pháp, chưa tính đủ để nhận lô. Chạy lại ngay trước khi tải. Không tính hai phim đồng thời trên cùng chỗ trống. Export danh sách W kiểm dung lượng trước khi xuất. Không có cơ chế giữ chỗ trên đĩa.

Nếu dùng máy chủ, đặt `$env:WILDLIFE_ROOT='\\server\share\main-pipeline'` với đường dẫn thật trước khi mở và giữ cấu hình đó ở các phiên sau. Có thể sửa wildlife_root trong config.json trước khi chạy nếu không có biến môi trường. Chạy board để cập nhật liên kết. Kiểm quyền đọc, ghi, tốc độ và khôi phục trên chính share. Không tự lùi về C khi mất ổ. Mỗi lượt chỉ một người ghi. Khóa .writer giữ PID cho các lệnh ghi vào hồ sơ. Nếu sự cố, xác minh tiến trình đã dừng và sao lưu trạng thái trước khi gỡ khóa cũ.

`python -X utf8 -m orchestrator.backup` tạo ZIP mã và hướng dẫn ở D:\main-pipeline\backups, khôi phục vào thư mục tạm và so SHA-256. Không chứa .env, dự án, thư viện tham khảo, kho OM hoặc video. Khi có tài sản, cần sao lưu riêng hồ sơ và media sang vị trí độc lập, thử đọc lại một chương và nối lại file theo hash.

## 3. Tìm nguồn và giao nhận

### Tranh manga JP

Theo `image_generation.jp` trong `orchestrator/config.json`, mặc định dùng `effort=instant` và tạo liên tục sau khi được giao vẽ. Nếu công cụ không có tham số effort, dùng tốc độ mặc định của ImageGen tích hợp và giữ luồng liên tục. Không đổi dịch vụ, không phát sinh chi mới. Đây là tùy chọn tạo tranh, không thay đổi mức suy luận của các việc khác.

Codex giữ mẫu nhân vật, gọi tạo từng tranh theo danh sách, lưu ngay theo mã và chuyển tiếp. Bỏ bước tự xem, chấm chất lượng, chọn biến thể, tạo lại do thẩm mỹ hoặc chờ duyệt giữa các ảnh. Chủ kênh tự kiểm chất lượng sau khi nhận tranh. Nếu gián đoạn, tiếp tục với mã chưa có tệp. Ghi riêng mã lỗi kỹ thuật và tiếp tục các mã độc lập còn lại. Chỉ sửa tranh đã lưu khi chủ kênh yêu cầu. Giữ quy trình ghi nguồn, quyền và nghiệm thu bản dựng.

### GenMax và tư liệu

- Xem [GenMax và stock](handoff.md). Envato, Storyblocks và Artgrid là các kho thương mại chủ kênh đã chọn. Chỉ sử dụng phương thức tìm được phép. Người dùng tự tải và giữ chứng từ. Chưa kiểm gói tài khoản cụ thể. Khi đã được giao sản xuất, chạy discover qua CloakBrowser cho từng nhóm cảnh theo hướng dẫn giao nhận. Dừng kho yêu cầu xác minh. Chưa giao sản xuất thì không chạy tìm hoặc xuất.
- Một dòng supply cho một ứng viên. Cùng need có thể có nhiều ứng viên, giữ chapter, priority (must hoặc flex) và seconds giống nhau. Ghi minutes là công tìm thực của dòng. Điền item_id, URL chi tiết, bằng chứng loài, mùa, nơi, hành vi. review OK sau khi xem. Đặt origin_group giống nhau cho cùng bản quay qua nhiều kho, quy về cùng mốc gốc. Phần mềm hợp khoảng [in_ms,out_ms) và chặn giao nhau giữa chương. Phải so bằng mắt các bản cắt lại và các tập khác. backup_url cần kiểm riêng trước khi thay nguồn chính. Khi lập cả phim W, need trùng shot. Mỗi cảnh phải có phương án, cảnh bắt buộc cần dự phòng. 1,2× là độ phủ preview theo chương, chưa chứng minh đã tải được.
- `python pipeline.py supply w01` kiểm vòng 20 yêu cầu đầu, chưa mở dự án. Kiểm 1,2× khi mở episode, xuất danh sách chính và đóng scene_plan. Nếu thiếu, sửa phạm vi trước khóa VO.
- `roles.csv` cho JP ghi từng speaker, tuổi, quan hệ, cách gọi, đặc điểm, vật và thử đọc. `diagrams.csv` cho D ghi shot, fact_id, điều thấy được, cơ chế, bất định, đơn vị và return_shot. Duyệt các bảng này bằng result OK.
- Thời gian trong shots.csv tính bằng ms. Đặt start_line và offset_ms có dấu theo lịch GenMax. Ghi action, cut_reason, sound và fact_id khi có luận cứ. Mốc cảnh trong scene_plan là phương án trước dựng. Khi thay lời, thời lượng hoặc cảnh, chạy next để xác định bước duyệt lại.
- `export` tạo TXT, download.csv, changes.csv. `audit` nhận từng file và ghi lịch speech có hash, end_ms, gap_ms, next_ms. Ở assets, mỗi file kể cả giọng, font, nhạc, hình và minh họa phải có id trong asset_manifest, rights.csv, clearance.csv. Manifest dùng path tương đối tới kho media. Rights dùng tên file, nguồn, license_record tương đối trong inbox/licenses, review OK. Clearance cần hash SHA-256, project bằng mã tập chữ thường, item_id, variant, scope commercial-youtube, credit, reviewer, checked_on dạng YYYY-MM-DD và result OK. Ghi giá trị có nghĩa cho sản phẩm tự tạo. Phần mềm kiểm liên kết, người duyệt kiểm quyền và phạm vi thực.

## 4. Checkpoint và duyệt

OM quản lý thứ tự, schema và lịch sử. [Chín ví dụ JSON](schema-examples.json) kiểm bằng venv OM, chỉ minh họa cấu trúc tách rời. Không dùng ví dụ làm hồ sơ thật. Xem khóa từng bước ở [README](../README.md). Không dùng selector TTS hoặc ảnh tự động từ preset. Việc chọn runtime nằm trong contract.json. W dùng [CapCut CLI](capcut.md), chủ kênh tự xuất MP4 bằng CapCut Desktop. Hợp đồng W dùng runtime capcut-cli. Do giới hạn enum OM, edit_decisions.json yêu cầu render_runtime bằng ffmpeg và metadata.editor bằng capcut-cli. Không gọi bộ dựng của OM. JP/D dùng HyperFrames viết tay. Hợp đồng này khác cấu hình chạy nguyên bản của OM.

1. Điền artifacts/step.json với stage, status, files. Có thể ghi in_progress hoặc failed khi chưa có sản phẩm. Với bước yêu cầu duyệt, dùng awaiting_human, không kèm approval. Lệnh checkpoint trả review.scope và review.revision. Trình đúng bản cho chủ kênh rồi dừng.
2. Sau khi có đồng ý thật, đổi status thành completed và thêm approval là object gồm decision bằng approved, by bằng owner, scope lấy từ review.scope, version lấy từ review.revision, budget_usd bằng số 0 và ref là tham chiếu đến lượt duyệt thật, tối thiểu 8 ký tự. Không tự tạo xác nhận. Proposal đồng thời phải đổi approval.status trong proposal_packet. File đã thay nội dung thì trình lại. Đây là nhật ký có cấu trúc, không xác thực danh tính bằng chữ ký số.
3. Compose luôn yêu cầu duyệt. Chỉ nhận `delivery=episode` từ lệnh next cho giao toàn tập, `test-only` chỉ cho thử nghiệm. Chưa đăng thật thì giữ publish chờ. Khi next trả stale, sửa và trình lại từ bước hiện ra. Checkpoint cũ còn lịch sử. Khi đổi config/manifest hoặc hỏng marker, khôi phục bản đúng trước. So versions của các EDL để chọn chương cần dựng lại. Thay lớp dùng chung có thể ảnh hưởng mọi chương.
4. Khi chưa rõ quyền chi, độ phủ, trần giờ, người duyệt hoặc khả năng phục hồi, dừng trước phần phát sinh công lớn. Không cấp ngân sách theo kết quả pilot. Tự kiểm quyền truy cập, nội dung thật và hiệu quả sáng tạo bên ngoài kiểm tra cú pháp.

## 5. Timeline và bản giao

**Thư mục HyperFrames desktop.** Khi lưu EDL của JP/D, pipeline bổ sung `hyperframes.json`, `meta.json` và `package.json` cho từng chương. Codex viết `index.html` và các cảnh bằng tay. Bước compose kiểm cả bốn tệp, đưa vào danh sách bằng chứng để đối chiếu SHA-256. W dùng CapCut CLI, chỉ áp dụng bước dưới cho dự án đồ họa HyperFrames.

Trước mỗi lần gửi đường dẫn mở dự án, Codex tự chạy `python pipeline.py hf-project <id> --scope <scope> --folder <tên>`. Ví dụ dùng `python pipeline.py hf-project jp01 --scope episode --folder JP01` cho nguyên tập hoặc `python pipeline.py hf-project jp01 --scope pilot --folder P01` cho bản thử. Tên là một thư mục con trực tiếp của `edit/hyperframes` trong kho media đúng phạm vi. Bản nháp đã có index cũng kiểm được khi chưa mở tập trong OM.

Lệnh kiểm composition gốc, chỉ tạo cấu hình thiếu theo mẫu CLI 0.10.43 và dùng launcher cục bộ chạy `info --json` ngoại tuyến để xác nhận kích thước, thời lượng và timeline có nội dung. Tệp cấu hình lỗi giữ nguyên để đối soát. Không chạy `init` đè lên bản đã dựng. Kiểm tra này không mở ứng dụng, đồng bộ Cloud, render, thay checkpoint hay cấp quyền bàn giao. Nếu đổi phiên bản mẫu, đối chiếu với kết quả `init` trong thư mục tạm.

So thời lượng với EDL hoặc mốc kết thúc của bản nháp. Gửi đúng đường dẫn lệnh in ra kèm tên dự án. Khi kiểm trực tiếp trên desktop, dùng Open Folder, xem đúng cảnh mở đầu và tổng thời lượng trước khi xác nhận. Nếu ứng dụng đề nghị **Start a project**, dừng thao tác đó và kiểm lại thư mục. Không tính ảnh cache hoặc thumbnail là tranh nguồn.

Lưu artifacts/SPEC.md với lý do giữ và bỏ các cách dựng, mốc tham khảo, fps, giọng, âm trường, dung lượng và phạm vi. Mặc định 30 fps, chọn lại trước khi mở nếu cần. GenMax làm tay, D xuất Lemo im tiếng cùng fps. Không mặc định MP4 có alpha. Dùng nền hoàn chỉnh khi chưa thử alpha. Không đưa cut qua HyperFramesCompose tự động.

- Sau khi qua assets, lập artifacts/edit_decisions.json. Mỗi cut chính có id bằng shot, source bằng asset_id, in_seconds và out_seconds là giây nguồn, speed mặc định 1. Đặt mỗi lớp phụ vào overlays hoặc audio theo mốc riêng. audio.narration.segments cùng thứ tự line, asset_id và start_seconds khớp giọng thật. `python pipeline.py edl d01 --scope pilot` xuất edl theo phiên bản. Chuyển đổi theo fps hữu tỷ và làm tròn mốc tuyệt đối. attrs của từng cut có thời gian cục bộ của chương.
- JP/D dùng edit/hyperframes/<chapter>/index.html. Đặt thẻ img hoặc video của lớp chính trực tiếp trong index với id bằng shot, src cục bộ theo stage_as và attrs tương ứng. Không trỏ tới bản cũ cùng cỡ. Tự rà lớp phụ, audio, font, GSAP, lint và snapshot. Hệ thống so thẻ chính tĩnh, không thực thi trình dựng để suy kết quả động.
- W sinh đặc tả CapCut theo EDL. Sau checkpoint edit chạy `python pipeline.py capcut-project w01 --scope benchmark` với đúng mã và phạm vi. Đọc trường capcut của next, kiểm draft trên Desktop và để chủ kênh tự xuất. Giữ delivery blocked cho đến khi nghiệm thu MP4. Xem [quy trình W](capcut.md).
- `master` đo renders/final.mp4, ghi artifacts/qa-<sha256>.json. Đối chiếu với số frame EDL, stereo 48 kHz, PTS hai đầu, loudness, true peak, tín hiệu đen, freeze và silence. Bản này vẫn cần nghe nhìn. Ghi log ở artifacts/render-log.txt, REVIEW.md và cost.csv (minutes, usd và đơn vị). Lưu publish/final.srt. Với episode điền packaging.csv, kiểm title, thumbnail, truy vấn có thể bị hiểu sai, disclosure và mốc trả lời.
- Trong artifacts/review.csv, version là đủ SHA-256 bản chủ, timecode là mốc hoặc khoảng, issue nêu hạng mục hoặc lỗi, fix ghi cách xử lý, reviewer ghi người duyệt, result OK cho đánh giá đạt hoặc CLOSED cho lỗi đã xử lý. Các stage bắt buộc gồm full, audio, sync, captions, rights, content, mobile, recovery và japanese, science hoặc geography theo nhóm. Riêng W thêm capcut để xác nhận đúng draft đã mở, lưu, mở lại và đối chiếu với bản xuất của chủ kênh. Thêm join-<mã chương sau> cho từng mối nối, signals khi có cờ tín hiệu. Xem hết ở tốc độ thật, nghe mono và loa nhỏ, rà đầu, giữa, cuối và mọi nối. Cờ tín hiệu phải giải thích, kể cả manga cố ý giữ tĩnh.
