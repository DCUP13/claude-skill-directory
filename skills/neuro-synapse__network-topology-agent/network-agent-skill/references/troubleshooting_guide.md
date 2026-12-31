# Network Troubleshooting Guide

Systematic troubleshooting procedures using RouterCLI Pro.

## Table of Contents

- [Troubleshooting Methodology](#troubleshooting-methodology)
- [OSI Model Approach](#osi-model-approach)
- [Common Scenarios](#common-scenarios)
- [Command Sequences](#command-sequences)
- [Decision Trees](#decision-trees)

## Troubleshooting Methodology

### The 8-Step Process

1. **Define the Problem** - What exactly is not working?
2. **Gather Information** - Collect symptoms and data
3. **Analyze Information** - Look for patterns
4. **Eliminate Possibilities** - Narrow down scope
5. **Propose Hypothesis** - Formulate likely cause
6. **Test Hypothesis** - Verify with targeted tests
7. **Solve and Document** - Fix issue and record solution
8. **Verify** - Confirm problem is resolved

### Using RouterCLI Pro Efficiently

**Quick Health Check:**
```bash
# Start with preset for rapid assessment
routercli run --device <device> --preset health_check --json
```

**Targeted Investigation:**
```bash
# Use specific presets based on issue type
routercli run --device <device> --preset troubleshoot_connectivity
routercli run --device <device> --preset network_status
routercli run --device <device> --preset interface_check
```

**Detailed Analysis:**
```bash
# Collect comprehensive data
routercli run --device <device> --preset full_status --json
```

---

## OSI Model Approach

Troubleshoot from bottom-up (Layer 1-7) or top-down (Layer 7-1) depending on symptoms.

### Layer 1: Physical

**Symptoms:**
- Link light off
- Interface down/down
- Cable/fiber issues

**Commands:**
```bash
routercli exec --device <device> --command "show interfaces"
routercli exec --device <device> --command "show controllers"
routercli exec --device <device> --command "show interfaces status"
```

**What to Check:**
- Interface status (up/down)
- Physical errors (CRC, runts, giants)
- Light levels (for fiber)
- Cable type and length
- Port enabled vs disabled

**Common Fixes:**
- Replace cable
- Clean fiber connectors
- Replace SFP/GBIC
- Enable interface (`no shutdown`)
- Check port configuration

### Layer 2: Data Link

**Symptoms:**
- Interface up/down (protocol down)
- VLAN connectivity issues
- MAC address problems
- Spanning tree issues

**Commands:**
```bash
routercli batch --device <device> \
  -c "show interfaces" \
  -c "show vlan" \
  -c "show mac address-table" \
  -c "show spanning-tree" \
  -c "show interfaces trunk"
```

**What to Check:**
- Encapsulation type matches
- VLAN configuration
- Trunk allowed VLANs
- Native VLAN mismatches
- Duplex/speed mismatches
- Spanning tree state

**Common Fixes:**
- Fix duplex mismatch
- Correct VLAN assignment
- Configure trunk properly
- Fix spanning tree
- Clear MAC table

### Layer 3: Network

**Symptoms:**
- Cannot ping
- No route to host
- Routing loop
- Incorrect routing

**Commands:**
```bash
routercli batch --device <device> \
  -c "show ip interface brief" \
  -c "show ip route" \
  -c "show ip route <network>" \
  -c "show ip protocols" \
  -c "show ip arp"
```

**What to Check:**
- IP addressing correct
- Subnet masks match
- Default gateway configured
- Routes exist
- ARP resolution working
- Routing protocols running

**Common Fixes:**
- Correct IP configuration
- Add static route
- Fix routing protocol
- Clear ARP cache
- Add default route

### Layer 4: Transport

**Symptoms:**
- TCP connection issues
- Port not reachable
- Session timeouts

**Commands:**
```bash
routercli batch --device <device> \
  -c "show ip access-lists" \
  -c "show ip nat translations" \
  -c "show control-plane host open-ports"
```

**What to Check:**
- ACLs blocking traffic
- NAT translations
- Port forwarding
- Connection tracking

### Layers 5-7: Application

**Symptoms:**
- Service not responding
- Application errors
- Name resolution failing

**Commands:**
```bash
routercli batch --device <device> \
  -c "show ip name-servers" \
  -c "show hosts" \
  -c "show ip dhcp binding" \
  -c "show ntp associations"
```

**What to Check:**
- DNS configuration
- Service availability
- Application configuration

---

## Common Scenarios

### Scenario 1: No Connectivity Between Devices

**Step 1: Verify Physical Layer**
```bash
routercli exec --device <device> --command "show interfaces <interface>"
```
✓ Is interface up/up?
✗ If down/down → Physical issue
✗ If up/down → Layer 2 issue

**Step 2: Verify IP Configuration**
```bash
routercli exec --device <device> --command "show ip interface brief"
routercli exec --device <device> --command "show running-config interface <interface>"
```
✓ Check IP address, subnet mask
✓ Check for `shutdown` command

**Step 3: Test Local Connectivity**
```bash
routercli exec --device <device> --command "ping <local-subnet-ip>"
```
✓ Can ping within same subnet?

**Step 4: Check Routing**
```bash
routercli exec --device <device> --command "show ip route <destination>"
```
✓ Route exists?
✗ If no route → Add route or fix routing protocol

**Step 5: Check for ACLs**
```bash
routercli exec --device <device> --command "show ip access-lists"
routercli exec --device <device> --command "show ip interface <interface>"
```
✓ ACL blocking traffic?

**Step 6: Verify End-to-End**
```bash
routercli exec --device <device> --command "ping <destination>"
routercli exec --device <device> --command "traceroute <destination>"
```

### Scenario 2: Intermittent Connectivity

**Step 1: Check for Errors**
```bash
routercli exec --device <device> --command "show interfaces"
```
Look for: CRC errors, input errors, output errors, collisions

**Step 2: Check Logs**
```bash
routercli exec --device <device> --command "show logging | include ERROR"
routercli exec --device <device> --command "show logging | include UPDOWN"
```
Look for: Interface flapping, errors

**Step 3: Check Utilization**
```bash
routercli exec --device <device> --command "show interfaces"
```
Look for: High utilization, output drops, input drops

**Step 4: Check Spanning Tree**
```bash
routercli exec --device <device> --command "show spanning-tree"
```
Look for: Topology changes, port state changes

**Step 5: Monitor Over Time**
```bash
# Run multiple times and compare
routercli exec --device <device> --command "show interfaces counters errors"
```

### Scenario 3: Performance Issues (Slow Network)

**Step 1: Check Interface Utilization**
```bash
routercli exec --device <device> --command "show interfaces"
```
Look for: Input/output rate, load

**Step 2: Check CPU and Memory**
```bash
routercli batch --device <device> \
  -c "show processes cpu sorted" \
  -c "show memory statistics"
```
High CPU or memory can cause performance issues

**Step 3: Check for Drops**
```bash
routercli exec --device <device> --command "show interfaces"
```
Look for: Output drops (congestion), input drops (overload)

**Step 4: Check QoS**
```bash
routercli exec --device <device> --command "show policy-map interface"
```
Check queue drops and shaping

**Step 5: Check for Errors**
```bash
routercli exec --device <device> --command "show interfaces counters errors"
```
Errors cause retransmissions = slowness

### Scenario 4: Routing Protocol Not Working

**For OSPF:**
```bash
routercli batch --device <device> \
  -c "show ip ospf neighbor" \
  -c "show ip ospf interface" \
  -c "show ip protocols" \
  -c "show ip route ospf"
```

Check:
- Neighbors in FULL state?
- Correct network statements?
- Area configuration correct?
- Hello/Dead timers match?
- Authentication configured?

**For BGP:**
```bash
routercli batch --device <device> \
  -c "show ip bgp summary" \
  -c "show ip bgp neighbors" \
  -c "show ip route bgp"
```

Check:
- Peers in Established state?
- AS numbers correct?
- TCP connectivity (port 179)?
- Authentication correct?
- Prefixes being received?

### Scenario 5: Device Unreachable

**Step 1: Verify Network Connectivity to Device**
```bash
# From another device in same network
routercli exec --device <other-device> --command "ping <unreachable-device-ip>"
```

**Step 2: Check ARP (if same subnet)**
```bash
routercli exec --device <device> --command "show arp | include <ip>"
```
No ARP entry? → Device not responding to ARP

**Step 3: Check Routes (if different subnet)**
```bash
routercli exec --device <device> --command "show ip route <unreachable-ip>"
```
No route? → Routing issue

**Step 4: Check for ACLs Blocking Management**
```bash
routercli exec --device <gateway> --command "show ip access-lists"
```

**Step 5: Physical Access**
If still unreachable, may need console access

---

## Command Sequences

### Complete Diagnostic Sequence

For comprehensive troubleshooting, run commands in this order:

```bash
# 1. Quick Overview
routercli run --device <device> --preset health_check

# 2. Interface Status
routercli exec --device <device> --command "show ip interface brief"

# 3. Detailed Interface Info
routercli exec --device <device> --command "show interfaces"

# 4. Routing Table
routercli exec --device <device> --command "show ip route"

# 5. Neighbor Discovery
routercli batch --device <device> \
  -c "show cdp neighbors detail" \
  -c "show ip ospf neighbor" \
  -c "show ip bgp summary"

# 6. Logs and Errors
routercli exec --device <device> --command "show logging"

# 7. Access Controls
routercli exec --device <device> --command "show ip access-lists"

# 8. Resource Usage
routercli batch --device <device> \
  -c "show processes cpu sorted" \
  -c "show memory statistics"
```

### Quick Connectivity Test

```bash
# Test basic connectivity
routercli connect --device <device> --username admin

# Run connectivity preset
routercli run --device <device> --preset troubleshoot_connectivity

# If issues, drill down
routercli batch --device <device> \
  -c "show ip interface brief" \
  -c "show ip route" \
  -c "show cdp neighbors"
```

---

## Decision Trees

### Cannot Reach Remote Network

```
Can you ping default gateway?
├─ NO → Local network issue
│  ├─ Check interface status
│  ├─ Check IP configuration
│  └─ Check Layer 2 (VLAN, trunking)
│
└─ YES → Routing issue
   ├─ Do you have a route to remote network?
   │  ├─ NO → Add route or fix routing protocol
   │  └─ YES → Check next hop
   │     ├─ Is next hop reachable?
   │     │  ├─ NO → Fix routing to next hop
   │     │  └─ YES → Check ACLs and NAT
   │     │
   │     └─ Traceroute to see where packets stop
   │
   └─ Can you ping remote gateway?
      ├─ NO → Issue between gateways
      └─ YES → Issue with remote host
```

### Interface Down

```
What is interface status?
├─ Down/Down → Physical layer issue
│  ├─ Cable connected?
│  ├─ Port enabled (no shutdown)?
│  ├─ Speed/duplex configured?
│  └─ SFP/GBIC working?
│
├─ Up/Down → Data link layer issue
│  ├─ Encapsulation mismatch?
│  ├─ Keepalive failing?
│  ├─ Authentication failing?
│  └─ Wrong mode (access vs trunk)?
│
└─ Admin Down → Configuration issue
   └─ Issue "no shutdown" command
```

### High CPU Usage

```
What process is using CPU?
├─ Routing protocol (OSPF, BGP, EIGRP)
│  ├─ Route flapping?
│  ├─ Too many routes?
│  └─ Neighbor flapping?
│
├─ Interrupt
│  ├─ High packet rate?
│  ├─ Broadcast storm?
│  └─ DoS attack?
│
└─ Specific process
   ├─ Software bug?
   ├─ Process stuck?
   └─ Check running version and bugs
```

---

## Best Practices

1. **Start Broad, Then Narrow**
   - Use presets for overview
   - Drill down based on findings

2. **Document Everything**
   - Save command outputs
   - Note time of observations
   - Record changes made

3. **Change One Thing at a Time**
   - Test after each change
   - Don't make multiple changes simultaneously

4. **Use Rollback Plan**
   - Know how to undo changes
   - Have "backup" configuration

5. **Verify After Fix**
   - Confirm issue resolved
   - Monitor for recurrence

6. **Update Documentation**
   - Record root cause
   - Update troubleshooting guides
   - Share knowledge with team

## RouterCLI Pro Tips

**Tip 1: Use JSON output for parsing**
```bash
routercli exec --device <device> --command "show version" --json | jq '.data.output'
```

**Tip 2: Batch commands for efficiency**
```bash
# Save commonly used commands to file
cat > troubleshoot.txt << EOF
show ip interface brief
show ip route
show cdp neighbors
show logging | include ERROR
EOF

routercli batch --device <device> --file troubleshoot.txt
```

**Tip 3: Use presets consistently**
```bash
# Create standard operating procedure using presets
routercli run --device <device> --preset health_check
routercli run --device <device> --preset network_status
routercli run --device <device> --preset interface_check
```

**Tip 4: Cache connections for multiple queries**
```bash
# First command caches connection
routercli exec --device <device> --command "show version"

# Subsequent commands are faster
routercli exec --device <device> --command "show interfaces"
routercli exec --device <device> --command "show ip route"

# Clear cache when done
routercli clear-cache
```

Use this guide as a framework for systematic network troubleshooting with RouterCLI Pro.
