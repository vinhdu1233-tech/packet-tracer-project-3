# Member 2 — Dựng Packet Tracer, DHCP, DNS, Web

**Đầu vào:** bộ cấu hình IOS, sơ đồ và bảng IP do leader đã push lên main. Chưa có Lab.pkt hay kết quả ping thật. Không tự thay đổi VLSM, topology, port hoặc static routes.

## Giai đoạn 1 — Dựng mạng và nhập code leader

- [x] Cài/mở Packet Tracer 8.2+, dựng 3 router 2811 (thêm NM-1FE-TX mỗi router), 5 switch 2960, 6 PC và 2 server; đặt đúng tên.
- [x] Nối đúng 15 dây theo `leader/cables.csv`, thêm chú thích 7 subnet và IP interface theo `leader/TOPOLOGY.md`.
- [x] Paste 3 file `R1_paste.txt`–`R3_paste.txt`, 5 file `SW1_paste.txt`–`SW5_paste.txt`; cấu hình IP static ban đầu từ `leader/endpoints.csv`.
- [x] Kiểm tra 3 cổng/router up/up, 4 static routes/router, ping gateway và một vài đích xa để phát hiện lỗi sớm.
- [x] Lưu checkpoint `Lab_static.pkt`, gửi Member 3 chạy acceptance test 42 ping static và thu evidence Q1–3. Sửa lỗi trên bản chính nếu cần; chờ Member 3 xác nhận pass trước khi bật DHCP.

Xem đầy đủ [hướng dẫn dựng baseline](../docs/BUILD_LEADER.md).

## Giai đoạn 2 — DHCP, DNS, Web và evidence Q4–5

- [x] DHCP-DNS giữ 192.168.12.242/29, gateway .241; bật DHCP và DNS, tắt HTTP và các dịch vụ không dùng.
- [x] Tạo 4 DHCP pools theo bảng `leader/dhcp_pools_reference.csv` (start = network + 2, max user đúng số host cần).
- [x] Cấu hình ip helper-address 192.168.12.242 trên 4 cổng: R1 Fa0/0 + Fa1/0; R3 Fa0/0 + Fa1/0. Lưu cấu hình trên router.
- [x] DNS: A record www.nhom12.lab → 192.168.12.243.
- [x] WEB giữ 192.168.12.243/29, gateway .241, DNS .242; bật HTTP, sửa index.html có bảng 3 cột MSSV – Họ tên – Contribution (%). Tỷ lệ thống nhất với leader, không ghi tỷ lệ dự kiến như số liệu đã xác nhận. Tắt DHCP/DNS và dịch vụ không cần trên WEB.
- [x] Đổi 6 PC sang DHCP. Ghi IP/mask/gateway/DNS thực tế bằng ipconfig /all; cập nhật notes IP trên Logical Workspace.
- [x] Ping cả hai server và các PC khác từ mọi PC sau DHCP. Kiểm tra ipconfig /all, nslookup www.nhom12.lab, browser http://www.nhom12.lab ít nhất một PC mỗi LAN.
- [x] Part 2 Q4: trên Simulation capture DHCP Discover trước/sau R1, highlight source/destination IP và giaddr. Giải thích broadcast→unicast và cách server chọn pool dựa vào giaddr.
- [x] Part 2 Q5: diễn giải theo quan sát ARP (link), DNS UDP/53 (application/transport), TCP handshake đến port 80, HTTP request/response; cache có thể làm một số bước không xuất hiện. Chụp evidence đúng field.

## Bàn giao
- [x] Lưu startup-config và export 3 running-config thực tế (R1.txt, R2.txt, R3.txt).
- [x] Bàn giao Lab.pkt cuối và 3 file export cho Member 3 để soạn report/ZIP. Giữ checkpoint static riêng để đối chiếu.
- Nhánh `feat/member2-services`: commit bản Lab.pkt đã ẩn thông tin cá nhân (nếu được phép công khai), `member2/actual_leases.csv` (6 dòng), bảng ping DHCP, ảnh highlight đã ẩn thông tin và `member2/report.md` về Part 2 Req.3 + Q4–5. PR sau khi test pass.
- **Bản nộp có họ tên/MSSV thật:** gửi riêng trong nhóm, không push nguyên bản lên repo public. Member 3 dùng bản cuối sau DHCP để phân tích và hoàn thiện report.

Không điền MAC, lease, TTL hoặc trạng thái ping theo dự đoán. Chỉ ghi số thật từ Lab.pkt.

