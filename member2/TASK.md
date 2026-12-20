# Member 2 — DHCP, DNS, Web

**Đầu vào:** Lab.pkt baseline từ leader, 42 phép ping static đã chạy và đúng. Không thay đổi VLSM, topology, port hoặc static routes.

## Cần hoàn thành

- [ ] DHCP-DNS giữ 192.168.12.242/29, gateway .241; bật DHCP và DNS, tắt HTTP và các dịch vụ không dùng.
- [ ] Tạo 4 DHCP pools theo bảng `leader/dhcp_pools_reference.csv` (start = network + 2, max user đúng số host cần).
- [ ] Cấu hình ip helper-address 192.168.12.242 trên 4 cổng: R1 Fa0/0 + Fa1/0; R3 Fa0/0 + Fa1/0. Lưu cấu hình trên router.
- [ ] DNS: A record www.nhom12.lab → 192.168.12.243.
- [ ] WEB giữ 192.168.12.243/29, gateway .241, DNS .242; bật HTTP, sửa index.html có bảng 3 cột MSSV – Họ tên – Contribution (%). Tỷ lệ thống nhất với leader, không ghi tỷ lệ dự kiến như số liệu đã xác nhận. Tắt DHCP/DNS và dịch vụ không cần trên WEB.
- [ ] Đổi 6 PC sang DHCP. Ghi IP/mask/gateway/DNS thực tế bằng ipconfig /all; cập nhật notes IP trên Logical Workspace.
- [ ] Ping cả hai server và các PC khác từ mọi PC sau DHCP. Kiểm tra ipconfig /all, nslookup www.nhom12.lab, browser http://www.nhom12.lab ít nhất một PC mỗi LAN.
- [ ] Part 2 Q4: trên Simulation capture DHCP Discover trước/sau R1, highlight source/destination IP và giaddr. Giải thích broadcast→unicast và cách server chọn pool dựa vào giaddr.
- [ ] Part 2 Q5: diễn giải theo quan sát ARP (link), DNS UDP/53 (application/transport), TCP handshake đến port 80, HTTP request/response; cache có thể làm một số bước không xuất hiện. Chụp evidence đúng field.

## Bàn giao
Nhánh `feat/member2-services`. Commit `Config/Lab.pkt`, `member2/actual_leases.csv` (6 dòng), bảng ping DHCP, ảnh highlight theo checklist và `member2/report.md` có nội dung Part 2 Req.3 + Q4–5. PR sau khi test pass. Lead kiểm tra và merge trước khi Member 3 bắt đầu.

Không điền MAC, lease, TTL hoặc trạng thái ping theo dự đoán. Chỉ ghi số thật từ Lab.pkt.
