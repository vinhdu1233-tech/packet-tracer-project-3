"""Validate generated files and model forwarding; not a Packet Tracer test."""
import csv
import ipaddress as ip
import itertools
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
LEADER = ROOT / "leader"
DATA = json.loads((LEADER / "address_plan.json").read_text(encoding="utf-8"))
GROUP = json.loads((ROOT / "group.json").read_text(encoding="utf-8"))
XX = sum(int(m["last_digit"]) for m in GROUP["members"])
BASE = ip.ip_network(f"192.168.{XX}.0/24")
NETS = {s["subnet"]: ip.ip_network(s["network"] + s["prefix"]) for s in DATA["subnets"]}
EXPECTED = {"Sales": (0,25,100), "Marketing": (128,26,50), "IT":(192,27,25),
            "HR":(224,28,12), "Server":(240,29,5), "Link R1-R2":(248,30,2), "Link R2-R3":(252,30,2)}
ROUTERS = ("R1","R2","R3")
EXPECTED_PORTS = {
    "R1":{"FastEthernet0/0":1,"FastEthernet1/0":193,"FastEthernet0/1":249},
    "R2":{"FastEthernet0/0":250,"FastEthernet0/1":253,"FastEthernet1/0":241},
    "R3":{"FastEthernet0/0":129,"FastEthernet0/1":254,"FastEthernet1/0":225},
}
EXPECTED_HOSTS = {"PC-S1":10,"PC-S2":11,"PC-IT1":202,"PC-M1":138,"PC-M2":139,"PC-HR1":234,"DHCP-DNS":242,"WEB":243}

def read_config(router):
    interfaces, routes = {}, {}
    port = None
    for line in (LEADER/f"{router}_paste.txt").read_text().splitlines():
        if line.startswith("interface "):
            port = line.split()[1]
        elif line.startswith("ip address "):
            _,_,address,mask=line.split()
            interfaces[port] = ip.ip_interface(f"{address}/{mask}")
        elif line.startswith("ip route "):
            _,_,network,mask,hop=line.split()
            net=ip.ip_network(f"{network}/{mask}")
            if net in routes:
                raise ValueError(f"Duplicate route {router}: {net}")
            routes[net]=ip.ip_address(hop)
    return interfaces, routes

CONFIGS = {r:read_config(r) for r in ROUTERS}
ENDS = {e["device"]:e for e in DATA["endpoints"]}
def owner(address):
    found = [(r,p) for r,(interfaces,_) in CONFIGS.items() for p,i in interfaces.items() if i.ip==address]
    if len(found)!=1:
        raise ValueError(f"{address}: {found}")
    return found[0][0]

def forwarding(src, dst):
    target=ip.ip_address(dst["ip"])
    source_net=ip.ip_network(f'{src["ip"]}/{src["mask"]}',strict=False)
    if target in source_net:
        return []
    router=owner(ip.ip_address(src["gateway"]))
    hops=[]
    while router not in hops:
        hops.append(router)
        interfaces,routes=CONFIGS[router]
        if any(target in i.network for i in interfaces.values()):
            return hops
        matches=[n for n in routes if target in n]
        if not matches:
            raise ValueError(f"{router}: no matching route for {target}")
        hop_addr=routes[max(matches,key=lambda n:n.prefixlen)]
        if not any(hop_addr in i.network and hop_addr!=i.ip for i in interfaces.values()):
            raise ValueError(f"{router}: unreachable next hop {hop_addr}")
        router=owner(hop_addr)
    raise ValueError(f"Routing loop: {hops}")

class PlanTests(unittest.TestCase):
    def test_student_id_block(self):
        self.assertEqual(DATA["xx"],XX)
        self.assertEqual(DATA["block"],str(BASE))

    def test_exact_vlsm(self):
        self.assertEqual(set(NETS),set(EXPECTED))
        for name,(offset,prefix,hosts) in EXPECTED.items():
            with self.subTest(subnet=name):
                net=NETS[name]
                self.assertEqual(net,ip.ip_network(f"{BASE.network_address+offset}/{prefix}"))
                self.assertGreaterEqual(net.num_addresses-2,hosts)
                self.assertLess(net.num_addresses//2-2,hosts)

    def test_coverage_no_overlap(self):
        self.assertTrue(all(n.subnet_of(BASE) for n in NETS.values()))
        self.assertEqual(sum(n.num_addresses for n in NETS.values()),256)
        for a,b in itertools.combinations(NETS.values(),2):
            self.assertFalse(a.overlaps(b))

    def test_interfaces_cisco_config(self):
        all_addresses=[]
        for router,(interfaces,routes) in CONFIGS.items():
            lines=(LEADER/f"{router}_paste.txt").read_text().splitlines()
            self.assertIn(f"hostname {router}",lines)
            self.assertEqual(lines.count("no shutdown"),3)
            self.assertEqual(set(interfaces),set(EXPECTED_PORTS[router]))
            for port,address in interfaces.items():
                self.assertEqual(address.ip,BASE.network_address+EXPECTED_PORTS[router][port])
                self.assertIn(address.network,NETS.values())
                self.assertNotIn(address.ip,(address.network.network_address,address.network.broadcast_address))
                all_addresses.append(address.ip)
        self.assertEqual(len(set(all_addresses)),9)

    def test_static_route_exact_coverage(self):
        for r,(interfaces,routes) in CONFIGS.items():
            direct={i.network for i in interfaces.values()}
            self.assertEqual(len(direct),3)
            self.assertEqual(len(routes),4)
            self.assertEqual(set(routes),set(NETS.values())-direct)
            for addr in routes.values():
                self.assertNotEqual(owner(addr),r)
                self.assertTrue(any(addr in i.network for i in interfaces.values()))
            self.assertNotIn(ip.ip_network("0.0.0.0/0"),routes)

    def test_all_router_destinations(self):
        # Trace to a usable address in each remote subnet; in addition to PC paths,
        # explicitly includes remote /30s.
        for r,(interfaces,routes) in CONFIGS.items():
            first=next(iter(interfaces.values()))
            src={"ip":str(first.ip),"mask":str(first.netmask),"gateway":str(first.ip)}
            for net in routes:
                self.assertTrue(forwarding(src,{"ip":str(net.network_address+1)}))

    def test_endpoint_addressing(self):
        self.assertEqual(set(ENDS),set(EXPECTED_HOSTS))
        observed=[]
        for name,row in ENDS.items():
            net=NETS[row["subnet"]]
            address=ip.ip_address(row["ip"])
            self.assertEqual(address,BASE.network_address+EXPECTED_HOSTS[name])
            self.assertIn(address,net.hosts())
            self.assertEqual(row["mask"],str(net.netmask))
            self.assertEqual(row["gateway"],str(net.network_address+1))
            self.assertEqual(row["dns"],str(BASE.network_address+242))
            gateway=ip.ip_address(row["gateway"])
            self.assertNotEqual(address,gateway)
            self.assertTrue(any(i.ip==gateway and i.network==net for cfg,_ in CONFIGS.values() for i in cfg.values()))
            observed.append(address)
        self.assertEqual(len(set(observed)),8)

    def test_all_56_ordered_endpoint_paths(self):
        for a,b in itertools.permutations(ENDS.values(),2):
            with self.subTest(source=a["device"],target=b["device"]):
                hops=forwarding(a,b)
                self.assertLessEqual(len(hops),3)

    def test_scenario_hops(self):
        self.assertEqual(forwarding(ENDS["PC-S1"],ENDS["PC-S2"]),[])
        self.assertEqual(forwarding(ENDS["PC-S1"],ENDS["PC-IT1"]),["R1"])
        self.assertEqual(forwarding(ENDS["PC-S1"],ENDS["PC-M1"]),["R1","R2","R3"])

    def test_dhcp_pool_reference(self):
        self.assertEqual({p["pool"] for p in DATA["pools"]},{"Sales","Marketing","IT","HR"})
        for pool in DATA["pools"]:
            net=NETS[pool["pool"]]
            self.assertEqual(pool["gateway"],str(net.network_address+1))
            self.assertEqual(pool["start"],str(net.network_address+2))
            self.assertEqual(pool["max_users"],EXPECTED[pool["pool"]][2])
            self.assertEqual(ip.ip_address(pool["last"]),ip.ip_address(pool["start"])+pool["max_users"]-1)
            self.assertLess(ip.ip_address(pool["last"]),net.broadcast_address)

    def test_physical_connection_table(self):
        with (LEADER/"cables.csv").open() as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),15)
        ports=[(row["device"],row["port"]) for row in rows]+[(row["peer"],row["peer_port"]) for row in rows]
        self.assertEqual(len(ports),len(set(ports)))
        self.assertEqual(sum(row["cable"]=="Crossover" for row in rows),2)
        for r in ROUTERS:
            self.assertEqual(sum(dev==r for dev,p in ports),3)

if __name__=="__main__":
    unittest.main(verbosity=2)
