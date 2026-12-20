# Sơ đồ tham chiếu (Part 1)
Đây là sơ đồ thiết kế, **không** phải ảnh Logical Workspace. Dùng sơ đồ cùng cables.csv để dựng và chụp ảnh thật trong Packet Tracer. IP PC bên dưới là giai đoạn static, thay bằng lease DHCP sau Part 2.

```mermaid
flowchart LR
  subgraph HQ["Headquarters"]
    direction TB
    S1["PC-S1<br/>192.168.12.10"] ---|Fa0 ↔ Fa0/1| SW1["SW1<br/>Sales 192.168.12.0/25"]
    S2["PC-S2<br/>192.168.12.11"] ---|Fa0 ↔ Fa0/2| SW1
    IT["PC-IT1<br/>192.168.12.202"] ---|Fa0 ↔ Fa0/1| SW2["SW2<br/>IT 192.168.12.192/27"]
    SW1 ---|"Fa0/24 ↔ Fa0/0: 192.168.12.1"| R1["R1 (2811)"]
    SW2 ---|"Fa0/24 ↔ Fa1/0: 192.168.12.193"| R1
  end
  subgraph DC["Server room"]
    direction TB
    R2["R2 (2811)"] ---|"Fa1/0: 192.168.12.241 ↔ Fa0/24"| SW5["SW5<br/>Server 192.168.12.240/29"]
    SW5 ---|Fa0/1 ↔ Fa0| DNS["DHCP-DNS<br/>192.168.12.242"]
    SW5 ---|Fa0/2 ↔ Fa0| WEB["WEB<br/>192.168.12.243"]
  end
  subgraph BR["Branch office"]
    direction TB
    R3["R3 (2811)"] ---|"Fa0/0: 192.168.12.129 ↔ Fa0/24"| SW3["SW3<br/>Marketing 192.168.12.128/26"]
    R3 ---|"Fa1/0: 192.168.12.225 ↔ Fa0/24"| SW4["SW4<br/>HR 192.168.12.224/28"]
    SW3 ---|Fa0/1 ↔ Fa0| M1["PC-M1<br/>192.168.12.138"]
    SW3 ---|Fa0/2 ↔ Fa0| M2["PC-M2<br/>192.168.12.139"]
    SW4 ---|Fa0/1 ↔ Fa0| HR["PC-HR1<br/>192.168.12.234"]
  end
  R1 ---|"192.168.12.248/30<br/>Fa0/1 192.168.12.249 ↔ Fa0/0 192.168.12.250"| R2
  R2 ---|"192.168.12.252/30<br/>Fa0/1 192.168.12.253 ↔ Fa0/1 192.168.12.254"| R3
```

- Dùng copper crossover cho hai link router-router; còn lại copper straight-through.
- Cổng Fa1/0 trên cả ba router là module NM-1FE-TX. Subnet và IP đầy đủ có trong [VLSM.md](VLSM.md).
- Để tránh sơ đồ khó đọc, đặt nhãn subnet bằng Place Note (N), đặt nhãn IP từng cổng ngay gần đầu dây tương ứng.
