# Main Pipeline · Điều phối 10 demo YouTube

Main Pipeline điều phối sản xuất video từ nghiên cứu, kịch bản và giao nhận tư liệu đến dựng, kiểm tra và duyệt bản xuất. Mỗi tập có hồ sơ riêng trên máy. Kho Git chứa mã điều phối, tài liệu, mẫu cấu hình, dữ liệu tham chiếu dùng chung và bộ kiểm thử.

## Bắt đầu trên Windows

Từ thư mục vừa clone, chạy trong PowerShell với Python 3 và Node.js từ 22.12.

```powershell
npm.cmd ci --ignore-scripts
python -X utf8 pipeline.py init
python -X utf8 pipeline.py status
```

Mở `START.html` vừa tạo để xem bảng điều phối. Lệnh `init` tạo cấu trúc `projects/` tại máy và chưa bắt đầu sản xuất. Để đọc trạng thái OpenMontage bằng `next` hoặc chạy bộ kiểm thử, chuẩn bị [OpenMontage](#nối-openmontage) ở thư mục bên cạnh. Xem [các công cụ theo từng nhóm](#tình-trạng-công-cụ) trước khi dựng.

**Dữ liệu riêng** gồm `projects/`, `.env`, video, bản xuất, bảng điều phối và nghiên cứu nội bộ. Hãy sao lưu riêng. Nếu cần ghi nghiên cứu và nhật ký dựng, sao chép [mẫu đối chiếu](research/benchmark.example.md) thành `research/benchmark.md` và [mẫu nhật ký](research/styles/changes.example.csv) thành `research/styles/changes.csv` khi chưa có hai tệp này. Chỉ đặt `YOUTUBE_API_V3` trong môi trường hoặc `.env` trên máy khi cần truy vấn API.

Các liên kết đến trình xem `review.html` và bảng đo chi tiết trong tài liệu dùng tệp tạo tại máy theo [phương pháp đo](research/styles/METHOD.md). Có thể chạy `python -X utf8 pipeline.py style jp01` với dữ liệu đi kèm mà không cần MP4.

## Các nhóm video

| Mã dự kiến | Mục tiêu | Ngôn ngữ tạm đặt | Hình và âm thanh | OpenMontage |
|---|---|---|---|---|
| JP01–JP05 | Manga đời sống và tiền bạc Nhật, 20–25 phút | Nhật | 1080p, tranh tĩnh, thoại nhiều vai | animated-explainer |
| W01–W02 | Phim thiên nhiên theo vùng, 90–120 phút | Anh | UHD 4K thật, thuyết minh xen âm môi trường | documentary-montage |
| D01–D03 | Giải thích hành vi động vật, 15–20 phút | Anh | 1080p, footage và đoạn minh họa 2D | hybrid |

Cách đếm tạm là 5 manga và 5 phim tài liệu, trong đó 2 dài và 3 ngắn. Khung 16:9. Có thể đổi số lượng hoặc ngôn ngữ trong [config.json](orchestrator/config.json) trước khi mở tập rồi chạy init. Init chỉ thêm phần thiếu và không dọn thư mục cũ. Bảo lưu mã của tập đã mở.

## Điều phối v3

Đọc [quy trình sau kiểm toán](docs/controls.md) và [tình trạng 25 phát hiện](docs/remediation.md). Mỗi phép thử nằm trong pilots của tập, có checkpoint và kho media riêng. JP và D dùng --scope pilot. W sàng lọc nguồn rồi mới dùng --scope benchmark và --scope chapters. Mặc định episode là tập đủ thời lượng. Chưa cấp quyền chi mới hoặc làm video.

OpenMontage quản lý hồ sơ. JP/D dựng bằng HyperFrames. W dùng [CapCut CLI](docs/capcut.md) tạo project UHD chỉnh sửa được. Chủ kênh tự xuất MP4 trên CapCut Desktop. HyperFrames hỗ trợ đồ họa W khi cần. Đây là hợp đồng riêng tại main-pipeline. W giữ hồ sơ trên C và chuyển inbox, assets, edit, cache, renders sang D:/main-pipeline/<mã> hoặc WILDLIFE_ROOT đặt trước khi mở. Chỉ trả file theo đường dẫn export in ra.

## Ai làm gì

**Dựng JP v3 · W và D v2.1** · [Quy tắc bong bóng thoại và đồ họa JP](docs/edit.md#jp-v3) · [Mốc tham chiếu của 12 video](research/styles/watch.json) và [quy tắc áp dụng](docs/local-style.md). Khi chốt cảnh, đối chiếu với mẫu cùng chức năng. Chỉ dùng video tải về để phân tích. Giữ nguyên tên trong research/styles/mp4 để tua tại chỗ.

[Bài dựng W/D](docs/wildlife-study.md) · Dùng `python pipeline.py style w01 --scope benchmark --lesson pursuit` để xem một bài, hoặc `python pipeline.py style d01 --scope pilot --lesson list` để xem danh mục D. Lệnh chỉ đọc.

[Thư viện phong cách](docs/styles.md) gồm các đoạn tham khảo, cách kết hợp và phép thử. Dùng `python pipeline.py style w01`, `python pipeline.py style d01` hoặc `python pipeline.py style jp01` để đọc hướng dựng và rà bảng shot mà không mở tập. Dùng `python -X utf8 -m orchestrator.chapters` để làm mới bảng mốc chương công khai bằng YouTube API.

1. **Codex** đọc [master prompt](orchestrator/MASTER.md) và nghiên cứu đối chiếu trên máy, dùng Google Sheets ở chế độ đọc và YouTube Data API để chọn hướng có thể kiểm chứng. Không cần dán lại prompt mỗi lần. OpenMontage quản lý trình tự và checkpoint. Ba manifest là ba cấu hình cho cùng một quy trình.
2. **Codex** nghiên cứu, đề xuất, lập kế hoạch nguồn, viết lời và chia cảnh. Với tài liệu, kiểm độ phủ footage trước khi khóa lời. Khi được phép làm hình, ImageGen phụ trách tranh manga, Lemo phụ trách minh họa 2D cho D. [Quy tắc dựng](docs/edit.md) nêu mẫu nhịp, cách phối âm, dựng theo chương và duyệt.
3. **Người dùng** nhận TXT GenMax và file download.csv riêng, làm TTS, tải bản gốc và lưu chứng từ. Đặt file vào inbox theo [hướng dẫn giao nhận](docs/handoff.md). Báo mã tập sau khi trả file. Codex kiểm nhận và nêu đúng phần còn thiếu.
4. **Codex** căn thời gian theo file thật, làm preview theo hợp đồng dựng, kiểm trước khi xuất toàn bộ. W giao draft cho chủ kênh xuất, dùng FFmpeg và ffprobe kiểm tra sau khi nhận MP4. Bàn giao nội bộ cho người dùng duyệt và đăng. Dùng số liệu thực sau đăng để hiệu chỉnh.
5. **Thứ tự gợi ý khi bắt đầu** là thử JP01, D01 rồi W01 để kiểm ba kiểu dựng trước khi nhân rộng. Khi JP01 chờ giọng có thể kiểm nguồn cho nhóm khác nếu nằm trong lệnh. Ưu tiên kiểm thử kho cảnh W trước khi viết 90–120 phút.

## Thư mục mỗi tập

| Thư mục | Mục đích |
|---|---|
| artifacts | Brief, kịch bản, dữ kiện, cảnh, thoại, link, quyền, nhật ký duyệt và JSON theo chuẩn OpenMontage |
| handoff/genmax và handoff/stock | Gói Codex xuất theo phiên bản. Tên phiên bản được báo sau mỗi lần xuất |
| inbox/genmax, inbox/stock, inbox/licenses | Đầu vào do người dùng gửi lại. Giữ nguyên bản gốc |
| assets | Media đã chọn cho dựng, nhạc, tiếng động, ảnh và tham chiếu nguồn |
| edit/capcut cho W, edit/hyperframes cho JP/D và đồ họa W, edit/lemo cho D | Dự án dựng, chia theo chương hoặc đoạn minh họa |
| renders/preview, renders/chapters, renders/final.mp4 | Bản kiểm, chương và đầu ra cuối khi được phép |
| publish | Gói đăng, phụ đề, thumbnail, mô tả và metrics.csv |

## Tình trạng công cụ

- Đã chạy preflight của OpenMontage trong venv riêng. Nhận FFmpeg, HyperFrames và Remotion. W cần capcut-cli trên PATH, đã thử CLI 0.39.1 với dữ liệu tạm. Cần kiểm mở, lưu, mở lại và xuất trên phiên bản Desktop thực tế. Không cần cài plugin mới cho luồng cốt lõi. Thiếu Mermaid CLI và có lưu ý bộ nhớ cho ComfyUI, cả hai ngoài phạm vi ba cấu hình này.
- Lemo-Opuscar ở `~/lemo-opuscar` đã cài core. Không cài thêm voice hoặc music. GenMax làm tay. Khi cần hình thực hiện qua ImageGen tích hợp trong phiên Codex. Không gắn khóa dịch vụ ảnh riêng.
- [Tạo tranh JP liên tục](docs/controls.md#tranh-manga-jp) ưu tiên mức `instant` khi được hỗ trợ. Chủ kênh tự kiểm chất lượng sau khi nhận tranh.
- CloakBrowser 0.8.0 và playwright-core được quản lý tại dự án qua package-lock.json. Đã bật tìm kiếm theo cảnh bằng `pipeline.py discover` khi nhận lệnh sản xuất W/D. Xem [giao nhận](docs/handoff.md). Chế độ tìm mới chỉ kiểm ngoại tuyến, chưa kiểm trực tiếp ba kho. Dùng Node từ 22.12 và `npm.cmd ci --ignore-scripts` khi cần phục hồi các gói Node. Chưa đăng nhập, tải hay kiểm quyền stock.
- `.env` giữ tại gốc. Lệnh YouTube chỉ đọc YOUTUBE_API_V3. Không đưa khóa vào prompt, log hoặc file bàn giao. Dữ liệu dự án và bản thô YouTube được loại khỏi Git. Cần sao lưu riêng khi bắt đầu nhận tư liệu. Không chỉnh bảng Google gốc hoặc dự án manga cũ.

## Lệnh dành cho Codex

Từ thư mục main-pipeline, dùng PowerShell. Lệnh đọc và kiểm thử an toàn ở bước chuẩn bị.

```powershell
python pipeline.py status
python pipeline.py next jp01
python pipeline.py doctor
python pipeline.py storage w01
python -X utf8 -m unittest -v test_pipeline test_guards
node orchestrator/stock-check.mjs
```

Khi người dùng đã yêu cầu sản xuất, thực hiện theo từng bước. Không chạy cả bảng một lượt.

| Lệnh | Việc thực hiện |
|---|---|
| `python pipeline.py init` | Bổ sung cấu trúc và header còn thiếu, tạo lại bảng điều phối |
| `python orchestrator/youtube.py WildMeridianDocs ApexmorphOfficial` | Đọc metadata công khai, tiêu tốn hạn mức API, không lấy video |
| `python pipeline.py start d01 --scope pilot --title "Tên làm việc"` | Mở một tập trong OpenMontage. Lệnh này chỉ đăng ký và đọc bước đầu |
| `python pipeline.py next d01 --scope pilot` | Xem bước và trạng thái trong manifest |
| `python pipeline.py checkpoint d01 --scope pilot` | Ghi JSON theo quy tắc dưới đây rồi đọc lại bước kế |
| `python pipeline.py export d01 --scope pilot` | Xuất TXT, manifest và danh sách stock dựa trên các hàng hiện có |
| `python pipeline.py audit d01 --scope pilot` | Kiểm file trả lại, tạo bảng thời gian nếu tiếng đã đủ |
| `python pipeline.py hf-project jp01 --scope episode --folder JP01` | Codex bổ sung cấu hình HyperFrames còn thiếu và kiểm bản dựng có sẵn bằng CLI trước khi gửi đường dẫn mở trên máy |
| `python pipeline.py capcut-project w01 --scope benchmark --check` | Kiểm đặc tả sau checkpoint edit của W |
| `python pipeline.py capcut-project w01 --scope benchmark` | Tạo draft mới trong kho media, kiểm lại bằng next. Chỉ chủ kênh xuất MP4 |
| `python pipeline.py master d01 --scope pilot` | Giải mã, đo âm thanh, PTS, frame và lập QA theo hash |

CLI quản lý đầu vào, đầu ra và tiến độ. Công việc sáng tạo, xem nguồn, dựng và phê duyệt do Codex cùng người dùng thực hiện trong phiên. Trang HTML là bảng mở thư mục tĩnh. Sau khi cập nhật thủ công, chạy python pipeline.py board và tải lại trang. Cả board lẫn init ghi đè START.html từ orchestrator/board.html. Chỉnh mẫu tại nguồn.

## Nối OpenMontage

Cầu nối dùng `../OpenMontage/.venv/Scripts/python.exe`. Biến OPENMONTAGE_PROJECTS_DIR chỉ đặt trong tiến trình con. Với công cụ OpenMontage chạy riêng, trỏ biến này đến đường dẫn tuyệt đối của projects tại đây. Không tạo thêm project thứ hai. Đọc manifest trong pipeline_defs và schema tương ứng ở schemas/artifacts. JP dùng animated-explainer cho chuỗi nghiên cứu, đề xuất, kịch bản, hình và dựng. Giữ tranh tĩnh theo yêu cầu. W ghi đề cương lời bình trong idea và chi tiết ở scene_plan vì manifest không có script riêng. D dùng hybrid.

Ví dụ cấu trúc tệp điều phối `artifacts/step.json` khi bước idea có brief.json hợp lệ và đang đợi duyệt.

```json
{"stage":"idea","status":"awaiting_human","files":{"brief":"artifacts/brief.json"}}
```

Các khóa tương ứng với bước research → research_brief, proposal → proposal_packet, idea → brief, script → script, scene_plan → scene_plan, assets → asset_manifest, edit → edit_decisions, compose → render_report, publish → publish_log. Từng file phải là JSON đúng schema OpenMontage. CSV phục vụ trao đổi với người dùng và dựng. Sau tự kiểm, dùng completed với bước không đòi duyệt. Với bước cần duyệt chỉ ghi completed khi đã có lời chấp thuận thật của người dùng trong trường approval và cập nhật trạng thái của tài liệu liên quan. Không tự điền hộ. Lưu lại mốc thay đổi và kiểm lại khi sửa đầu vào.

## Phạm vi đã kiểm

Bộ test dùng thư mục tạm, thử ba manifest và đường W với media tổng hợp nhỏ, kiểm ca lỗi âm tính, HTML và chín mẫu schema. Chưa chứng minh trên footage UHD, tranh thật, GenMax, Lemo, render HyperFrames hoặc một phim dài. Xem docs/remediation.md.
