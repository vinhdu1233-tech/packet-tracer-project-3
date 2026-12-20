# Member 3 — Kiểm thử, evidence, IP/MAC/TTL và report cuối

**Đầu vào giai đoạn 1:** Lab_static.pkt do Member 2 dựng từ code leader. **Đầu vào giai đoạn 2:** Lab.pkt đã hoàn thành Part 2, tất cả PC dùng DHCP. Không thay đổi topology, IP tĩnh router/server, route hoặc dịch vụ trên bản chính. Dùng bản sao khi thử lỗi hoặc clear trạng thái.

## Giai đoạn 1 — Kiểm thử baseline và evidence Part 1/2

- [x] Kiểm tra 3 ảnh show ip interface brief (3 cổng/router up/up), 3 ảnh show ip route (3 connected + 4 static/router), screenshot topology đã chú thích.
- [x] Thực hiện đủ 42 ping có hướng PC→PC/server với IP static ban đầu. Điền `leader/ping_static.csv` và `leader/ping_required.csv` bằng kết quả thực tế, có ảnh evidence. Ping remote /30.
- [x] Thử Q1–Q3 theo [hướng dẫn](../docs/BUILD_LEADER.md) trên bản sao checkpoint (xóa/khôi phục remote route, longest prefix match, overlap); chụp ảnh field chính xác, bổ sung vào report nháp của leader.
- [x] Gửi kết quả OK/FAIL và lỗi cho Member 2. Member 2 chỉ chuyển PC sang DHCP khi baseline pass. Không ghi đè checkpoint hoặc bản chính.

## Giai đoạn 2 — Phân tích Part 3 sau DHCP

- [x] Ghi địa chỉ IP thật tất cả PC và MAC 9 cổng router, 6 PC; dùng `show interfaces fa0/0 | include address` (tương tự 2 cổng còn lại) và `ipconfig /all`. Clear ARP trên PC (`arp -d` hoặc lưu/mở lại), router `clear arp-cache`, switch `clear mac address-table dynamic`. Làm sạch riêng trước từng scenario để quan sát first ping.
- [x] Simulation mode: Edit Filters chỉ ARP và ICMP. Capture/Forward; click envelope, đọc Inbound/Outbound PDU Details. Ghi chính xác MAC, IP, TTL chứ không ghi tên thiết bị vào ô dữ liệu.
- [x] Scenario A: PC-S1→PC-S2, một LAN; ghi 1 segment, ARP target và MAC đích, có/không qua R1.
- [x] Scenario B: PC-S1→PC-IT1, hai subnet, hai segment (Sales, IT); theo ICMP Echo Request, ghi TTL trước/sau R1.
- [x] Scenario C: PC-S1→PC-M1, theo first Echo Request qua 4 segment: Sales, R1–R2, R2–R3, Marketing. Điền các bảng mẫu `hop_data.csv`.
- [x] Part 3 Q1: so sánh network của PC-S1 và PC-M1 bằng AND IP/mask; kiểm tra đích ARP.
- [x] Q2: đếm cặp ARP request/reply thực tế khi cache rỗng; giải thích timeout ban đầu nếu có.
- [x] Q3: chạy ping ở Realtime; ghi TTL trong Reply, phân biệt TTL chiều về với TTL Echo Request.
- [x] Q4: chạy tracert từ PC-S1 đến IP thật của PC-M1; giải thích TTL và ICMP Time Exceeded.
- [x] Q5: sau C, chụp `show mac address-table` trên SW1 và `show arp` trên R2; giải thích phạm vi MAC learning và ARP.
- [x] Q6: so sánh destination MAC ở Sales với source MAC ở IT trong scenario B; router có MAC riêng theo port.
- [x] Q7: kết luận dựa trên ô dữ liệu thật: switch không đổi IP/MAC/TTL; router giảm IP TTL, đóng gói Ethernet mới (source/dest MAC thay đổi); IP đầu cuối giữ nguyên trong lab không NAT. Dẫn chiếu từng ô của bảng, không dùng giá trị dự kiến như evidence.

## Giai đoạn 3 — Hoàn thiện bằng chứng và sản phẩm cuối

- [x] Nhận Lab.pkt, R1.txt–R3.txt và evidence dịch vụ từ Member 2. Kiểm tra sơ đồ cuối có IP DHCP thật, chụp screenshot toàn topology cuối, đối chiếu running-config.
- [x] Ghép report nháp leader + phần dịch vụ Member 2 + kết quả static và Part 3; bổ sung mọi ảnh highlight, bảng ping, hop tables và câu trả lời. Xuất Report.pdf.
- [x] Xác nhận contribution với nhóm theo đóng góp thật; đảm bảo trang WEB và trang 1 report khớp nội dung. Tạo ZIP cấu trúc đúng [checklist](../docs/SUBMISSION_CHECKLIST.md) rồi bàn giao riêng cho nhóm/leader để nộp.
- Nhánh `feat/member3-ip-mac-analysis` sau merge Member 2: commit bảng ping static, `hop_data.csv`, bảng MAC, screenshot đã ẩn thông tin, `member3/report.md` và report draft. Không ghi đè Lab.pkt chính khi phân tích bản sao. Không công khai bản report/ZIP/Lab.pkt chứa tên và MSSV thật.
