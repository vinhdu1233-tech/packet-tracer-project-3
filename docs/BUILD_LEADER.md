# Leader — Dựng Lab và static routing

## 1. Dựng thiết bị

1. Mở Cisco Packet Tracer 8.2+, chọn Logical Workspace, thêm 3 router 2811, 5 switch 2960, 6 PC và 2 Server.
2. Đặt tên đúng theo sơ đồ: R1–R3, SW1–SW5, PC-S1, PC-S2, PC-IT1, PC-M1, PC-M2, PC-HR1, DHCP-DNS, WEB. Tên hiển thị và hostname router/switch phải khớp.
3. Với từng router: Physical tab → tắt nguồn → kéo NM-1FE-TX vào NM slot → bật nguồn → đợi boot. Vào CLI, nếu hỏi initial configuration dialog chọn no. Chụp `show ip interface brief` có FastEthernet1/0. Nếu module hoặc port khác đề, ghi rõ loại và sửa bảng/script tương ứng.
4. Kết nối **15 dây** đúng cổng (bảng [cables.csv](../leader/cables.csv)). Hai dây router-router crossover, 13 dây còn lại straight-through.
5. Đặt notes theo [TOPOLOGY.md](../leader/TOPOLOGY.md), đủ 7 prefix, 9 router IPs, 8 endpoint IPs và tất cả tên thiết bị.
6. Lưu bản làm việc Lab.pkt. Sau khi Member 2 đổi sang DHCP phải cập nhật IP PC trong notes trước khi nộp ảnh Logical Workspace.

## 2. Cấu hình

Ở CLI từng router từ privileged/user EXEC, paste file tương ứng trong [leader](../leader/): R1_paste.txt, R2_paste.txt, R3_paste.txt. Nếu đang ở config mode, gõ end trước. Nếu prompt đã là R1# thì bắt đầu ở configure terminal. Chờ từng phần nếu Packet Tracer xử lý paste chậm; kiểm tra không có lỗi. Mỗi script gồm hostname, 3 interface, no shutdown, 4 ip route. Sau paste, gõ:

```text
show ip interface brief
show ip route
show running-config | include ip route
copy running-config startup-config
```
Nhấn Enter xác nhận destination filename. Không thêm default route hoặc RIP/OSPF.

Switch: paste SW1_paste.txt đến SW5_paste.txt tương ứng. Chỉ đặt hostname; không đặt IP, không tạo VLAN. Lưu config.

Server và PC: Desktop → IP Configuration → Static. Điền IP, mask, gateway, DNS từ `endpoints.csv`. Giá trị DNS 192.168.12.242. Server giữ static, PC mới đổi DHCP sau ping test.

## 3. Acceptance test (chạy thật)

- 3 router: tất cả 3 cổng cần dùng phải up/up, IP đúng, 7 subnet phải xuất hiện trong route table (3 connected C + 4 static S; có thể có thêm L /32 tùy IOS).
- Ping gateway trước, rồi ping đầy đủ 7 endpoint khác từ mỗi PC (42 phép thử có hướng, bao gồm 30 PC→PC và 12 PC→server). Ghi status thật vào `leader/ping_static.csv`. Nếu packet đầu timeout vì ARP, ping lại và ghi chú; không đánh OK nếu kết nối vẫn lỗi.
- Bảng ping theo đề nằm ở `leader/ping_required.csv`: điền kết quả từ thử nghiệm tương ứng.
- Kiểm tra từ PC-S1 ping 192.168.12.254 để chứng minh remote /30 có route.
- Chụp toàn bộ sơ đồ đủ rõ; 3 ảnh interface brief; 3 ảnh route table; ping evidence. Highlight chính xác IP/port/route/response. Không dùng ảnh minh họa thay kết quả simulation.
- Mọi cổng down/down: kiểm tra module, cáp, nguồn. Administratively down: kiểm tra no shutdown. Sai default gateway hoặc mask: sửa đúng bảng. Nếu ping gateway OK nhưng không ping xa: kiểm tra route ở cả chiều đi và chiều về.

## 4. Trả lời câu hỏi Part 2, Q1–Q3 với evidence

Câu trả lời lý thuyết ở `docs/REPORT_DRAFT.md`; thử nghiệm trên bản sao Lab để không làm hỏng baseline. Chụp ảnh có highlight và thêm kết quả thật:
- Q1: trên bản sao R1 bỏ route tới link R2–R3 bằng `no ip route 192.168.12.252 255.255.255.252 192.168.12.250`, ping 192.168.12.254 từ PC-S1; khôi phục bằng đúng lệnh ip route rồi ping lại.
- Q2: trên bản sao R2, bỏ 2 route Sales và IT, thêm `ip route 192.168.12.0 255.255.255.0 192.168.12.249`, xem route và thử ping Sales, IT, Marketing, HR. Giải thích longest prefix match. Khôi phục hai route chính xác và xóa /24; file chính phải có 7 subnet routes.
- Q3: ở bản sao R1, thử `interface fa1/0` rồi `ip address 192.168.12.2 255.255.255.128`. Chụp thông báo overlap; kiểm tra lại IP Fa1/0 và khôi phục 192.168.12.193/27 nếu cần. Không lưu cấu hình lỗi vào bản chính.

## 5. Bàn giao Member 2

Chỉ bàn giao bản Lab.pkt khi kiểm tra tĩnh thành công. Commit checkpoint, bảng ping và evidence leader; Member 2 tiếp tục đúng file đó, không tạo topology khác. Giữ một bản sao checkpoint trước khi bật DHCP. Sau Member 2, xác minh lại sơ đồ, running-config, dịch vụ và bàn giao cho Member 3.
