# Network Patterns Reference

Common network failure patterns and their identification using RouterCLI Pro.

## Table of Contents

- [Link Flapping](#link-flapping)
- [Routing Protocol Issues](#routing-protocol-issues)
- [Hardware Failures](#hardware-failures)
- [Configuration Errors](#configuration-errors)
- [Capacity Issues](#capacity-issues)
- [Security Incidents](#security-incidents)
- [Spanning Tree Problems](#spanning-tree-problems)
- [DNS/DHCP Issues](#dnsdhcp-issues)

## Link Flapping

### Symptoms
- Intermittent connectivity losses
- Services randomly disconnecting
- Packet loss during transfers

### Detection Commands
```bash
routercli exec --device <device> --command "show logging | include UPDOWN"
routercli exec --device <device> --command "show interfaces"
routercli exec --device <device> --command "show interfaces counters errors"
```

### Patterns to Look For
- Repeated `%LINEPROTO-5-UPDOWN: Line protocol on Interface X, changed state to up/down` messages
- High input/output errors on interface
- CRC errors or alignment errors
- Carrier transitions > 0

### Common Root Causes
1. **Physical layer** - Bad cable, dirty fiber, loose connector
2. **Duplex mismatch** - One side auto, other side hardcoded
3. **Bad SFP/GBIC** - Failing transceiver
4. **Speed/duplex negotiation issues**
5. **Electrical interference**

### Resolution Steps
1. Check physical connections
2. Replace cables
3. Clean fiber connectors
4. Replace SFPs
5. Hard-code speed/duplex on both ends
6. Check for EMI sources

---

## Routing Protocol Issues

### OSPF Neighbor Flapping

**Detection:**
```bash
routercli exec --device <device> --command "show ip ospf neighbor"
routercli exec --device <device> --command "show logging | include OSPF"
```

**Patterns:**
- Neighbors constantly in INIT or EXSTART state
- `%OSPF-5-ADJCHG` messages repeating
- Neighbor count fluctuating

**Root Causes:**
- MTU mismatch between neighbors
- Hello/Dead timer mismatch
- Authentication mismatch
- Area mismatch
- Network type mismatch

**Resolution:**
```bash
# Check MTU
routercli exec --device <device> --command "show interfaces"

# Verify timers
routercli exec --device <device> --command "show ip ospf interface"

# Check authentication
routercli exec --device <device> --command "show running-config | section router ospf"
```

### BGP Session Down

**Detection:**
```bash
routercli exec --device <device> --command "show ip bgp summary"
routercli exec --device <device> --command "show logging | include BGP"
```

**Patterns:**
- Peer state: Idle, Active, or Connect
- `%BGP-5-ADJCHANGE` messages
- High prefix count causing session reset

**Root Causes:**
- TCP connectivity issues (port 179)
- AS number mismatch
- Authentication failure
- Prefix limit exceeded
- Update source mismatch

---

## Hardware Failures

### High CPU Usage

**Detection:**
```bash
routercli exec --device <device> --command "show processes cpu sorted"
routercli exec --device <device> --command "show processes cpu history"
```

**Patterns:**
- 5-minute average > 80%
- Specific process consuming most CPU
- Interrupt level high (>20%)

**Common Causes:**
1. **Routing protocol issues** - Route flapping causing constant recalculation
2. **High packet rate** - Traffic exceeding device capacity
3. **Broadcast storms** - Excessive broadcast/multicast traffic
4. **Software bug** - Process stuck in loop
5. **DoS attack** - Malicious traffic

**Resolution:**
```bash
# Identify top process
routercli exec --device <device> --command "show processes cpu sorted | exclude 0.00"

# Check interrupts
routercli exec --device <device> --command "show processes cpu sorted | include Interrupt"

# Look for broadcast storms
routercli exec --device <device> --command "show interfaces counters broadcast"
```

### Memory Exhaustion

**Detection:**
```bash
routercli exec --device <device> --command "show memory statistics"
routercli exec --device <device> --command "show memory debug leaks"
```

**Patterns:**
- Free memory < 10% of total
- `%SYS-2-MALLOCFAIL` messages
- Process memory continuously growing

**Root Causes:**
- Memory leak in IOS
- Too many routes/prefixes
- Large ACLs or policy maps
- Insufficient memory for operation

---

## Configuration Errors

### IP Address Conflicts

**Detection:**
```bash
routercli exec --device <device> --command "show ip arp"
routercli exec --device <device> --command "show logging | include DUPADDR"
```

**Patterns:**
- Duplicate IP addresses in ARP table
- `%IP-4-DUPADDR` messages
- Intermittent connectivity

### VLAN Mismatches

**Detection:**
```bash
routercli exec --device <device> --command "show vlan"
routercli exec --device <device> --command "show interfaces trunk"
routercli exec --device <device> --command "show cdp neighbors detail"
```

**Patterns:**
- VLAN not allowed on trunk
- Native VLAN mismatch warnings
- Devices in same VLAN cannot communicate

### ACL Blocking Traffic

**Detection:**
```bash
routercli exec --device <device> --command "show access-lists"
routercli exec --device <device> --command "show ip interface | include access list"
routercli exec --device <device> --command "show logging | include SEC"
```

**Patterns:**
- Denied packets incrementing in ACL counters
- Security messages in logs
- Traffic not reaching destination

---

## Capacity Issues

### Bandwidth Saturation

**Detection:**
```bash
routercli exec --device <device> --command "show interfaces"
routercli exec --device <device> --command "show interfaces counters"
routercli exec --device <device> --command "show policy-map interface"
```

**Patterns:**
- Input/output rate near interface capacity
- Output drops increasing
- Queue drops on QoS policies
- Load > 200/255 (80%+ utilization)

**Resolution:**
1. Identify top talkers
2. Implement QoS
3. Upgrade link capacity
4. Load balance across multiple links

### Buffer Overruns

**Detection:**
```bash
routercli exec --device <device> --command "show interfaces"
routercli exec --device <device> --command "show controllers"
```

**Patterns:**
- Input queue drops
- Output queue drops
- Buffer allocation failures

---

## Security Incidents

### Port Scanning

**Detection:**
```bash
routercli exec --device <device> --command "show logging | include SEC"
routercli exec --device <device> --command "show ip access-lists"
```

**Patterns:**
- Multiple denied connections from same source
- Sequential destination port attempts
- `%SEC-6-IPACCESSLOGP` messages

### Unauthorized Access Attempts

**Detection:**
```bash
routercli exec --device <device> --command "show logging | include LOGIN"
routercli exec --device <device> --command "show users"
routercli exec --device <device> --command "show login failures"
```

**Patterns:**
- Failed login attempts
- Login from unexpected source IPs
- Multiple authentication failures

### MAC Flooding Attack

**Detection:**
```bash
routercli exec --device <device> --command "show mac address-table count"
routercli exec --device <device> --command "show port-security"
```

**Patterns:**
- MAC table full
- Port security violations
- Rapid MAC address changes

---

## Spanning Tree Problems

### Topology Changes

**Detection:**
```bash
routercli exec --device <device> --command "show spanning-tree"
routercli exec --device <device> --command "show logging | include TOPOLOGY"
```

**Patterns:**
- Frequent `%SPANTREE-2-PVSUP_BLOCK` or `PVSUP_UNBLOCK` messages
- Root bridge changing
- Ports transitioning states frequently

**Root Causes:**
- Unidirectional link failure
- Misconfigured port costs
- Missing BPDU guard
- Layer 2 loops

### Broadcast Storms

**Detection:**
```bash
routercli exec --device <device> --command "show interfaces counters broadcast"
routercli exec --device <device> --command "show processes cpu | include Interrupt"
```

**Patterns:**
- Very high broadcast packet count
- CPU interrupt level high
- Network performance degradation

---

## DNS/DHCP Issues

### DNS Resolution Failures

**Detection:**
```bash
routercli exec --device <device> --command "show ip name-servers"
routercli exec --device <device> --command "show hosts"
```

**Patterns:**
- Hostnames not resolving
- Long delays for name lookups
- Incorrect IP returned for hostname

### DHCP Pool Exhaustion

**Detection:**
```bash
routercli exec --device <device> --command "show ip dhcp pool"
routercli exec --device <device> --command "show ip dhcp binding"
routercli exec --device <device> --command "show ip dhcp conflict"
```

**Patterns:**
- Pool utilization at 100%
- Clients unable to obtain IP
- Address conflicts

---

## Pattern Matching Workflow

When analyzing issues with RouterCLI Pro:

1. **Collect symptoms** - What is the user reporting?
2. **Gather data** - Use appropriate show commands
3. **Match patterns** - Compare against known patterns above
4. **Verify hypothesis** - Collect additional targeted data
5. **Identify root cause** - Determine underlying issue
6. **Implement fix** - Apply appropriate resolution
7. **Verify resolution** - Confirm issue is resolved
8. **Document** - Update knowledge base

## Quick Reference Matrix

| Symptom | First Commands | Pattern | Likely Cause |
|---------|---------------|---------|--------------|
| Intermittent loss | show logging, show interfaces | UPDOWN messages, errors | Link flapping |
| No connectivity | show cdp, show ip route | Missing neighbor/route | Link down, routing |
| Slow performance | show processes cpu, interfaces | High CPU/bandwidth | Capacity issue |
| Partial connectivity | show access-lists, show vlan | Denied packets, VLAN mismatch | Configuration |
| Device unreachable | show ip route, show arp | No route, no ARP | Routing/Layer 2 issue |

Use this reference guide alongside RouterCLI Pro data collection for systematic troubleshooting.
