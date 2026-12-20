# PROJECT 3: Static Routing, VLSM and IP/MAC Analysis (Bản ghép tổng hợp công khai — đã ẩn MSSV/họ tên)

## Thông tin nhóm (placeholder cho bản công khai — bản nộp `Report.pdf` riêng có MSSV & họ tên thật)
| MSSV | Họ tên | Contribution (%) |
|---|---|---:|
| MSSV1 | Leader | 40% |
| MSSV2 | Member 2 | 30% |
| MSSV3 | Member 3 | 30% |
| | **Tổng** | **100%** |

> **Ghi chú:** Toàn bộ số liệu bên dưới đã được tổng hợp từ thực nghiệm thực tế trên **Cisco Packet Tracer 9.2.0** của Member 2 (`member2/report.md`) và Member 3 (`member3/report.md`). Bản `Report.pdf` nộp cuối (chứa MSSV/họ tên thật trùng khớp `WEB/index.html`) và gói ZIP `MSSV1_MSSV2_MSSV3.zip` được bàn giao riêng nội bộ nhóm, không push lên repo công khai.

## Part 1. VLSM và Logical diagram
Nhóm sử dụng khối `192.168.12.0/24` vì `XX = 7 + 0 + 5 = 12`. Chọn số host bits `h` nhỏ nhất sao cho `2^h − 2 ≥ số hosts`: Sales 100 → `h=7` (`/25`, 126 usable); Marketing 50 → `h=6` (`/26`, 62 usable); IT 25 → `h=5` (`/27`, 30 usable); HR 12 → `h=4` (`/28`, 14 usable); Server 5 → `h=3` (`/29`, 6 usable); Link R1–R2 & Link R2–R3 2 → `h=2` (`/30`, 2 usable). Tổng 256/256 địa chỉ, không chồng lấn.

| subnet | hosts_needed | host_bits | usable_hosts | prefix | mask | network | first_host | last_host | broadcast | gateway |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sales | 100 | 7 | 126 | /25 | 255.255.255.128 | 192.168.12.0 | 192.168.12.1 | 192.168.12.126 | 192.168.12.127 | 192.168.12.1 |
| Marketing | 50 | 6 | 62 | /26 | 255.255.255.192 | 192.168.12.128 | 192.168.12.129 | 192.168.12.190 | 192.168.12.191 | 192.168.12.129 |
| IT | 25 | 5 | 30 | /27 | 255.255.255.224 | 192.168.12.192 | 192.168.12.193 | 192.168.12.222 | 192.168.12.223 | 192.168.12.193 |
| HR | 12 | 4 | 14 | /28 | 255.255.255.240 | 192.168.12.224 | 192.168.12.225 | 192.168.12.238 | 192.168.12.239 | 192.168.12.225 |
| Server | 5 | 3 | 6 | /29 | 255.255.255.248 | 192.168.12.240 | 192.168.12.241 | 192.168.12.246 | 192.168.12.247 | 192.168.12.241 |
| Link R1-R2 | 2 | 2 | 2 | /30 | 255.255.255.252 | 192.168.12.248 | 192.168.12.249 | 192.168.12.250 | 192.168.12.251 | - |
| Link R2-R3 | 2 | 2 | 2 | /30 | 255.255.255.252 | 192.168.12.252 | 192.168.12.253 | 192.168.12.254 | 192.168.12.255 | - |

- **Evidence sơ đồ logic:** `evidence/01_topology_static.png` (giai đoạn tĩnh), `evidence/01_topology_dhcp.png` (giai đoạn cuối sau DHCP với đủ 7 subnet, 9 IP router, IP DHCP thật).

## Part 2. Addressing, Static Routing, Services & Questions 1–5
- **Req.1 & Req.2 (IP & Static Routing):** Đã xác minh 9/9 cổng `up/up` và 7 subnet (`3 C + 4 S`, không default route) trên 3 router (`evidence/02_R1_ifbrief_route.png`, `02_R2_ifbrief_route.png`, `02_R3_ifbrief_route.png`); **42/42 ping tĩnh OK** (`leader/ping_static.csv`, `leader/ping_required.csv`, `evidence/P2_static_ping_PC-*.png`); remote `/30` (`192.168.12.254`) đạt `4/4, TTL=253`.
- **Req.3 (DHCP, Relay, DNS, Web):** Chi tiết đầy đủ tại `member2/report.md`, `member2/actual_leases.csv`, `member2/services.csv`, `member2/ping_dhcp.csv` (42/42 OK), `Config/R1.txt`–`R3.txt` và `evidence/03_*`–`08_*`, `11_*`.
- **Part 2 Q1–Q3 (thực nghiệm Member 3 trên bản sao `Lab_static.pkt`):**
  - Q1: Xóa `192.168.12.252/30` trên `R1` → `Destination host unreachable (0/4)`; khôi phục → `4/4, TTL=253` (`evidence/P2_Q1_remote30_test.png`).
  - Q2: Thay Sales `/25` + IT `/27` bằng `/24` trên `R2` → 4 ping Sales/IT/Marketing/HR đều `5/5 (100%)` theo Longest Prefix Match; đã khôi phục đủ 7 subnet (`evidence/P2_Q2_LPM_slash24.png`).
  - Q3: Gán `192.168.12.2/25` cho `R1 Fa1/0` → `% 192.168.12.0 overlaps with FastEthernet0/0`, `Fa1/0` giữ `192.168.12.193` (`evidence/P2_Q3_R1_overlap.png`).
- **Part 2 Q4–Q5 (thực nghiệm Member 2 trên Simulation Mode):** Chi tiết tại `member2/report.md` với bộ ảnh `evidence/09_Q4_*.png` và `evidence/10_Q5_*.png`.

## Part 3. Phân tích IP, MAC và TTL (Member 3)
- **Bảng địa chỉ MAC & IP thực tế (9 cổng router + 6 PC):** `member3/mac_table.csv` (`evidence/P3_R1_R2_R3_macs.png`).
- **Bảng hop thực tế (Scenarios A, B, C):** `member3/hop_data.csv` (`evidence/P3_A_arp_and_icmp_pdu.png`, `evidence/P3_B_R1_In_vs_Out.png`, `evidence/P3_C_4hops_pdu.png`).
- **Câu hỏi Part 3 Q1–Q7:** Trình bày đầy đủ kèm dẫn chiếu từng ô bảng tại `member3/report.md` (`evidence/P3_Q3_realtime_TTL.png`, `evidence/P3_Q4_tracert.png`, `evidence/P3_Q5_SW1_mac_R2_arp.png`).
