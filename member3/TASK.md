# Member 3 — IP/MAC/TTL Analysis

**Đầu vào:** Lab.pkt đã hoàn thành Part 2, tất cả PC dùng DHCP. Không thay đổi topology, IP tĩnh router/server, route hoặc dịch vụ. Dùng bản sao nếu cần clear trạng thái hoặc sửa thử.

## Thực hiện

- [ ] Ghi địa chỉ IP thật tất cả PC và MAC 9 cổng router, 6 PC; dùng `show interfaces fa0/0 | include address` (tương tự 2 cổng còn lại) và `ipconfig /all`. Clear ARP trên PC (`arp -d` hoặc lưu/mở lại), router `clear arp-cache`, switch `clear mac address-table dynamic`. Làm sạch riêng trước từng scenario để quan sát first ping.
- [ ] Simulation mode: Edit Filters chỉ ARP và ICMP. Capture/Forward; click envelope, đọc Inbound/Outbound PDU Details. Ghi chính xác MAC, IP, TTL chứ không ghi tên thiết bị vào ô dữ liệu.
- [ ] Scenario A: PC-S1→PC-S2, một LAN; ghi 1 segment, ARP target và MAC đích, có/không qua R1.
- [ ] Scenario B: PC-S1→PC-IT1, hai subnet, hai segment (Sales, IT); theo ICMP Echo Request, ghi TTL trước/sau R1.
- [ ] Scenario C: PC-S1→PC-M1, theo first Echo Request qua 4 segment: Sales, R1–R2, R2–R3, Marketing. Điền các bảng mẫu `hop_data.csv`.
- [ ] Part 3 Q1: so sánh network của PC-S1 và PC-M1 bằng AND IP/mask; kiểm tra đích ARP.
- [ ] Q2: đếm cặp ARP request/reply thực tế khi cache rỗng; giải thích timeout ban đầu nếu có.
- [ ] Q3: chạy ping ở Realtime; ghi TTL trong Reply, phân biệt TTL chiều về với TTL Echo Request.
- [ ] Q4: chạy tracert từ PC-S1 đến IP thật của PC-M1; giải thích TTL và ICMP Time Exceeded.
- [ ] Q5: sau C, chụp `show mac address-table` trên SW1 và `show arp` trên R2; giải thích phạm vi MAC learning và ARP.
- [ ] Q6: so sánh destination MAC ở Sales với source MAC ở IT trong scenario B; router có MAC riêng theo port.
- [ ] Q7: kết luận dựa trên ô dữ liệu thật: switch không đổi IP/MAC/TTL; router giảm IP TTL, đóng gói Ethernet mới (source/dest MAC thay đổi); IP đầu cuối giữ nguyên trong lab không NAT. Dẫn chiếu từng ô của bảng, không dùng giá trị dự kiến như evidence.

## Bàn giao
Nhánh `feat/member3-ip-mac-analysis` sau merge Member 2. Commit bảng `hop_data.csv`, mã thiết bị/MAC, screenshots highlight (PDU fields, TTL, traceroute, ARP/MAC table), `member3/report.md` chứa cả 7 câu trả lời có bằng chứng. Không ghi đè Lab.pkt chính nếu mở bản sao để phân tích.
