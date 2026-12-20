# Project 3 — Static Routing, VLSM and IP/MAC Analysis

Bài lab Mạng máy tính: 3 router Cisco 2811, 5 switch 2960, 6 PC, 2 server, 7 subnet. Dùng Packet Tracer **8.2 trở lên**, không VLAN, dynamic routing hoặc default route.

> Trạng thái: leader đã chuẩn bị thiết kế, bộ lệnh IOS, kế hoạch kiểm thử và nội dung báo cáo. Chưa chạy Cisco Packet Tracer, chưa có Lab.pkt hoặc ảnh bằng chứng thật. Không nộp các file *_paste.txt thay cho running-config. Repo công khai: chỉ giữ chữ số cuối MSSV để tính XX; thông tin cá nhân điền riêng trong bản report nộp thầy.

## Thành viên và phân công đề xuất

| Vai trò | Thành viên | Chữ số cuối MSSV | Phụ trách | Tỷ lệ đề xuất |
|---|---|---|---|---:|
| Leader | Leader | 7 | VLSM, topology thiết kế, code IOS, static routes, kiểm thử logic, nháp Q1–3 và review PR (**đã chuẩn bị xong**) | 40% |
| Member 2 | Member 2 | 0 | Dựng Lab.pkt, áp dụng code leader, Part 2 Req. 3 (DHCP/DNS/HTTP), Q4–5, export running-config | 30% |
| Member 3 | Member 3 | 5 | Kiểm thử static, screenshot Part 1/2 và Q1–3; Part 3, bảng hop, report/ZIP cuối | 30% |

Tỷ lệ 40/30/30 là đề xuất cũ và cần xác nhận lại theo phân công mới và đóng góp thực tế; tổng 100%. Trang Web và trang đầu report phải giống nhau.

## Bắt đầu ngay — bàn giao theo thứ tự

1. **Leader (đã xong code):** [VLSM](leader/VLSM.md), [sơ đồ](leader/TOPOLOGY.md), 3 script router + 5 script switch, dữ liệu IP và kiểm thử logic đã có trên main. Không cần thao tác Packet Tracer.
2. **Member 2:** dùng [hướng dẫn dựng baseline](docs/BUILD_LEADER.md), kéo thiết bị, nối 15 dây, nhập cấu hình có sẵn và IP static. Lưu bản checkpoint `Lab_static.pkt` rồi bàn giao Member 3 kiểm thử.
3. **Member 3:** chạy ping static thật, kiểm tra bảng routing/interface, chụp evidence và thực nghiệm Q1–3 trên bản sao checkpoint. Trả kết quả OK/FAIL và lỗi cho Member 2. Chỉ chuyển sang DHCP sau khi baseline đạt.
4. **Member 2:** tiếp tục trên bản chính, cấu hình DHCP/DNS/HTTP và Q4–5 theo [task của Member 2](member2/TASK.md). Cập nhật notes theo lease thực tế, kiểm thử dịch vụ, lưu Lab.pkt và export R1.txt–R3.txt.
5. **Member 3:** nhận bản cuối đã có DHCP, làm [task IP/MAC/TTL](member3/TASK.md), chụp đủ evidence, tổng hợp [report](docs/REPORT_DRAFT.md) và đóng ZIP theo đề. Leader review kết quả nếu cần.

> Repo public: chỉ push bản đã ẩn thông tin cá nhân. Lab.pkt có trang WEB chứa họ tên/MSSV thật, report thật và ZIP nộp thầy phải bàn giao riêng, không upload bản chưa ẩn lên repo.

## Kiểm thử thiết kế tự động

```sh
python tools/build_plan.py
python -m unittest discover -s tests -v
```

11 bài kiểm tra Python xác minh VLSM, không overlap, đúng cổng/IP, 12 static route, cả 56 đường đi có thứ tự giữa 8 endpoint, các đường đi tới remote /30 và DHCP pool tham chiếu. Đây là kiểm tra **mô hình thiết kế trên dữ liệu CLI**, không phải ping thật hoặc evidence của Packet Tracer.

## Quy trình Git

- `main`: tài liệu chuẩn do leader quản lý.
- Member 2 tạo nhánh `feat/member2-services` để dựng baseline và dịch vụ; Member 3 kiểm thử static trên bản sao checkpoint trước khi Member 2 tiếp tục DHCP. Member 2 hoàn thành và mở PR.
- Sau khi merge Member 2, Member 3 tạo nhánh `feat/member3-ip-mac-analysis`; PR chứa evidence đã ẩn thông tin, kết quả static/Part 3 và report draft.
- File .pkt là binary, không merge hai phiên bản bằng Git: bàn giao tuần tự và chỉ một người sửa tại mỗi thời điểm.
- Xem [checklist nộp bài](docs/SUBMISSION_CHECKLIST.md).
