# PROJECT 3: Static Routing, VLSM and IP/MAC Analysis

## Thông tin nhóm
| MSSV | Họ tên | Contribution (đề xuất, cần xác nhận) |
|---|---|---:|
| MSSV1 | Leader | 40% |
| MSSV2 | Member 2 | 30% |
| MSSV3 | Member 3 | 30% |
| | Tổng | 100% |

**Bản nháp nội dung leader. Không phải report nộp cuối.** Member 2 dựng/cấu hình Lab và dịch vụ; Member 3 kiểm thử static, bổ sung screenshot/evidence Part 1–2, thực hiện Part 3 và tổng hợp PDF. Chỉ sử dụng số liệu thu được từ chạy thật. Tỷ lệ đóng góp đề xuất cũ phải được nhóm xác nhận lại.

## Part 1. VLSM và Logical diagram
Nhóm sử dụng 192.168.12.0/24 vì XX = 7 + 0 + 5 = 12. Công thức chọn host bits h nhỏ nhất sao cho 2^h − 2 ≥ số hosts. Sales 100 → 7 bits (126 usable); Marketing 50 → 6 bits (62); IT 25 → 5 bits (30); HR 12 → 4 bits (14); Server 5 → 3 bits (6); mỗi link 2 → 2 bits (2).
VLSM cấp phát giảm dần và đúng biên network, dùng toàn bộ 256 địa chỉ. Các dải không chồng lấn do network tiếp theo luôn lớn hơn broadcast trước, bắt đầu đúng bội số block size.

### Bảng subnet đầy đủ
| subnet | hosts_needed | host_bits | usable_hosts | prefix | mask | network | first_host | last_host | broadcast | gateway |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Sales | 100 | 7 | 126 | /25 | 255.255.255.128 | 192.168.12.0 | 192.168.12.1 | 192.168.12.126 | 192.168.12.127 | 192.168.12.1 |
| Marketing | 50 | 6 | 62 | /26 | 255.255.255.192 | 192.168.12.128 | 192.168.12.129 | 192.168.12.190 | 192.168.12.191 | 192.168.12.129 |
| IT | 25 | 5 | 30 | /27 | 255.255.255.224 | 192.168.12.192 | 192.168.12.193 | 192.168.12.222 | 192.168.12.223 | 192.168.12.193 |
| HR | 12 | 4 | 14 | /28 | 255.255.255.240 | 192.168.12.224 | 192.168.12.225 | 192.168.12.238 | 192.168.12.239 | 192.168.12.225 |
| Server | 5 | 3 | 6 | /29 | 255.255.255.248 | 192.168.12.240 | 192.168.12.241 | 192.168.12.246 | 192.168.12.247 | 192.168.12.241 |
| Link R1-R2 | 2 | 2 | 2 | /30 | 255.255.255.252 | 192.168.12.248 | 192.168.12.249 | 192.168.12.250 | 192.168.12.251 | - |
| Link R2-R3 | 2 | 2 | 2 | /30 | 255.255.255.252 | 192.168.12.252 | 192.168.12.253 | 192.168.12.254 | 192.168.12.255 | - |

### Interface router
| router | port | subnet | ip | mask |
| --- | --- | --- | --- | --- |
| R1 | FastEthernet0/0 | Sales | 192.168.12.1 | 255.255.255.128 |
| R1 | FastEthernet1/0 | IT | 192.168.12.193 | 255.255.255.224 |
| R1 | FastEthernet0/1 | Link R1-R2 | 192.168.12.249 | 255.255.255.252 |
| R2 | FastEthernet0/0 | Link R1-R2 | 192.168.12.250 | 255.255.255.252 |
| R2 | FastEthernet0/1 | Link R2-R3 | 192.168.12.253 | 255.255.255.252 |
| R2 | FastEthernet1/0 | Server | 192.168.12.241 | 255.255.255.248 |
| R3 | FastEthernet0/0 | Marketing | 192.168.12.129 | 255.255.255.192 |
| R3 | FastEthernet0/1 | Link R2-R3 | 192.168.12.254 | 255.255.255.252 |
| R3 | FastEthernet1/0 | HR | 192.168.12.225 | 255.255.255.240 |

### PC và server (giai đoạn static)
| device | subnet | ip | mask | gateway | dns | mode |
| --- | --- | --- | --- | --- | --- | --- |
| PC-S1 | Sales | 192.168.12.10 | 255.255.255.128 | 192.168.12.1 | 192.168.12.242 | Temporary static |
| PC-S2 | Sales | 192.168.12.11 | 255.255.255.128 | 192.168.12.1 | 192.168.12.242 | Temporary static |
| PC-IT1 | IT | 192.168.12.202 | 255.255.255.224 | 192.168.12.193 | 192.168.12.242 | Temporary static |
| PC-M1 | Marketing | 192.168.12.138 | 255.255.255.192 | 192.168.12.129 | 192.168.12.242 | Temporary static |
| PC-M2 | Marketing | 192.168.12.139 | 255.255.255.192 | 192.168.12.129 | 192.168.12.242 | Temporary static |
| PC-HR1 | HR | 192.168.12.234 | 255.255.255.240 | 192.168.12.225 | 192.168.12.242 | Temporary static |
| DHCP-DNS | Server | 192.168.12.242 | 255.255.255.248 | 192.168.12.241 | 192.168.12.242 | Permanent static |
| WEB | Server | 192.168.12.243 | 255.255.255.248 | 192.168.12.241 | 192.168.12.242 | Permanent static |

Sau khi kiểm tra routing xong, Member 2 chuyển tất cả PC sang DHCP. Thay nhãn PC bằng IP thực tế, không dùng cột static trong Part 3.

 Dùng Cisco 2811 với NM-1FE-TX, 5 switch 2960, 6 PC, DHCP-DNS và WEB. Mỗi LAN có switch nối về một cổng router; các link R1–R2 và R2–R3 là /30. Hai link router-router dùng crossover, các link còn lại straight-through. Mỗi subnet là một broadcast domain riêng.

**Evidence cần bổ sung:** screenshot Logical Workspace chú thích tên devices, 7 network/prefix, mỗi router interface và IP thật của PC/server (sau DHCP); screenshot cổng Fa1/0 có trên mỗi router.

## Part 2 Requirement 1 — IP addressing
Cổng LAN router nhận first usable address, link /30 cấp địa chỉ thấp cho router số thấp hơn. DHCP-DNS = 192.168.12.242; WEB = 192.168.12.243; gateway 192.168.12.241; mask 255.255.255.248. PC ban đầu dùng network+10 hoặc +11. Sau routing test thì chuyển DHCP. Switch chỉ cấu hình hostname.

Cấu hình CLI dùng hostname, interface FastEthernet, ip address, no shutdown. Bộ lệnh thực hiện có trong leader/R1_paste.txt, R2_paste.txt, R3_paste.txt; đối chiếu với show running-config từ Lab.pkt thật trước khi đưa vào report.

**Evidence cần bổ sung:** 3 ảnh show ip interface brief có địa chỉ từng port và up/up, IP Configuration trên máy tính/server.

## Part 2 Requirement 2 — Static routing
Mỗi router nối trực tiếp 3 subnet; các subnet còn lại được khai báo bằng 4 static routes với next-hop là địa chỉ cổng của router kề. R1 gửi các mạng ở xa qua 192.168.12.250; R3 qua 192.168.12.253; R2 gửi Sales/IT qua 192.168.12.249 và Marketing/HR qua 192.168.12.254. Không dùng default route hay dynamic routing.

### Bảng 12 static routes
| router | subnet | network | mask | next_hop | neighbor |
| --- | --- | --- | --- | --- | --- |
| R1 | Marketing | 192.168.12.128 | 255.255.255.192 | 192.168.12.250 | R2 |
| R1 | HR | 192.168.12.224 | 255.255.255.240 | 192.168.12.250 | R2 |
| R1 | Server | 192.168.12.240 | 255.255.255.248 | 192.168.12.250 | R2 |
| R1 | Link R2-R3 | 192.168.12.252 | 255.255.255.252 | 192.168.12.250 | R2 |
| R2 | Sales | 192.168.12.0 | 255.255.255.128 | 192.168.12.249 | R1 |
| R2 | Marketing | 192.168.12.128 | 255.255.255.192 | 192.168.12.254 | R3 |
| R2 | IT | 192.168.12.192 | 255.255.255.224 | 192.168.12.249 | R1 |
| R2 | HR | 192.168.12.224 | 255.255.255.240 | 192.168.12.254 | R3 |
| R3 | Sales | 192.168.12.0 | 255.255.255.128 | 192.168.12.253 | R2 |
| R3 | IT | 192.168.12.192 | 255.255.255.224 | 192.168.12.253 | R2 |
| R3 | Server | 192.168.12.240 | 255.255.255.248 | 192.168.12.253 | R2 |
| R3 | Link R1-R2 | 192.168.12.248 | 255.255.255.252 | 192.168.12.253 | R2 |

 Kết quả dự kiến: 3 C (connected) + 4 S (static) subnet mỗi router; có thể có các L /32 local tùy phiên bản. Bảng ping chính thức lấy từ leader/ping_required.csv sau khi thử thật.

**Evidence cần bổ sung:** 3 screenshot show ip route; bảng ping OK/FAIL thực tế (không điền trước), screenshot ping.

## Part 2 Questions — Leader viết lý thuyết Q1–Q3, Member 3 thu evidence

### Q1. Số static routes và remote /30
Mỗi router cần 4 static routes vì có 7 subnet, 3 subnet directly connected. R1 cần route 192.168.12.252/30 qua R2 (192.168.12.250), dù link không có PC: các địa chỉ interface R2 Fa0/1 và R3 Fa0/1 thuộc mạng đó. Thiếu route và không có default route, gói đến .254 không có next-hop tại R1. Khi có route, gói chuyển R2 rồi đến cổng R3.
**Evidence:** ping .254 trước/sau khi bỏ và khôi phục route ở bản sao, highlight output và route.

### Q2. Thay Sales và IT bằng /24 trên R2
Trong topology này, nếu thay hai route Sales /25 và IT /27 bằng route 192.168.12.0/24 đến R1, các đích hợp lệ vẫn được chuyển đúng: Marketing /26, HR /28 và các connected subnet có prefix dài hơn nên thắng /24 theo longest prefix match. Sales/IT không có route cụ thể hơn tại R2 nên đi R1. Tuy nhiên đề bắt buộc liệt kê đủ các subnet cụ thể: không áp dụng cấu hình /24 thay thế trong Lab.pkt nộp. Khôi phục hai route riêng.
**Evidence:** ảnh route table ở bản thử, ping tới Sales/IT và Marketing/HR, ảnh khôi phục.

### Q3. Hai port R1 cùng subnet
Nếu nhập 192.168.12.2/25 vào Fa1/0 trong khi Fa0/0 dùng 192.168.12.1/25, IOS thường báo network overlaps với FastEthernet0/0. Hai routed interface đại diện hai broadcast domain khác nhau; subnet chồng lấn khiến lựa chọn cổng egress không rõ ràng. Phải giữ Fa1/0 là 192.168.12.193/27.
**Evidence:** chụp thông báo thực tế trên bản sao, sau đó giữ cấu hình chuẩn.

## Part 2 Requirement 3, Q4–5
Member 2 bổ sung cấu hình DHCP relay, 4 pools, lease thật, DNS và Web, kết quả ping sau DHCP; 5 câu hỏi Part 2 đều phải có evidence. Bảng thành viên trên website phải trùng trang đầu.

## Part 3
Member 3 bổ sung MAC từng interface, dữ liệu thực tế các scenario A/B/C, các bảng hop, ảnh PDU highlight và 7 câu trả lời. Kết luận phải trỏ tới ô bảng; không chép giá trị dự kiến thành quan sát thực.
