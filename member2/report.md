# Part 2 – Requirement 3 và Câu 4–5 (Member 2 – Nhóm 12)

> **Trạng thái:** Đã hoàn thành thực nghiệm đầy đủ trên **Cisco Packet Tracer 9.2.0**, xuất cấu hình thực tế `Config/R1.txt`, `Config/R2.txt`, `Config/R3.txt`, lưu checkpoint tĩnh `Lab_static.pkt` và bản hoàn chỉnh sau dịch vụ `Lab.pkt` (`Config/Lab.pkt`). Mọi địa chỉ IP, MAC, cổng tạm thời, cờ TCP, TTL và trạng thái ping bên dưới đều là **số liệu đo thật** từ file lab.
>
> **Lưu ý nhóm:** Tỷ lệ đóng góp đề xuất **40% / 30% / 30%** trên trang Web (`private/index.html`) theo `docs/REPORT_DRAFT.md` cần được cả nhóm xác nhận lại để trùng khớp trang đầu báo cáo `Report.pdf` trước khi nộp. Không đưa `Lab.pkt`, `private/index.html` hoặc ảnh web có MSSV/họ tên thật lên repository công khai.

---

## 1. Hoàn tất mạng tĩnh (`Lab_static.pkt`) và kiểm tra nền tảng

Trước khi cấu hình dịch vụ, toàn bộ topology và mạng tĩnh đã được hoàn thiện và đối chiếu 100% với `leader/cables.csv`, `leader/VLSM.md` và `leader/endpoints.csv`:

- **Kiểm tra 15 kết nối cáp:** Đối chiếu bằng `show cdp neighbors` và `Workspace List → Links` — đủ 15 dây (2 Copper Cross-Over giữa R1–R2 và R2–R3; 13 Copper Straight-Through), đúng cổng (gồm 3 cổng `FastEthernet1/0` từ module `NM-1FE-TX` trên R1, R2, R3), tất cả trạng thái `Green` (`up/up`).
- **Router (`R1`, `R2`, `R3`):** 9 cổng đang dùng đều `up/up`, mỗi router có đủ **7 subnet** trong bảng định tuyến (`3 C` trực tiếp + `4 S` tuyến tĩnh), `Gateway of last resort is not set` (không dùng default route hay định tuyến động).
  - Minh chứng: `evidence/02_R1_ifbrief_route.png`, `evidence/02_R2_ifbrief_route.png`, `evidence/02_R3_ifbrief_route.png`.
- **Switch (`SW1`–`SW5`):** Đổi đồng bộ cả Display Name và IOS `hostname` (`Switch0→SW1`, `Switch1→SW2`, `Switch2→SW3`, `Switch3→SW4`, `Switch4→SW5`), không đặt IP hay VLAN, đã lưu `copy running-config startup-config`.
- **Thiết bị đầu cuối (giai đoạn tĩnh):** Đổi tên và gán IP tĩnh tạm thời theo `leader/endpoints.csv`, DNS `192.168.12.242`; thêm chú thích 7 subnet, 9 cổng router và 8 IP đầu cuối trên Logical Workspace (`evidence/01_topology_static.png`).
- **Kiểm tra định tuyến tĩnh:** Ping từ `PC-S1` (`192.168.12.10/25`) tới gateway (`192.168.12.1`, TTL=255), cùng LAN (`192.168.12.11`, TTL=128), khác LAN (`192.168.12.202`, `.138`, `.139`, `.234`), hai server (`.242`, `.243`) và remote `/30` (`192.168.12.254`, 4/4, TTL=253) đều đạt **OK**. Đã lưu checkpoint **`Lab_static.pkt`** để Member 3 chạy acceptance test 42 ping tĩnh (`leader/ping_static.csv`) và thu minh chứng Q1–Q3.

---

## 2. Cấu hình dịch vụ DHCP, Relay Agent, DNS và Web (Part 2 – Requirement 3)

### 2.1. Địa chỉ tĩnh cố định của 2 máy chủ và tách biệt dịch vụ

Hai máy chủ thuộc subnet **Server (`192.168.12.240/29`)**, giữ nguyên IP tĩnh cố định (`Static`) trong suốt bài lab:

| Máy chủ | IPv4 | Subnet Mask | Default Gateway | DNS Server | Dịch vụ bật (On) | Dịch vụ tắt (Off) | Minh chứng |
|---|---|---|---|---|---|---|---|
| **DHCP-DNS** | `192.168.12.242` | `255.255.255.248` | `192.168.12.241` | `192.168.12.242` | **DHCP**, **DNS** | HTTP, HTTPS, TFTP, SYSLOG, NTP, EMAIL, FTP, các dịch vụ khác | `evidence/03_DHCP-DNS_ipcfg.png`, `evidence/04_DHCP-DNS_pools.png`, `evidence/04_DHCP-DNS_dns_record.png` |
| **WEB** | `192.168.12.243` | `255.255.255.248` | `192.168.12.241` | `192.168.12.242` | **HTTP** | HTTPS, DHCP, DNS, TFTP, SYSLOG, NTP, EMAIL, FTP, các dịch vụ khác | `evidence/03_WEB_ipcfg.png`, `evidence/04_WEB_http_index.png` |

### 2.2. Cấu hình 4 DHCP pools trên `DHCP-DNS`

Trên máy chủ `DHCP-DNS`, bật **DHCP Service = On**, đặt `serverPool` mặc định có `Maximum Number of Users = 0` để không cấp nhầm địa chỉ trên mạng Server, và tạo đủ **4 pool** đúng theo `leader/dhcp_pools_reference.csv` (`Start IP = network + 2` ngay sau gateway, `Maximum Number of Users` bằng đúng số host yêu cầu, không chạm địa chỉ broadcast):

| Pool Name | Default Gateway | DNS Server | Start IP Address | Last Pool IP | Subnet Mask | Max Users |
|---|---|---|---|---|---|---:|
| **Sales** | `192.168.12.1` | `192.168.12.242` | `192.168.12.2` | `192.168.12.101` | `255.255.255.128` | 100 |
| **Marketing** | `192.168.12.129` | `192.168.12.242` | `192.168.12.130` | `192.168.12.179` | `255.255.255.192` | 50 |
| **IT** | `192.168.12.193` | `192.168.12.242` | `192.168.12.194` | `192.168.12.218` | `255.255.255.224` | 25 |
| **HR** | `192.168.12.225` | `192.168.12.242` | `192.168.12.226` | `192.168.12.237` | `255.255.255.240` | 12 |

Ví dụ ở subnet HR (`192.168.12.224/28`), dải host hợp lệ là `.225`–`.238`, broadcast là `.239`. Gateway chiếm `.225`, pool cấp tối đa 12 máy từ `.226` đến `.237` (còn dư `.238`, không vượt broadcast `.239`). Minh chứng: `evidence/04_DHCP-DNS_pools.png`.

### 2.3. Cấu hình DHCP Relay Agent (`ip helper-address`) trên `R1` và `R3`

Bốn cổng LAN có PC (`R1 Fa0/0`, `R1 Fa1/0`, `R3 Fa0/0`, `R3 Fa1/0`) được cấu hình relay agent trỏ tới `192.168.12.242` bằng bộ lệnh thực thi sau (trên cả `R1` và `R3`):

```text
enable
configure terminal
interface FastEthernet0/0
 ip helper-address 192.168.12.242
 exit
interface FastEthernet1/0
 ip helper-address 192.168.12.242
 exit
end
show running-config | include helper
copy running-config startup-config
```

Kết quả kiểm tra `show running-config | include interface FastEthernet|ip helper-address` trên cả `R1` và `R3` xác nhận đúng 2 cổng `Fa0/0` và `Fa1/0` có `ip helper-address 192.168.12.242`, cổng link `/30` (`Fa0/1`) không có helper. Đã lưu vào `startup-config` (`[OK]`) và đối chiếu với bản xuất `Config/R1.txt`, `Config/R3.txt`. Minh chứng: `evidence/05_R1_helper.png`, `evidence/05_R3_helper.png`.

### 2.4. Cấu hình DNS và Web

- **DNS (trên `DHCP-DNS`):** Bật **DNS Service = On**, tạo bản ghi **A Record**: `www.nhom12.lab` → `192.168.12.243` (`evidence/04_DHCP-DNS_dns_record.png`).
- **Web (trên `WEB`):** Bật **HTTP Service = On** (tắt HTTPS và mọi dịch vụ khác), cập nhật `index.html` (523 bytes) từ `private/index.html` chứa bảng 3 cột `Student ID – Full name – Contribution (%)` với tổng đóng góp bằng `100%` (`40% + 30% + 30%`, `evidence/04_WEB_http_index.png`).

### 2.5. Kết quả cấp phát DHCP thực tế cho 6 PC (`member2/actual_leases.csv`)

Sau khi chuyển toàn bộ 6 PC từ Static sang DHCP, kết quả đo thật bằng `ipconfig /all` như sau (đã cập nhật đầy đủ lên sơ đồ Logical Workspace trong `Lab.pkt`, minh chứng `evidence/01_topology_dhcp.png`):

| Thiết bị | LAN | Physical Address (MAC) | IPv4 thực tế (DHCP) | Subnet Mask | Default Gateway | DHCP Server | DNS Server | Trạng thái | Minh chứng |
|---|---|---|---|---|---|---|---|---|---|
| **PC-S1** | Sales | `000A.F36A.E51B` | `192.168.12.2` | `255.255.255.128` | `192.168.12.1` | `192.168.12.242` | `192.168.12.242` | OK | `evidence/06_PC-S1_ipconfig.png` |
| **PC-S2** | Sales | `0090.0C1B.9B87` | `192.168.12.3` | `255.255.255.128` | `192.168.12.1` | `192.168.12.242` | `192.168.12.242` | OK | `evidence/06_PC-S2_ipconfig.png` |
| **PC-IT1** | IT | `0030.A379.3D06` | `192.168.12.194` | `255.255.255.224` | `192.168.12.193` | `192.168.12.242` | `192.168.12.242` | OK | `evidence/06_PC-IT1_ipconfig.png` |
| **PC-M1** | Marketing | `000C.CF69.96A4` | `192.168.12.130` | `255.255.255.192` | `192.168.12.129` | `192.168.12.242` | `192.168.12.242` | OK | `evidence/06_PC-M1_ipconfig.png` |
| **PC-M2** | Marketing | `0001.630A.7CCD` | `192.168.12.131` | `255.255.255.192` | `192.168.12.129` | `192.168.12.242` | `192.168.12.242` | OK | `evidence/06_PC-M2_ipconfig.png` |
| **PC-HR1** | HR | `0001.645C.53CA` | `192.168.12.226` | `255.255.255.240` | `192.168.12.225` | `192.168.12.242` | `192.168.12.242` | OK | `evidence/06_PC-HR1_ipconfig.png` |

> **Ghi chú bàn giao cho Member 3 (Part 3):** Khi mở lại `Lab.pkt` từ đầu, hai PC cùng LAN (`PC-S1`/`PC-S2` ở Sales và `PC-M1`/`PC-M2` ở Marketing) cùng gửi DHCP Discover khi khởi động nên thứ tự nhận `.2`/`.3` hoặc `.130`/`.131` có thể đổi chỗ tùy thứ tự gói đến server. Trước khi ghi bảng Part 3, cần chạy `ipconfig` để lấy đúng IP thực tế tại phiên đó.

---

## 3. Câu 4 (Part 2) – Phân tích gói DHCP Discover trước và sau khi qua R1

### 3.1. Số liệu quan sát thực tế trong Simulation Mode (Packet Tracer 9.2.0)

Bật **Simulation Mode**, lọc duy nhất giao thức **DHCP**, chuyển `PC-S1` từ Static sang DHCP để tạo bản tin **DHCP Discover** mới. Gói đi theo đường `PC-S1 → SW1 → R1 → R2 → SW5 → DHCP-DNS` (`evidence/09_Q4_sim_events.png`). Kiểm tra **PDU Information at Device: R1** (sự kiện `t = 0.002s`, `SW1 → R1`) ở cả hai tab **Inbound PDU Details** và **Outbound PDU Details** (cùng bản tin Discover của `PC-S1`: `IP ID = 0x0021`, `CLIENT HARDWARE ADDRESS = 000A.F36A.E51B`, `OP = 0x0000000000000001` BOOTREQUEST):

| Trường gói tin (PDU Details tại R1) | Trước R1 – Inbound (`PC-S1 → R1 Fa0/0`) | Sau R1 – Outbound (`R1 Fa0/1 → DHCP-DNS`) | Thay đổi quan sát được |
|---|---|---|---|
| **Ethernet II SRC MAC → DST MAC** | `000A.F36A.E51B` → `FFFF.FFFF.FFFF` | `0030.A304.D102` → `0003.E432.2B01` | Đổi từ frame broadcast lớp 2 sang unicast từ `R1 Fa0/1` tới `R2 Fa0/0` |
| **IP Source Address (`SRC IP`)** | **`0.0.0.0`** | **`192.168.12.1`** | Đổi từ `0.0.0.0` (chưa có IP) sang IP cổng nhận `R1 Fa0/0` (`192.168.12.1`) |
| **IP Destination Address (`DST IP`)** | **`255.255.255.255`** | **`192.168.12.242`** | Đổi từ limited broadcast sang unicast tới `DHCP-DNS` theo `ip helper-address` |
| **IP ID / Protocol / TTL** | `0x0021` / `0x11` (UDP) / `128` | `0x0021` / `0x11` (UDP) / `128` | Cùng bản tin được chuyển tiếp qua relay agent |
| **UDP Source Port → Dest Port** | **`68 → 67`** | **`68 → 67`** *(quan sát thật trên PT 9.2.0)* | Trên Packet Tracer 9.2.0 giữ `68 → 67` (ghi chú: theo RFC 2131 / IOS thật, relay thường gửi `67 → 67`) |
| **DHCP `RELAY AGENT ADDRESS` (`giaddr`)** | **`0.0.0.0`** | **`192.168.12.1`** | R1 ghi IP cổng nhận LAN (`R1 Fa0/0 = 192.168.12.1`) vào trường `giaddr` |
| **DHCP `CLIENT HARDWARE ADDRESS`** | `000A.F36A.E51B` | `000A.F36A.E51B` | Giữ nguyên MAC của `PC-S1` để server nhận diện client |

- **Minh chứng có đánh dấu trường:**
  - `evidence/09_Q4_sim_events.png` (Event List lọc DHCP từ `PC-S1` tới `DHCP-DNS` và DHCP Offer trả về tại `t = 1.514s`).
  - `evidence/09_Q4_R1_OSI_compare.png` (OSI Model In Layers vs Out Layers tại R1).
  - `evidence/09_Q4_R1_Inbound_vs_Outbound_IP_UDP.png` (Inbound vs Outbound: đánh dấu `SRC IP`, `DST IP`, `UDP 68 → 67`).
  - `evidence/09_Q4_R1_Inbound_vs_Outbound_giaddr.png` (Inbound vs Outbound: đánh dấu `RELAY AGENT ADDRESS` `0.0.0.0 → 192.168.12.1` và `CLIENT HARDWARE ADDRESS`).

### 3.2. Giải thích cơ chế broadcast → unicast và cách DHCP server chọn pool

1. **Chuyển từ broadcast sang unicast:** Khi `PC-S1` chưa có địa chỉ IP, máy gửi gói **DHCP Discover** với `SRC IP = 0.0.0.0`, `DST IP = 255.255.255.255`, `DST MAC = FFFF.FFFF.FFFF` (broadcast trong LAN Sales). Theo nguyên tắc định tuyến, router **không** chuyển tiếp gói broadcast sang subnet khác. Nhờ lệnh `ip helper-address 192.168.12.242` trên cổng nhận `R1 Fa0/0`, R1 đóng vai trò **DHCP Relay Agent**: thay `DST IP` thành địa chỉ unicast `192.168.12.242` của máy chủ `DHCP-DNS`, đặt `SRC IP = 192.168.12.1`, rồi định tuyến gói qua `Fa0/1` → `R2` → `SW5` → `DHCP-DNS`.
2. **Cách server chọn đúng pool dựa vào `giaddr`:** Trước khi chuyển tiếp, R1 điền IP của **chính cổng LAN đã nhận bản tin Discover** vào trường **`giaddr` (`RELAY AGENT ADDRESS`)** trong phần header DHCP. Với `PC-S1` thuộc Sales, R1 nhận qua `Fa0/0` nên ghi `giaddr = 192.168.12.1`. Khi `DHCP-DNS` nhận gói, nó so khớp `giaddr` với subnet mask của các pool hiện có:
   - `192.168.12.1` AND `255.255.255.128` = `192.168.12.0/25` → trùng khớp pool **Sales**, nên server cấp IP từ pool Sales (`192.168.12.2/25`, gateway `.1`, DNS `.242`).
   - Tương tự, nếu yêu cầu đến từ `PC-IT1` (vào `R1 Fa1/0`), R1 ghi `giaddr = 192.168.12.193` → thuộc `192.168.12.192/27` → server chọn pool **IT**; nếu từ `PC-M1`/`PC-M2` (vào `R3 Fa0/0`), R3 ghi `giaddr = 192.168.12.129` → chọn pool **Marketing**; nếu từ `PC-HR1` (vào `R3 Fa1/0`), R3 ghi `giaddr = 192.168.12.225` → chọn pool **HR**. Địa chỉ cổng transit `/30` (`R1 Fa0/1 = .249`) không xác định LAN nguồn của client nên không được dùng làm `giaddr`.

---

## 4. Câu 5 (Part 2) – Thứ tự giao thức khi mở `http://www.nhom12.lab`

### 4.1. Thí nghiệm thực tế trong Simulation Mode (cache ARP và DNS đều trống)

Trên `PC-S1` (`192.168.12.2/25`, sau khi nhận DHCP và **chưa từng** chạy `nslookup` hay mở trình duyệt), xóa bảng ARP bằng `arp -d` (xác nhận `arp -a` → `No ARP Entries Found`). Chuyển sang **Simulation Mode**, lọc 4 giao thức **`ARP`, `DNS`, `TCP`, `HTTP`**, sau đó mở **Web Browser** truy cập `http://www.nhom12.lab`.

Dòng thời gian và giá trị gói tin thực tế quan sát được từ `t = 0.000s` đến `t = 0.042s`:

| Thứ tự | Thời gian (s) | Giao thức | Tầng (Kurose) | Giao thức vận chuyển & Cổng thực tế | Diễn biến và giá trị đo thật trong PDU Details | Minh chứng |
|---:|---|---|---|---|---|---|
| **1** | `0.000 – 0.004` | **ARP** | Link layer (L2, `EtherType 0x0806`) | Không dùng TCP/UDP | `PC-S1` (`192.168.12.2`) cần gửi DNS tới `192.168.12.242` (khác subnet `/25`) nên phải biết MAC của Default Gateway `192.168.12.1`. `PC-S1` phát **ARP Request** (`OPCODE 0x0001`, `TARGET IP: 192.168.12.1`, `DST MAC: FFFF.FFFF.FFFF`); `R1 Fa0/0` trả **ARP Reply** (`OPCODE 0x0002`, `SOURCE MAC: 0030.A304.D101`). | `evidence/10_Q5_sim_events_arp_dns.png`, `evidence/10_Q5_ARP_Request_Reply.png` |
| **2** | `0.004 – 0.014` | **DNS** | Application layer (L7) | **UDP**: `1025 → 53` (Query), `53 → 1025` (Response) | `PC-S1` gửi **DNS Query** (`Transaction ID: 0xe0e0`, `QDCOUNT: 1`, `NAME: www.nhom12.lab`, `TYPE: 1` bản ghi A) tới `DHCP-DNS` (`192.168.12.242`). `DHCP-DNS` phản hồi **DNS Response** (`ANCOUNT: 1`, `TTL: 86400`, `LENGTH: 4`, **`IP: 192.168.12.243`**). | `evidence/10_Q5_sim_events_arp_dns.png`, `evidence/10_Q5_DNS_Query_Answer.png` |
| **3** | `0.014 – 0.029` | **TCP** (3-way handshake) | Transport layer (L4, `IP PRO 0x06`) | **TCP**: `1025 ↔ 80` | Sau khi biết IP của `WEB` (`192.168.12.243`), `PC-S1` thiết lập kết nối TCP tin cậy tới cổng `80`: <br>• **SYN** (`1025 → 80`, `SEQ=0, ACK=0`, `FLAGS: 0b00000010`)<br>• **SYN-ACK** (`80 → 1025`, `SEQ=0, ACK=1`, `FLAGS: 0b00010010`)<br>• **ACK** (`1025 → 80`, `SEQ=1, ACK=1`, `FLAGS: 0b00010000`) | `evidence/10_Q5_sim_events_tcp_http.png`, `evidence/10_Q5_TCP_3way_handshake.png` |
| **4** | `0.024 – 0.036` | **HTTP** | Application layer (L7) | **TCP**: `1025 → 80` (Request), `80 → 1025` (Response) | Trên kết nối TCP đã mở, trình duyệt gửi **HTTP REQUEST** (`GET /`, `TCP 1025 → 80`, `SEQ=1, ACK=1`, `FLAGS: 0b00011000` PSH+ACK). Máy chủ `WEB` trả về **HTTP RESPONSE** (`200 OK`, `TCP 80 → 1025`, `SEQ=557, ACK=104`, `FLAGS: 0b00011000`, **`Content-Length: 523`** đúng kích thước `index.html`) kèm mã HTML bảng thông tin 3 thành viên. Sau đó hai bên đóng kết nối bằng gói **TCP FIN/ACK** (`t = 0.032 – 0.042s`). | `evidence/10_Q5_sim_events_tcp_http.png`, `evidence/10_Q5_HTTP_GET_200.png`, `evidence/08_PC-S1_web.png` |

### 4.2. Ghi chú về tầng mạng và ảnh hưởng của cache

- Ở **Network layer (L3)**, **IPv4** chịu trách nhiệm định tuyến toàn bộ các gói DNS, TCP và HTTP xuyên qua các mạng trung gian (`Sales → R1 → Link R1-R2 → R2 → Server LAN` và ngược lại; TTL giảm 1 qua mỗi router, ví dụ `TTL = 128 → 126` khi gói TCP SYN từ `PC-S1` tới `WEB`).
- Nếu bảng **ARP cache** hoặc **DNS cache** trên PC đã có sẵn mục tương ứng từ lần truy cập trước (hoặc đã chạy `nslookup` trước khi mở trình duyệt), bước **ARP** hoặc **DNS** tương ứng sẽ không cần phát lại ở lần truy cập tiếp theo.

---

## 5. Kiểm chứng dịch vụ từ 4 LAN và 42 lượt ping sau DHCP

### 5.1. Kiểm chứng dịch vụ từ 4 LAN (`member2/services.csv`)

Kiểm tra thực tế trên ít nhất 1 PC thuộc mỗi LAN (`PC-S1` – Sales, `PC-IT1` – IT, `PC-M1` – Marketing, `PC-HR1` – HR):

| PC | LAN | `ipconfig /all` (DHCP) | `nslookup www.nhom12.lab` | Browser `http://www.nhom12.lab` | Minh chứng |
|---|---|---|---|---|---|
| **PC-S1** | Sales | OK (`192.168.12.2/25`, GW `.1`, DNS `.242`) | OK (`192.168.12.243`) | OK (bảng 3 thành viên, tổng 100%) | `evidence/06_PC-S1_ipconfig.png`, `evidence/07_PC-S1_nslookup.png`, `evidence/08_PC-S1_web.png` |
| **PC-IT1** | IT | OK (`192.168.12.194/27`, GW `.193`, DNS `.242`) | OK (`192.168.12.243`) | OK (bảng 3 thành viên, tổng 100%) | `evidence/06_PC-IT1_ipconfig.png`, `evidence/07_PC-IT1_nslookup.png`, `evidence/08_PC-IT1_web.png` |
| **PC-M1** | Marketing | OK (`192.168.12.130/26`, GW `.129`, DNS `.242`) | OK (`192.168.12.243`) | OK (bảng 3 thành viên, tổng 100%) | `evidence/06_PC-M1_ipconfig.png`, `evidence/07_PC-M1_nslookup.png`, `evidence/08_PC-M1_web.png` |
| **PC-HR1** | HR | OK (`192.168.12.226/28`, GW `.225`, DNS `.242`) | OK (`192.168.12.243`) | OK (bảng 3 thành viên, tổng 100%) | `evidence/06_PC-HR1_ipconfig.png`, `evidence/07_PC-HR1_nslookup.png`, `evidence/08_PC-HR1_web.png` |

### 5.2. Kết quả 42 lượt ping có hướng sau DHCP (`member2/ping_dhcp.csv`)

Từ mỗi PC trong 6 PC, ping lần lượt 5 PC còn lại (dùng đúng IP DHCP thực tế) và 2 máy chủ (`192.168.12.242`, `192.168.12.243`): **42/42 lượt đạt OK (4/4 gói trả lời, 0% loss)**, giá trị TTL khớp chính xác số router đi qua:

| Nguồn \ Đích | PC-S1 (`.2`) | PC-S2 (`.3`) | PC-IT1 (`.194`) | PC-M1 (`.130`) | PC-M2 (`.131`) | PC-HR1 (`.226`) | DHCP-DNS (`.242`) | WEB (`.243`) | Minh chứng |
|---|---|---|---|---|---|---|---|---|---|
| **PC-S1** | — | OK (TTL=128) | OK (TTL=127) | OK (TTL=125) | OK (TTL=125) | OK (TTL=125) | OK (TTL=126) | OK (TTL=126) | `evidence/11_ping_dhcp_PC-S1.png` |
| **PC-S2** | OK (TTL=128) | — | OK (TTL=127) | OK (TTL=125) | OK (TTL=125) | OK (TTL=125) | OK (TTL=126) | OK (TTL=126) | `evidence/11_ping_dhcp_PC-S2.png` |
| **PC-IT1** | OK (TTL=127) | OK (TTL=127) | — | OK (TTL=125) | OK (TTL=125) | OK (TTL=125) | OK (TTL=126) | OK (TTL=126) | `evidence/11_ping_dhcp_PC-IT1.png` |
| **PC-M1** | OK (TTL=125) | OK (TTL=125) | OK (TTL=125) | — | OK (TTL=128) | OK (TTL=127) | OK (TTL=126) | OK (TTL=126) | `evidence/11_ping_dhcp_PC-M1.png` |
| **PC-M2** | OK (TTL=125) | OK (TTL=125) | OK (TTL=125) | OK (TTL=128) | — | OK (TTL=127) | OK (TTL=126) | OK (TTL=126) | `evidence/11_ping_dhcp_PC-M2.png` |
| **PC-HR1** | OK (TTL=125) | OK (TTL=125) | OK (TTL=125) | OK (TTL=127) | OK (TTL=127) | — | OK (TTL=126) | OK (TTL=126) | `evidence/11_ping_dhcp_PC-HR1.png` |

---

## 6. Danh mục bàn giao của Member 2 cho nhóm / Member 3

- **Checkpoint tĩnh:** `Lab_static.pkt` (cho Member 3 chạy 42 ping tĩnh `leader/ping_static.csv` và thu minh chứng Q1–Q3 trên bản sao).
- **Bản Packet Tracer cuối sau dịch vụ:** `Lab.pkt` và `Config/Lab.pkt` (đã kiểm tra mở lại từ đầu trong Cisco Packet Tracer 9.2.0: switch giữ hostname `SW1`–`SW5`, router giữ đủ cấu hình + helper, PC tự nhận DHCP, `nslookup` và Web hoạt động bình thường).
- **3 tệp xuất Running Config:** `Config/R1.txt`, `Config/R2.txt`, `Config/R3.txt` (đã kiểm tra đầy đủ `hostname`, 3 interface `Fa0/0`, `Fa0/1`, `Fa1/0`, 4 dòng `ip route`, không có default route, và 2 dòng `ip helper-address 192.168.12.242` trên `R1` và `R3`).
- **Dữ liệu đo thực tế:** `member2/actual_leases.csv` (6/6 OK), `member2/services.csv` (4/4 LAN OK), `member2/ping_dhcp.csv` (42/42 OK).
- **Ảnh minh chứng đã đánh dấu trường:** Toàn bộ thư mục `evidence/` (42 ảnh có khung highlight + chú giải trường theo rubric; 77 ảnh gốc chưa đánh dấu lưu trong `evidence/raw/` để đối chiếu).
- **Báo cáo phần Member 2:** `member2/report.md` (tệp này).
