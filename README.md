# Project 3 — Static Routing, VLSM and IP/MAC Analysis

Bài lab Mạng máy tính: 3 router Cisco 2811, 5 switch 2960, 6 PC, 2 server, 7 subnet. Dùng Packet Tracer **8.2 trở lên**, không VLAN, dynamic routing hoặc default route.

> Trạng thái: leader đã chuẩn bị thiết kế, bộ lệnh IOS, kế hoạch kiểm thử và nội dung báo cáo. Chưa chạy Cisco Packet Tracer, chưa có Lab.pkt hoặc ảnh bằng chứng thật. Không nộp các file *_paste.txt thay cho running-config. Repo công khai: chỉ giữ chữ số cuối MSSV để tính XX; thông tin cá nhân điền riêng trong bản report nộp thầy.

## Thành viên và phân công đề xuất

| Vai trò | Thành viên | Chữ số cuối MSSV | Phụ trách | Tỷ lệ đề xuất |
|---|---|---|---|---:|
| Leader | Leader | 7 | Part 1; Part 2 Req. 1–2; câu hỏi 1–3; tích hợp và nộp | 40% |
| Member 2 | Member 2 | 0 | Part 2 Req. 3 và câu hỏi 4–5; dịch vụ DHCP/DNS/HTTP | 30% |
| Member 3 | Member 3 | 5 | Toàn bộ Part 3, bảng hop, câu hỏi và kết luận theo evidence | 30% |

Tỷ lệ chỉ là đề xuất, nhóm xác nhận lại theo đóng góp thực tế; tổng 100%. Trang Web và trang đầu report phải giống nhau.

## Bắt đầu ngay

1. Leader mở [hướng dẫn dựng Lab](docs/BUILD_LEADER.md), xem [VLSM đầy đủ](leader/VLSM.md) và [sơ đồ tham chiếu](leader/TOPOLOGY.md).
2. Dựng đúng thiết bị/cáp/module, nhập lệnh `leader/R1_paste.txt`, `R2_paste.txt`, `R3_paste.txt`, đặt hostname switch, nhập IP từ `leader/endpoints.csv`. Chạy ping thực tế, điền bảng `leader/ping_static.csv`; chụp evidence.
3. Lưu checkpoint `Lab.pkt` và gửi Member 2 sau khi ping pass. Member 2 làm theo [handoff DHCP/DNS/Web](member2/TASK.md), chạy kiểm thử, cập nhật nhãn PC theo IP DHCP, lưu bản hoàn chỉnh trong `Config/Lab.pkt`.
4. Member 3 dùng **bản đã có DHCP** làm theo [handoff IP/MAC/TTL](member3/TASK.md), lưu ảnh và dữ liệu thật, không sửa cấu hình mạng chính.
5. Leader tổng hợp [bản nháp report](docs/REPORT_DRAFT.md), export running-config từ 3 router, tạo PDF và ZIP đúng tên MSSV.

## Kiểm thử thiết kế tự động

```sh
python tools/build_plan.py
python -m unittest discover -s tests -v
```

11 bài kiểm tra Python xác minh VLSM, không overlap, đúng cổng/IP, 12 static route, cả 56 đường đi có thứ tự giữa 8 endpoint, các đường đi tới remote /30 và DHCP pool tham chiếu. Đây là kiểm tra **mô hình thiết kế trên dữ liệu CLI**, không phải ping thật hoặc evidence của Packet Tracer.

## Quy trình Git

- `main`: tài liệu chuẩn do leader quản lý.
- Leader dựng và lưu bản baseline; tạo nhánh `feat/member2-services`, Member 2 hoàn thành và mở PR.
- Sau khi merge Member 2, Member 3 tạo nhánh `feat/member3-ip-mac-analysis`; PR chỉ chứa evidence, kết quả và mục report Part 3.
- File .pkt là binary, không merge hai phiên bản bằng Git: bàn giao tuần tự và chỉ một người sửa tại mỗi thời điểm.
- Xem [checklist nộp bài](docs/SUBMISSION_CHECKLIST.md).
