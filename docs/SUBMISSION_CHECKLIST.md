# Checklist cuối cùng — 10 điểm

| Mục | Điểm | Evidence cần có | Trạng thái |
|---|---:|---|---|
| Part 1 bảng VLSM | 1.0 | XX đúng; 7 dòng, host bits, mask, network, range, broadcast, gateway; không overlap | Thiết kế đã tính, chờ xác nhận MSSV riêng |
| Part 1 logical diagram | 1.0 | File Lab.pkt + screenshot toàn sơ đồ rõ 7 subnet, IP/cổng, tên thiết bị và IP DHCP cuối | Member 2 dựng; Member 3 chụp |
| Part 2 Req.1 IP | 1.0 | 3 ảnh show ip interface brief (up/up); IP endpoint đúng | Member 2 nhập script; Member 3 xác minh |
| Part 2 Req.2 routing | 1.5 | 3 ảnh show ip route, 7 subnet/router, bảng ping OK | Member 3 kiểm thử baseline |
| Part 2 Req.3 services | 2.0 | 4 relay ports, 4 pools, DHCP/DNS/HTTP trên 4 LAN, bảng web nhóm | Member 2 |
| Part 2 Questions | 1.25 | 5 câu, mỗi câu có evidence | Q1–3: leader đã có nháp, Member 3 bổ sung evidence; Q4–5: Member 2 |
| Part 3 hop tables | 0.75 | Actual MAC/IP/TTL A/B/C | Member 3 |
| Part 3 Questions 1–7 | 2.0 | Actual evidence; kết luận dẫn ô bảng | Member 3 |

- [ ] Xác nhận tên/MSSV và tỷ lệ đóng góp.
- [ ] Trang 1 report và index.html trùng bảng contribution, tổng 100%.
- [ ] Report một ngôn ngữ nhất quán (đề cho phép tiếng Việt hoặc Anh), mọi screenshot highlight chính xác field.
- [ ] Member 2: lưu startup-config cả 3 router. Chạy show running-config hoặc Config → Settings → Export của từng router và kiểm tra đủ hostname, 3 cổng, routes, helper (R1/R3).
- [ ] Member 3: Report và Lab.pkt phải khớp IP lease, route, MAC, TTL. Không dùng số liệu suy đoán.
- [ ] Cả 3 thành viên thử oral questions toàn bài, vì có thể bị trừ tối đa 3 điểm.
- [ ] Member 3: chỉ đóng ZIP khi đủ 5 file bắt buộc dưới đây, không nộp toàn repo thay cho cấu trúc đề.

Không push file chứa tên/MSSV thật lên repo public; bàn giao bản nộp riêng.

Cấu trúc yêu cầu (thay MSSV1–MSSV3 bằng MSSV thật trong bản nộp riêng):

```text
MSSV1_MSSV2_MSSV3.zip
└── MSSV1_MSSV2_MSSV3/
    ├── Config/
    │   ├── Lab.pkt
    │   ├── R1.txt
    │   ├── R2.txt
    │   └── R3.txt
    └── Report.pdf
```
