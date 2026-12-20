# Báo cáo Member 3 — Kiểm thử mạng tĩnh, Part 2 Q1–Q3 và Phân tích IP/MAC/TTL (Part 3)

> **Trạng thái:** Đã hoàn thành toàn bộ thực nghiệm thật trên **Cisco Packet Tracer 9.2.0** (trên bản sao của `Lab_static.pkt` cho Giai đoạn 1 và bản sao của `Lab.pkt` sau DHCP cho Giai đoạn 2, không chỉnh sửa file gốc). Mọi địa chỉ IP, MAC, TTL, kết quả ping, `tracert`, bảng MAC và bảng ARP bên dưới đều là **số liệu quan sát trực tiếp**.

---

## 1. Giai đoạn 1 — Kiểm thử baseline mạng tĩnh (`Lab_static.pkt`)

### 1.1. Xác minh sơ đồ, giao diện và bảng định tuyến

- **Sơ đồ mạng tĩnh và cuối sau DHCP:** Đầy đủ 3 router Cisco 2811 (mỗi router lắp thêm module `NM-1FE-TX` có cổng `FastEthernet1/0`), 5 switch 2960 (`SW1`–`SW5`), 6 PC, 2 server (`DHCP-DNS`, `WEB`), 15 dây cáp (2 Crossover giữa `R1–R2` và `R2–R3`, 13 Straight-Through) và chú thích 7 subnet, 9 IP router, 8 IP thiết bị đầu cuối (`evidence/01_topology_static.png`, `evidence/01_topology_dhcp.png`).
- **Xác minh 3 router (`show ip interface brief` & `show ip route`):** Toàn bộ 9 cổng đang sử dụng đạt trạng thái `up/up` đúng IP thiết kế; mỗi router có đủ **7 subnet** (`3 C` trực tiếp + `4 S` tĩnh), `Gateway of last resort is not set` (không dùng default route hay định tuyến động) (`evidence/02_R1_ifbrief_route.png`, `evidence/02_R2_ifbrief_route.png`, `evidence/02_R3_ifbrief_route.png`).

### 1.2. Kết quả 42 phép ping tĩnh có hướng & kiểm tra remote `/30`

Từ từng PC trong 6 PC ở trạng thái IP tĩnh ban đầu (`leader/endpoints.csv`), tiến hành ping gateway rồi ping đủ 7 thiết bị đầu cuối còn lại (**42 phép thử có hướng**). Kết quả chi tiết ghi trong `leader/ping_static.csv` và ma trận chuẩn đề trong `leader/ping_required.csv`:

- **Tổng hợp 42/42 phép ping tĩnh:** Đạt **OK (4/4 gói trả lời, 0% loss)**; một số đích ở lần chạy đầu từ `PC-S1` mất 1–3 gói do khởi tạo ARP trên các chặng trung gian và đạt `4/4` ở lần chạy lại ngay sau đó.
- **Kiểm tra remote `/30`:** Từ `PC-S1` (`192.168.12.10`) chạy `ping 192.168.12.254` (cổng `R3 Fa0/1` thuộc link `R2–R3` `192.168.12.252/30`) đạt **4/4 (0% loss, `TTL=253`)**, chứng minh tuyến tĩnh tới `/30` ở xa hoạt động (`evidence/P2_static_ping_PC-S1.png`).

| Nguồn \ Đích | PC-S2 (`.11`) | PC-IT1 (`.202`) | PC-M1 (`.138`) | PC-HR1 (`.234`) | DHCP-DNS (`.242`) | WEB (`.243`) | Minh chứng |
|---|---|---|---|---|---|---|---|
| **PC-S1** (`.10`) | OK (TTL=128) | OK (TTL=127) | OK (TTL=125) | OK (TTL=125) | OK (TTL=126) | OK (TTL=126) | `evidence/P2_static_ping_PC-S1.png` |
| **PC-IT1** (`.202`) | — | — | OK (TTL=125) | OK (TTL=125) | OK (TTL=126) | OK (TTL=126) | `evidence/P2_static_ping_PC-IT1.png` |
| **PC-M2** (`.139`) | — | — | — | OK (TTL=127) | OK (TTL=126) | OK (TTL=126) | `evidence/P2_static_ping_PC-M2.png` |
| **PC-HR1** (`.234`) | — | — | — | — | OK (TTL=126) | OK (TTL=126) | `evidence/P2_static_ping_PC-HR1.png` |

*(Các ảnh đầy đủ cả 6 PC: `evidence/P2_static_ping_PC-S1.png` đến `evidence/P2_static_ping_PC-HR1.png`.)*

---

## 2. Thực nghiệm và minh chứng Part 2 – Câu 1, 2, 3 (trên bản sao `Lab_static.pkt`)

### Câu 1: Số static routes trên mỗi router và vai trò route tới link `/30` ở xa

- **Giải thích:** Toàn mạng có 7 subnet; mỗi router kết nối trực tiếp (`C`) với 3 subnet nên cần khai báo đúng **4 static routes (`S`)** cho 4 subnet còn lại để hội tụ hoàn toàn mà không dùng default route. Dù link `R2–R3` (`192.168.12.252/30`) không gắn PC, địa chỉ cổng `R2 Fa0/1` (`192.168.12.253`) và `R3 Fa0/1` (`192.168.12.254`) thuộc mạng này; nếu `R1` thiếu tuyến `192.168.12.252/30 via 192.168.12.250`, gói từ `PC-S1` gửi tới `.254` sẽ không khớp mục nào trong bảng định tuyến của `R1` và bị loại bỏ ngay tại `R1`.
- **Kết quả thử nghiệm thực tế (`evidence/P2_Q1_remote30_test.png`):**
  1. Trước khi xóa: `PC-S1` ping `192.168.12.254` → **4/4 (0% loss, `TTL=253`)**.
  2. Trên `R1` xóa route bằng `no ip route 192.168.12.252 255.255.255.252 192.168.12.250` (`show ip route` chỉ còn `6 subnets`) → `PC-S1` ping `192.168.12.254` nhận **`Reply from 192.168.12.1: Destination host unreachable.`** (**0/4, 100% loss**).
  3. Khôi phục `ip route 192.168.12.252 255.255.255.252 192.168.12.250` (`show ip route` trở lại `7 subnets`) → `PC-S1` ping `192.168.12.254` đạt lại **4/4 (0% loss, `TTL=253`)**.

### Câu 2: Thay 2 tuyến Sales và IT trên `R2` bằng 1 tuyến `192.168.12.0/24` (Longest Prefix Match)

- **Giải thích:** Khi thay `192.168.12.0/25` và `192.168.12.192/27` trên `R2` bằng `ip route 192.168.12.0 255.255.255.0 192.168.12.249`, mạng **vẫn hoạt động đúng cho mọi đích hợp lệ** nhờ quy tắc **Longest Prefix Match (LPM)**:
  - Gói đi **Marketing** (`192.168.12.128/26`) khớp cả `/24` và `/26`, nhưng `/26` dài hơn `/24` nên chọn `via 192.168.12.254` (sang `R3`).
  - Gói đi **HR** (`192.168.12.224/28`) khớp cả `/24` và `/28`, nhưng `/28` dài hơn `/24` nên chọn `via 192.168.12.254` (sang `R3`).
  - Các mạng trực tiếp (`/29`, `/30`) có prefix `/29`, `/30` dài hơn `/24` nên giữ đúng cổng trực tiếp.
  - Gói đi **Sales** (`.10`) và **IT** (`.202`) không khớp tuyến nào cụ thể hơn nên đi theo `/24` qua `192.168.12.249` (sang `R1`).
- **Kết quả thử nghiệm thực tế (`evidence/P2_Q2_LPM_slash24.png`):**
  - Trên bảng định tuyến `R2` khi dùng `/24` (`6 subnets, 5 masks`): `ping 192.168.12.10` (Sales), `ping 192.168.12.202` (IT), `ping 192.168.12.138` (Marketing), `ping 192.168.12.234` (HR) đều đạt **5/5 (100%)**.
  - Sau thử nghiệm đã xóa tuyến `/24` và khôi phục đúng 2 tuyến `/25` và `/27` (`7 subnets, 6 masks`) theo đúng yêu cầu đề bài.

### Câu 3: Gán địa chỉ trùng subnet giữa `R1 Fa1/0` và `R1 Fa0/0`

- **Kết quả thử nghiệm thực tế (`evidence/P2_Q3_R1_overlap.png`):** Khi thử cấu hình `interface FastEthernet1/0` → `ip address 192.168.12.2 255.255.255.128` trong khi `Fa0/0` đang dùng `192.168.12.1/25`, Cisco IOS từ chối ngay lập tức với thông báo:
  `% 192.168.12.0 overlaps with FastEthernet0/0`
  Kiểm tra lại `show ip interface brief` xác nhận `FastEthernet1/0` vẫn giữ nguyên địa chỉ hợp lệ `192.168.12.193` (`up/up`).
- **Giải thích:** Mỗi cổng lớp 3 (routed interface) của router ngăn cách một **broadcast domain** (một subnet độc lập). Nếu hai cổng cùng thuộc một subnet, router không thể xác định cổng egress duy nhất để chuyển tiếp gói và gửi ARP cho các host trong subnet đó, làm hỏng bảng định tuyến.

---

## 3. Giai đoạn 2 — Phân tích IP, MAC và TTL (Part 3, sau DHCP)

### 3.1. Bảng địa chỉ IP và MAC thực tế (`member3/mac_table.csv`)

> **Lưu ý về DHCP lease khi mở phiên mới của `Lab.pkt`:** Như đã dự báo trong báo cáo Member 2, khi khởi động lại `Lab.pkt` ở phiên thực nghiệm Part 3, các PC cùng LAN gửi DHCP Discover đồng thời nên nhận địa chỉ thực tế kiểm tra bằng `ipconfig /all` như sau: `PC-S1 = 192.168.12.3/25`, `PC-S2 = 192.168.12.2/25`, `PC-IT1 = 192.168.12.194/27`, `PC-M1 = 192.168.12.131/26`, `PC-M2 = 192.168.12.130/26`, `PC-HR1 = 192.168.12.226/28`. Toàn bộ bảng hop, `tracert` và câu trả lời Q1–Q7 bên dưới sử dụng **chính xác 100% các IP và MAC thực tế của phiên này**.

| Thiết bị | Interface | Subnet | IPv4 thực tế | Subnet Mask | Địa chỉ MAC thực tế | Minh chứng |
|---|---|---|---|---|---|---|
| **R1** | `FastEthernet0/0` | Sales | `192.168.12.1` | `255.255.255.128` | `0030.A304.D101` | `evidence/P3_R1_R2_R3_macs.png` |
| **R1** | `FastEthernet0/1` | Link R1–R2 | `192.168.12.249` | `255.255.255.252` | `0030.A304.D102` | `evidence/P3_R1_R2_R3_macs.png` |
| **R1** | `FastEthernet1/0` | IT | `192.168.12.193` | `255.255.255.224` | `00E0.F9E3.46B9` | `evidence/P3_R1_R2_R3_macs.png` |
| **R2** | `FastEthernet0/0` | Link R1–R2 | `192.168.12.250` | `255.255.255.252` | `0003.E432.2B01` | `evidence/P3_R1_R2_R3_macs.png` |
| **R2** | `FastEthernet0/1` | Link R2–R3 | `192.168.12.253` | `255.255.255.252` | `0003.E432.2B02` | `evidence/P3_R1_R2_R3_macs.png` |
| **R2** | `FastEthernet1/0` | Server | `192.168.12.241` | `255.255.255.248` | `00E0.8F49.E7BD` | `evidence/P3_R1_R2_R3_macs.png` |
| **R3** | `FastEthernet0/0` | Marketing | `192.168.12.129` | `255.255.255.192` | `0007.ECEC.E401` | `evidence/P3_R1_R2_R3_macs.png` |
| **R3** | `FastEthernet0/1` | Link R2–R3 | `192.168.12.254` | `255.255.255.252` | `0007.ECEC.E402` | `evidence/P3_R1_R2_R3_macs.png` |
| **R3** | `FastEthernet1/0` | HR | `192.168.12.225` | `255.255.255.240` | `0060.7047.3938` | `evidence/P3_R1_R2_R3_macs.png` |
| **PC-S1** | `FastEthernet0` | Sales | `192.168.12.3` | `255.255.255.128` | `000A.F36A.E51B` | `evidence/06_PC-S1_ipconfig.png` |
| **PC-S2** | `FastEthernet0` | Sales | `192.168.12.2` | `255.255.255.128` | `0090.0C1B.9B87` | `evidence/06_PC-S2_ipconfig.png` |
| **PC-IT1** | `FastEthernet0` | IT | `192.168.12.194` | `255.255.255.224` | `0030.A379.3D06` | `evidence/06_PC-IT1_ipconfig.png` |
| **PC-M1** | `FastEthernet0` | Marketing | `192.168.12.131` | `255.255.255.192` | `000C.CF69.96A4` | `evidence/06_PC-M1_ipconfig.png` |
| **PC-M2** | `FastEthernet0` | Marketing | `192.168.12.130` | `255.255.255.192` | `0001.630A.7CCD` | `evidence/06_PC-M2_ipconfig.png` |
| **PC-HR1** | `FastEthernet0` | HR | `192.168.12.226` | `255.255.255.240` | `0001.645C.53CA` | `evidence/06_PC-HR1_ipconfig.png` |

Trước mỗi kịch bản đã xóa cache tương ứng (`arp -d` trên PC, `clear arp-cache` trên router, `clear mac address-table dynamic` trên switch) và bật Simulation Mode chỉ lọc **`ARP` và `ICMP`**.

### 3.2. Scenario A — Cùng subnet (`PC-S1` ping `PC-S2`, 1 segment Sales)

- **Diễn biến thực tế (`evidence/P3_A_events.png`, `evidence/P3_A_arp_and_icmp_pdu.png`):**
  - `PC-S1` (`192.168.12.3/25`) gửi **ARP Request** (`OPCODE 0x0001`, `DEST MAC: FFFF.FFFF.FFFF`) hỏi trực tiếp **`TARGET IP: 192.168.12.2`** (chính IP của `PC-S2`, vì cùng mạng `192.168.12.0/25`).
  - `PC-S2` trả ARP Reply với MAC `0090.0C1B.9B87`.
  - Khung **ICMP Echo Request** (`IP ID: 0x0035`, `TYPE: 0x08`) đi trực tiếp `PC-S1 → SW1 → PC-S2` với **Destination MAC là `0090.0C1B.9B87` (của `PC-S2`)** và **hoàn toàn không đi qua `R1`**.

| Scenario | Segment | Source MAC | Destination MAC | Source IP | Destination IP | TTL | Minh chứng |
|---|---|---|---|---|---|---:|---|
| **A** | Sales (`PC-S1 → SW1 → PC-S2`) | `000A.F36A.E51B` | `0090.0C1B.9B87` | `192.168.12.3` | `192.168.12.2` | **128** | `evidence/P3_A_arp_and_icmp_pdu.png` |

### 3.3. Scenario B — Khác subnet, cùng router (`PC-S1` ping `PC-IT1`, 2 segment qua `R1`)

Gói **ICMP Echo Request** (`IP ID: 0x003a`, `TYPE: 0x08`) vào `R1` qua `Fa0/0` và ra qua `Fa1/0` (`evidence/P3_B_R1_In_vs_Out.png`):

| Scenario | Segment | Source MAC | Destination MAC | Source IP | Destination IP | TTL | Minh chứng |
|---|---|---|---|---|---|---:|---|
| **B** | Sales (`PC-S1 → R1 Fa0/0`) | `000A.F36A.E51B` | `0030.A304.D101` | `192.168.12.3` | `192.168.12.194` | **128** | `evidence/P3_B_R1_In_vs_Out.png` |
| **B** | IT (`R1 Fa1/0 → PC-IT1`) | `00E0.F9E3.46B9` | `0030.A379.3D06` | `192.168.12.3` | `192.168.12.194` | **127** | `evidence/P3_B_R1_In_vs_Out.png` |

### 3.4. Scenario C — Qua 3 router (`PC-S1` ping `PC-M1`, 4 segment)

Theo dõi đúng một gói **ICMP Echo Request** (`IP ID: 0x003f`, `TYPE: 0x08`) đi xuyên qua đủ 4 segment (`evidence/P3_C_events.png`, `evidence/P3_C_4hops_pdu.png`, khớp 100% `member3/hop_data.csv`):

| Hop | Segment | Source MAC | Destination MAC | Source IP | Destination IP | TTL | Minh chứng |
|---:|---|---|---|---|---|---:|---|
| **1** | Sales (`PC-S1 → SW1 → R1 Fa0/0`) | `000A.F36A.E51B` | `0030.A304.D101` | `192.168.12.3` | `192.168.12.131` | **128** | `evidence/P3_C_4hops_pdu.png` |
| **2** | Link R1–R2 (`R1 Fa0/1 → R2 Fa0/0`) | `0030.A304.D102` | `0003.E432.2B01` | `192.168.12.3` | `192.168.12.131` | **127** | `evidence/P3_C_4hops_pdu.png` |
| **3** | Link R2–R3 (`R2 Fa0/1 → R3 Fa0/1`) | `0003.E432.2B02` | `0007.ECEC.E402` | `192.168.12.3` | `192.168.12.131` | **126** | `evidence/P3_C_4hops_pdu.png` |
| **4** | Marketing (`R3 Fa0/0 → SW3 → PC-M1`) | `0007.ECEC.E401` | `000C.CF69.96A4` | `192.168.12.3` | `192.168.12.131` | **125** | `evidence/P3_C_4hops_pdu.png` |

---

## 4. Trả lời 7 câu hỏi Part 3 (dẫn chiếu dữ liệu thật)

### Câu 1: Trong Scenario C, `PC-S1` gửi ARP hỏi IP của `PC-M1` hay của Default Gateway?

- **`PC-S1` gửi ARP hỏi Default Gateway (`192.168.12.1`)**, không hỏi trực tiếp `PC-M1` (`192.168.12.131`).
- **Cơ sở quyết định bằng phép AND giữa IP và subnet mask của `PC-S1` (`255.255.255.128`):**
  - Mạng của `PC-S1`: `192.168.12.3` AND `255.255.255.128` = **`192.168.12.0`** (octet 4: `00000011` AND `10000000` = `00000000`).
  - Mạng của `PC-M1` theo mask của `PC-S1`: `192.168.12.131` AND `255.255.255.128` = **`192.168.12.128`** (octet 4: `10000011` AND `10000000` = `10000000`).
  - Vì `192.168.12.0 ≠ 192.168.12.128`, `PC-S1` kết luận `PC-M1` nằm ở **subnet khác** nên phải đóng gói khung Ethernet gửi tới **Default Gateway `192.168.12.1`** — điều này khớp trực tiếp ô **Hop 1 – Destination MAC = `0030.A304.D101`** (chính là MAC của `R1 Fa0/0`, `evidence/P3_C_4hops_pdu.png`).

### Câu 2: Số cặp ARP Request/Reply khi cache rỗng và lý do gói ping đầu hay bị `Request timed out`

- Khi toàn bộ ARP cache trên 4 segment đều rỗng (trạng thái khởi tạo lạnh, chưa từng trao đổi trước đó), hành trình `PC-S1 → PC-M1` cần tối đa **4 cặp ARP Request/Reply** tương ứng 4 subnet/link:
  1. **Sales (`192.168.12.0/25`):** `PC-S1` hỏi MAC của `R1 Fa0/0` (`192.168.12.1`).
  2. **Link R1–R2 (`192.168.12.248/30`):** `R1` hỏi MAC của `R2 Fa0/0` (`192.168.12.250`).
  3. **Link R2–R3 (`192.168.12.252/30`):** `R2` hỏi MAC của `R3 Fa0/1` (`192.168.12.254`).
  4. **Marketing (`192.168.12.128/26`):** `R3` hỏi MAC của `PC-M1` (`192.168.12.131`).
- **Giải thích `Request timed out` ở lần ping đầu:** Khi router (`R1`, `R2` hoặc `R3`) nhận gói ICMP nhưng chưa có địa chỉ MAC của next-hop/host trong ARP cache, router phải tạm hoãn hoặc loại bỏ gói ICMP đó để phát ARP Request phân giải MAC trước. Do thời gian chờ (timeout) của gói ping ngắn (hoặc router chỉ đệm giới hạn), 1 đến 3 gói đầu báo **`Request timed out`** (thực tế đo được: ở Giai đoạn 1 cold-start `PC-S1 → PC-M1` mất 3 gói đầu `1/4`, sau đó lần ping thứ 2 đạt `4/4`; ở Giai đoạn 2 sau DHCP `PC-S1 → PC-M1` mất 1 gói đầu do `R3` chưa có ARP của `PC-M1` như trên `evidence/P3_Q3_realtime_TTL.png`). Từ lần ping thứ 2 trở đi, ARP cache trên cả 4 chặng đã đầy đủ nên đạt `4/4` (0% loss).

### Câu 3: Kết quả `TTL` trong dòng `Reply` ở chế độ Realtime

- Chạy `ping` ở chế độ **Realtime** từ `PC-S1` (`evidence/P3_Q3_realtime_TTL.png`):
  - **Scenario A (`PC-S1 → PC-S2` `192.168.12.2`):** `Reply ... TTL=128` (4/4).
  - **Scenario B (`PC-S1 → PC-IT1` `192.168.12.194`):** `Reply ... TTL=127` (4/4).
  - **Scenario C (`PC-S1 → PC-M1` `192.168.12.131`):** `Reply ... TTL=125` (4/4).
- **Giải thích & phân biệt chiều đi – chiều về:** Giá trị `TTL` hiển thị ở dòng `Reply from ...` là **TTL của gói ICMP Echo Reply trên chiều về** (khởi tạo bằng `128` tại PC đích, sau đó giảm 1 qua mỗi router trên đường quay lại `PC-S1`), **không phải** TTL của gói Echo Request ở chiều đi. Trong mạng đối xứng này, chiều đi và chiều về đi qua cùng số router (0 hop ở A → `128`; 1 hop qua `R1` ở B → `128 − 1 = 127`; 3 hop qua `R3, R2, R1` ở C → `128 − 3 = 125`), trùng với TTL cuối ở bảng Scenario A/B/C.

### Câu 4: Kết quả `tracert` từ `PC-S1` đến `PC-M1` (`192.168.12.131`)

- Kết quả thực tế (`evidence/P3_Q4_tracert.png`):
  - **Hop 1:** `192.168.12.1` (`R1 Fa0/0`)
  - **Hop 2:** `192.168.12.250` (`R2 Fa0/0`)
  - **Hop 3:** `192.168.12.254` (`R3 Fa0/1`)
  - **Hop 4:** `192.168.12.131` (`PC-M1` — `Trace complete.`)
- **Cơ chế hoạt động (Kurose & Ross, Ch. 5):** `tracert` gửi các gói thăm dò với giá trị **TTL tăng dần từng bước `1, 2, 3, 4`**. Khi gói có `TTL = 1` đến `R1`, `R1` giảm TTL về `0`, loại bỏ gói và trả về bản tin **`ICMP Time Exceeded` (Type 11, Code 0)** từ địa chỉ cổng nhận `192.168.12.1`, giúp `PC-S1` phát hiện Hop 1. Tương tự, gói `TTL = 2` hết hạn tại `R2` (`192.168.12.250`), gói `TTL = 3` hết hạn tại `R3` (`192.168.12.254`). Khi `TTL = 4`, gói đến tận đích `PC-M1` (`192.168.12.131`), `PC-M1` phản hồi `ICMP Echo Reply` (Type 0) kết thúc quá trình dò đường.

### Câu 5: Bảng `show mac address-table` trên `SW1` và `show arp` trên `R2` sau Scenario C

- **Quan sát thực tế (`evidence/P3_Q5_SW1_mac_R2_arp.png`):**
  - **`SW1# show mac address-table`:** Chỉ có đúng **2 mục động (DYNAMIC)** trên VLAN 1:
    - `000a.f36a.e51b` (`PC-S1`) tại cổng `Fa0/1`
    - `0030.a304.d101` (`R1 Fa0/0`) tại cổng `Fa0/24`
  - **`R2# show arp`:** Chỉ có **6 mục** thuộc đúng 3 subnet gắn trực tiếp vào `R2`:
    - `Fa1/0` (Server): `192.168.12.241` (`00E0.8F49.E7BD`, chính `R2`) và `192.168.12.242` (`0060.3ED6.94AD`, `DHCP-DNS`).
    - `Fa0/0` (Link R1–R2): `192.168.12.249` (`0030.A304.D102`, `R1 Fa0/1`) và `192.168.12.250` (`0003.E432.2B01`, chính `R2`).
    - `Fa0/1` (Link R2–R3): `192.168.12.253` (`0003.E432.2B02`, chính `R2`) và `192.168.12.254` (`0007.ECEC.E402`, `R3 Fa0/1`).
- **Giải thích phạm vi MAC learning và ARP:**
  - Switch `SW1` hoạt động ở tầng 2 (Data Link) trong duy nhất broadcast domain **Sales**, nên chỉ học MAC nguồn của các khung Ethernet đi qua các cổng vật lý của nó (`PC-S1` trên `Fa0/1` và `R1 Fa0/0` trên `Fa0/24`).
  - **Vì sao bảng ARP của `R2` không chứa MAC của `PC-S1` (`192.168.12.3`)?** ARP là giao thức phạm vi nội bộ một subnet (link-local), không vượt qua router. Khi `R1` chuyển gói của `PC-S1` sang `R2`, `R1` đã bóc khung Ethernet cũ và đóng gói khung mới với `Source MAC = 0030.A304.D102` (`R1 Fa0/1`). Do đó `R2` chỉ giao tiếp lớp 2 với các hàng xóm trực tiếp (`R1 Fa0/1`, `R3 Fa0/1`, và các server trên `Fa1/0`), không bao giờ nhìn thấy hay cần biết địa chỉ MAC của `PC-S1` hoặc `PC-M1`.

### Câu 6: So sánh Destination MAC ở Sales với Source MAC ở IT trong Scenario B

- Dẫn chiếu trực tiếp bảng **Scenario B** (`evidence/P3_B_R1_In_vs_Out.png`):
  - Ở segment **Sales (`PC-S1 → R1 Fa0/0`)**: `Destination MAC` = **`0030.A304.D101`** (MAC của cổng `R1 Fa0/0`).
  - Ở segment **IT (`R1 Fa1/0 → PC-IT1`)**: `Source MAC` = **`00E0.F9E3.46B9`** (MAC của cổng `R1 Fa1/0`).
- **Kết luận:** Hai địa chỉ MAC này **khác nhau hoàn toàn** (`0030.A304.D101 ≠ 00E0.F9E3.46B9`). Điều này chứng minh **mỗi interface (cổng mạng) của router có một địa chỉ MAC phần cứng (BIA) riêng biệt**, tương ứng với mỗi mạng LAN/link độc lập mà cổng đó kết nối vào (thực tế `R1`, `R2`, `R3` có tổng cộng 9 MAC khác nhau cho 9 cổng như ghi nhận ở `member3/mac_table.csv`).

### Câu 7: Kết luận tổng hợp về thay đổi IP, MAC và TTL qua Switch và Router (dẫn chiếu từng ô bảng)

Từ toàn bộ số liệu đo thật ở 3 kịch bản **A, B, C** (`member3/hop_data.csv`), rút ra 5 kết luận sau:

1. **Source IP và Destination IP giữ nguyên từ nguồn đến đích (do mạng không dùng NAT):**
   - Scenario A (Sales): `Source IP = 192.168.12.3`, `Destination IP = 192.168.12.2` không đổi khi qua `SW1`.
   - Scenario B (Sales → IT): Cả 2 dòng bảng B đều giữ nguyên `Source IP = 192.168.12.3`, `Destination IP = 192.168.12.194` trước và sau `R1`.
   - Scenario C (4 hop từ Sales qua `R1, R2, R3` tới Marketing): Cả 4 dòng Hop 1–Hop 4 đều giữ nguyên tuyệt đối `Source IP = 192.168.12.3`, `Destination IP = 192.168.12.131` (xác định danh tính đầu cuối end-to-end ở tầng Network).
2. **Switch tầng 2 (`SW1`, `SW2`, `SW3`) KHÔNG thay đổi Source MAC, Destination MAC, Source IP, Destination IP hay TTL:**
   - Trong Scenario A (`PC-S1 → SW1 → PC-S2`), khung đến `PC-S2` sau khi qua `SW1` vẫn giữ nguyên `Source MAC = 000A.F36A.E51B` (của `PC-S1`), `Destination MAC = 0090.0C1B.9B87` (của `PC-S2`), `IP = 192.168.12.3 → 192.168.12.2` và `TTL = 128`.
   - Tương tự trong Scenario B (`R1 Fa1/0 → SW2 → PC-IT1`, ảnh `m3_P3_B_PC-IT1_icmp_in.png`), khung vào `PC-IT1` vẫn y hệt khung rời `R1 Fa1/0` (`SRC MAC = 00E0.F9E3.46B9`, `DST MAC = 0030.A379.3D06`, `TTL = 127`). Switch chỉ đọc Destination MAC để tra bảng MAC và chuyển khung ra đúng cổng.
3. **Router tầng 3 (`R1`, `R2`, `R3`) THAY ĐỔI cả Source MAC và Destination MAC tại mỗi hop:**
   - Do mỗi liên kết là một mạng lớp 2 riêng, router bóc bỏ header Ethernet cũ và đóng gói header Ethernet mới với `Source MAC = MAC cổng ra` và `Destination MAC = MAC của next-hop/đích kế tiếp`:
     - Qua `R1` ở Scenario B: `(000A.F36A.E51B → 0030.A304.D101)` đổi thành `(00E0.F9E3.46B9 → 0030.A379.3D06)`.
     - Qua 3 router ở Scenario C:
       - Hop 1 (Sales): `000A.F36A.E51B → 0030.A304.D101`
       - Hop 2 (R1–R2): `0030.A304.D102 → 0003.E432.2B01`
       - Hop 3 (R2–R3): `0003.E432.2B02 → 0007.ECEC.E402`
       - Hop 4 (Marketing): `0007.ECEC.E401 → 000C.CF69.96A4`
4. **Router tầng 3 GIẢM `TTL` đi 1 tại mỗi chặng định tuyến (và tính lại IP Header Checksum):**
   - Scenario A (0 router): `TTL = 128` (không giảm).
   - Scenario B (1 router `R1`): `TTL` giảm `128` (Sales) → `127` (IT).
   - Scenario C (3 router `R1, R2, R3`): `TTL` giảm đều từng đơn vị qua mỗi router: **`128` (Hop 1) → `127` (Hop 2, sau R1) → `126` (Hop 3, sau R2) → `125` (Hop 4, sau R3)** nhằm ngăn gói tin lặp vô hạn nếu xảy ra routing loop.
5. **Tổng kết ngắn gọn:** Địa chỉ **IP** có tính **end-to-end** (không đổi qua toàn hành trình không NAT); địa chỉ **MAC** có tính **hop-by-hop** (thay đổi sau mỗi router, giữ nguyên qua switch); **TTL** giảm 1 tại mỗi router và không đổi qua switch.
