"""Generate the Project 3 VLSM plan and Cisco IOS paste scripts.
Uses Python's standard library only. Run from any directory.
The generated files are input configurations, not Packet Tracer exports.
"""
from pathlib import Path
from ipaddress import IPv4Network, IPv4Address
import csv
import json
import math

ROOT = Path(__file__).resolve().parents[1]
REQUIREMENTS = [
    ("Sales", 100), ("Marketing", 50), ("IT", 25), ("HR", 12),
    ("Server", 5), ("Link R1-R2", 2), ("Link R2-R3", 2),
]
# (router, port, network label, offset from network)
INTERFACES = [
    ("R1", "FastEthernet0/0", "Sales", 1),
    ("R1", "FastEthernet1/0", "IT", 1),
    ("R1", "FastEthernet0/1", "Link R1-R2", 1),
    ("R2", "FastEthernet0/0", "Link R1-R2", 2),
    ("R2", "FastEthernet0/1", "Link R2-R3", 1),
    ("R2", "FastEthernet1/0", "Server", 1),
    ("R3", "FastEthernet0/0", "Marketing", 1),
    ("R3", "FastEthernet0/1", "Link R2-R3", 2),
    ("R3", "FastEthernet1/0", "HR", 1),
]
ENDPOINTS = [
    ("PC-S1", "Sales", 10), ("PC-S2", "Sales", 11),
    ("PC-IT1", "IT", 10), ("PC-M1", "Marketing", 10),
    ("PC-M2", "Marketing", 11), ("PC-HR1", "HR", 10),
    ("DHCP-DNS", "Server", 2), ("WEB", "Server", 3),
]
ROUTERS = ("R1", "R2", "R3")
# Fixed topology R1 -- R2 -- R3, with next-hop router on the path to the LAN/link.
CABLES = [
    ("R1","Fa0/0","SW1","Fa0/24","Straight-through","Sales"),
    ("R1","Fa1/0","SW2","Fa0/24","Straight-through","IT"),
    ("R1","Fa0/1","R2","Fa0/0","Crossover","Link R1-R2"),
    ("R2","Fa0/1","R3","Fa0/1","Crossover","Link R2-R3"),
    ("R2","Fa1/0","SW5","Fa0/24","Straight-through","Server"),
    ("R3","Fa0/0","SW3","Fa0/24","Straight-through","Marketing"),
    ("R3","Fa1/0","SW4","Fa0/24","Straight-through","HR"),
    ("SW1","Fa0/1","PC-S1","Fa0","Straight-through","Sales"),
    ("SW1","Fa0/2","PC-S2","Fa0","Straight-through","Sales"),
    ("SW2","Fa0/1","PC-IT1","Fa0","Straight-through","IT"),
    ("SW5","Fa0/1","DHCP-DNS","Fa0","Straight-through","Server"),
    ("SW5","Fa0/2","WEB","Fa0","Straight-through","Server"),
    ("SW3","Fa0/1","PC-M1","Fa0","Straight-through","Marketing"),
    ("SW3","Fa0/2","PC-M2","Fa0","Straight-through","Marketing"),
    ("SW4","Fa0/1","PC-HR1","Fa0","Straight-through","HR"),
]
def group_data():
    group = json.loads((ROOT / "group.json").read_text(encoding="utf-8"))
    members = group["members"]
    if not 1 <= len(members) <= 3 or any(len(m["last_digit"]) != 1 or not m["last_digit"].isdigit() for m in members):
        raise ValueError("Expected 1–3 numeric last digits of student IDs")
    if sum(m["proposed_contribution"] for m in members) != 100:
        raise ValueError("Proposed contributions must add to 100")
    return members, sum(int(m["last_digit"]) for m in members)

def allocate(xx):
    block = IPv4Network(f"192.168.{xx}.0/24")
    offset = int(block.network_address)
    nets = {}
    for name, hosts in sorted(REQUIREMENTS, key=lambda pair: -pair[1]):
        bits = math.ceil(math.log2(hosts + 2))
        size = 2 ** bits
        offset = ((offset + size - 1) // size) * size
        net = IPv4Network((offset, 32 - bits))
        if not net.subnet_of(block):
            raise ValueError("VLSM requirements exceed /24")
        nets[name] = net
        offset += size
    return block, nets

def ip(net, n):
    return str(net.network_address + n)

def plan(xx):
    block, nets = allocate(xx)
    interfaces = [
        {"router":r, "port":p, "subnet":s, "ip":ip(nets[s],off), "mask":str(nets[s].netmask)}
        for r,p,s,off in INTERFACES
    ]
    endpoints = [
        {"device":d, "subnet":s, "ip":ip(nets[s],off), "mask":str(nets[s].netmask),
         "gateway":ip(nets[s],1), "dns":ip(nets["Server"],2), "mode":"Temporary static" if d.startswith("PC") else "Permanent static"}
        for d,s,off in ENDPOINTS
    ]
    connected = {r:{i["subnet"] for i in interfaces if i["router"]==r} for r in ROUTERS}
    routes = []
    for r in ROUTERS:
        for s, net in nets.items():
            if s in connected[r]:
                continue
            if r == "R1":
                neighbor, link = "R2", "Link R1-R2"
            elif r == "R3":
                neighbor, link = "R2", "Link R2-R3"
            elif s in ("Sales","IT"):
                neighbor, link = "R1", "Link R1-R2"
            else:
                neighbor, link = "R3", "Link R2-R3"
            hop = next(i["ip"] for i in interfaces if i["router"]==neighbor and i["subnet"]==link)
            routes.append({"router":r,"subnet":s,"network":str(net.network_address),"mask":str(net.netmask),"next_hop":hop,
                           "neighbor":neighbor})
    pools = [
        {"pool":s,"gateway":ip(nets[s],1),"dns":ip(nets["Server"],2),"start":ip(nets[s],2),
         "mask":str(nets[s].netmask),"max_users":need,"last":ip(nets[s],need+1)}
        for s,need in REQUIREMENTS if s in ("Sales","Marketing","IT","HR")
    ]
    return block, nets, interfaces, endpoints, routes, pools

def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

def generate():
    members, xx = group_data()
    block,nets,interfaces,endpoints,routes,pools = plan(xx)
    leader = ROOT/"leader"
    leader.mkdir(exist_ok=True)
    subnet_rows=[]
    for s, n in nets.items():
        need=dict(REQUIREMENTS)[s]
        subnet_rows.append({"subnet":s,"hosts_needed":need,"host_bits":32-n.prefixlen,"usable_hosts":n.num_addresses-2,
                            "prefix":f"/{n.prefixlen}","mask":str(n.netmask),"network":str(n.network_address),
                            "first_host":ip(n,1),"last_host":ip(n,n.num_addresses-2),"broadcast":str(n.broadcast_address),
                            "gateway":"-" if s.startswith("Link") else ip(n,1)})
    for name, rows in [("subnets.csv",subnet_rows),("interfaces.csv",interfaces),("endpoints.csv",endpoints),
                       ("static_routes.csv",routes),("dhcp_pools_reference.csv",pools)]:
        write_csv(leader/name,rows)
    write_csv(leader/"cables.csv",[dict(zip(("device","port","peer","peer_port","cable","subnet"),r)) for r in CABLES])
    for router in ROUTERS:
        lines=["enable","configure terminal",f"hostname {router}"]
        for i in interfaces:
            if i["router"]==router:
                lines += [f'interface {i["port"]}',f'ip address {i["ip"]} {i["mask"]}',"no shutdown","exit"]
        for route in routes:
            if route["router"]==router:
                lines.append(f'ip route {route["network"]} {route["mask"]} {route["next_hop"]}')
        lines += ["end"]
        (leader/f"{router}_paste.txt").write_text("\n".join(lines)+"\n",encoding="utf-8")
    for sw in range(1,6):
        (leader/f"SW{sw}_paste.txt").write_text(f"enable\nconfigure terminal\nhostname SW{sw}\nend\n",encoding="utf-8")
    # Machine-readable contract; services and hop-analysis use this same plan.
    data={"xx":xx,"block":str(block),"members":members,"subnets":subnet_rows,"interfaces":interfaces,
          "endpoints":endpoints,"routes":routes,"pools":pools,"domain":f"www.nhom{xx}.lab"}
    (leader/"address_plan.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    def table(rows, columns):
        return "\n".join(["| "+" | ".join(columns)+" |","| "+" | ".join(["---"]*len(columns))+" |"]+
                         ["| "+" | ".join(str(row[key]) for key in columns)+" |" for row in rows])
    md=f"""# VLSM và thiết kế địa chỉ (Part 1, Requirement 1)

XX = {' + '.join(m['last_digit'] for m in members)} = **{xx}**. Khối địa chỉ: **{block}**.

Công thức: chọn số host bits h nhỏ nhất sao cho 2^h - 2 ≥ số hosts yêu cầu; prefix = 32 - h.
Cấp phát giảm dần; kích thước lần lượt là {', '.join(str(n.num_addresses) for n in nets.values())} địa chỉ.
Tổng là {sum(n.num_addresses for n in nets.values())}/256 địa chỉ. Mỗi network bắt đầu đúng biên block;
broadcast của subnet trước nhỏ hơn network của subnet sau. Không có overlap và không còn block trống.

## Bảng subnet đầy đủ
{table(subnet_rows,list(subnet_rows[0]))}

## Interface router
{table(interfaces,list(interfaces[0]))}

## PC và server (giai đoạn static)
{table(endpoints,list(endpoints[0]))}

Sau khi kiểm tra routing xong, Member 2 chuyển tất cả PC sang DHCP. Thay nhãn PC bằng IP thực tế, không dùng cột static trong Part 3.

## Static routes
{table(routes,list(routes[0]))}

Mỗi router có 3 connected subnet và cần 4 static routes, bao gồm link /30 ở xa.
Không default route, không dynamic routing, không VLAN.
"""
    (leader/"VLSM.md").write_text(md,encoding="utf-8")
    print(f"Generated {block} with {len(nets)} subnets and {len(routes)} static routes.")

if __name__=="__main__":
    generate()
