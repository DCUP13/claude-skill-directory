# Network Security Baseline

Security configuration standards and compliance checks using RouterCLI Pro.

## Table of Contents

- [Management Access](#management-access)
- [Authentication & Authorization](#authentication--authorization)
- [Logging & Monitoring](#logging--monitoring)
- [Access Control](#access-control)
- [Protocol Security](#protocol-security)
- [Device Hardening](#device-hardening)
- [Compliance Verification](#compliance-verification)

## Management Access

### SSH Configuration (Required)

**Standard:**
- SSH version 2 only
- Strong encryption algorithms
- Key-based authentication preferred
- Telnet disabled

**Verification:**
```bash
routercli exec --device <device> --command "show ip ssh"
routercli exec --device <device> --command "show running-config | section line vty"
```

**Expected Output:**
```
SSH Enabled - version 2.0
Authentication timeout: 60 secs; Authentication retries: 3
```

**Configuration Requirements:**
- `ip ssh version 2`
- `transport input ssh` (not telnet)
- SSH timeout configured
- Login authentication required

---

## Authentication & Authorization

### AAA Configuration (Required)

**Standard:**
- AAA enabled for authentication, authorization, accounting
- Local fallback user configured
- Strong password policy
- Session timeout configured

**Verification:**
```bash
routercli exec --device <device> --command "show running-config | include aaa"
routercli exec --device <device> --command "show aaa servers"
```

**Required Configuration:**
```
aaa new-model
aaa authentication login default group tacacs+ local
aaa authorization exec default group tacacs+ local
aaa accounting exec default start-stop group tacacs+
```

### Password Policy (Required)

**Standard:**
- Minimum length: 12 characters
- Password encryption enabled
- No default passwords
- Password complexity enforced

**Verification:**
```bash
routercli exec --device <device> --command "show running-config | include password"
routercli exec --device <device> --command "show running-config | include secret"
```

**Required:**
- `service password-encryption`
- `security passwords min-length 12`
- All passwords using `secret` (not `password`)
- Type 8 or 9 encryption (not type 7)

---

## Logging & Monitoring

### Logging Configuration (Required)

**Standard:**
- Logging to central server
- Local logging buffer configured
- Timestamps enabled
- Sequence numbers enabled

**Verification:**
```bash
routercli exec --device <device> --command "show logging"
routercli exec --device <device> --command "show running-config | include logging"
```

**Required Configuration:**
```
logging host <syslog-server>
logging buffered 64000
logging trap informational
service timestamps log datetime msec
service sequence-numbers
```

### SNMP Configuration (Required)

**Standard:**
- SNMPv3 with authentication and encryption
- SNMPv1/v2c community strings strong (if used)
- Read-only access only (no read-write)
- ACL restricting SNMP access

**Verification:**
```bash
routercli exec --device <device> --command "show snmp"
routercli exec --device <device> --command "show running-config | section snmp"
```

**Required:**
- SNMPv3 user with auth and priv
- `snmp-server community` with ACL
- No default community strings (public/private)

---

## Access Control

### Management ACLs (Required)

**Standard:**
- ACL restricting management access
- Applied to VTY lines
- Only authorized management networks allowed
- Explicit deny all at end

**Verification:**
```bash
routercli exec --device <device> --command "show access-lists"
routercli exec --device <device> --command "show running-config | section line vty"
```

**Required Configuration:**
```
ip access-list standard MGMT-ACCESS
 permit 10.1.1.0 0.0.0.255
 permit 10.2.2.0 0.0.0.255
 deny any log

line vty 0 4
 access-class MGMT-ACCESS in
```

### Interface ACLs (Context-Dependent)

**Standard:**
- ACLs on external-facing interfaces
- Explicit deny RFC1918 addresses from internet
- Anti-spoofing rules
- Rate limiting for ICMP

**Verification:**
```bash
routercli exec --device <device> --command "show ip interface"
routercli exec --device <device> --command "show access-lists"
```

---

## Protocol Security

### BGP Security (If Applicable)

**Standard:**
- MD5 authentication on all BGP peers
- Prefix lists filtering advertisements
- Maximum prefix limits configured
- Private AS removal

**Verification:**
```bash
routercli exec --device <device> --command "show ip bgp summary"
routercli exec --device <device> --command "show running-config | section router bgp"
```

**Required:**
- `neighbor <peer> password <md5-password>`
- `neighbor <peer> maximum-prefix <limit>`
- Prefix lists applied to neighbors

### OSPF Security (If Applicable)

**Standard:**
- Authentication enabled on all OSPF interfaces
- MD5 authentication (not plaintext)
- Same authentication on all routers in area

**Verification:**
```bash
routercli exec --device <device> --command "show ip ospf interface"
routercli exec --device <device> --command "show running-config | section router ospf"
```

**Required:**
- `ip ospf authentication message-digest`
- `ip ospf message-digest-key 1 md5 <password>`

---

## Device Hardening

### Service Disablement (Required)

**Standard:**
- Unnecessary services disabled
- CDP disabled on external interfaces
- IP redirects disabled
- Proxy ARP disabled on appropriate interfaces

**Verification:**
```bash
routercli exec --device <device> --command "show running-config | include service"
routercli exec --device <device> --command "show cdp interface"
```

**Required Configuration:**
```
no service pad
no service finger
no service tcp-small-servers
no service udp-small-servers
no ip http server
no ip http secure-server (unless required)
no ip source-route
no ip bootp server
```

### Banner Configuration (Required)

**Standard:**
- Login banner with legal warning
- MOTD banner configured
- No identifying information in banners

**Verification:**
```bash
routercli exec --device <device> --command "show running-config | section banner"
```

**Required:**
- `banner login` with legal warning
- No device name, IP, or OS version in banner

### Console/AUX Security (Required)

**Standard:**
- Console timeout configured
- AUX port disabled (if not used)
- Exec timeout on all lines

**Verification:**
```bash
routercli exec --device <device> --command "show running-config | section line"
```

**Required:**
```
line console 0
 exec-timeout 10 0
 logging synchronous

line aux 0
 no exec (if not used)
 transport input none

line vty 0 4
 exec-timeout 10 0
 logging synchronous
```

---

## Compliance Verification

### Quick Compliance Check Script

Use RouterCLI Pro to verify compliance across devices:

```bash
#!/bin/bash
# compliance-check.sh

device=$1

echo "=== Checking SSH Configuration ==="
routercli exec --device $device --command "show ip ssh"

echo "=== Checking AAA ==="
routercli exec --device $device --command "show running-config | include aaa"

echo "=== Checking Logging ==="
routercli exec --device $device --command "show logging | include hosts"

echo "=== Checking SNMP ==="
routercli exec --device $device --command "show snmp"

echo "=== Checking ACLs ==="
routercli exec --device $device --command "show ip access-lists"

echo "=== Checking Disabled Services ==="
routercli exec --device $device --command "show running-config | include no service"

echo "=== Checking Banner ==="
routercli exec --device $device --command "show running-config | section banner"
```

### Security Audit Checklist

| Category | Check | Command | Status |
|----------|-------|---------|--------|
| **Management** | SSH v2 enabled | show ip ssh | ☐ |
| | Telnet disabled | show run \| sec line vty | ☐ |
| | VTY ACL applied | show run \| sec line vty | ☐ |
| **Authentication** | AAA enabled | show run \| inc aaa | ☐ |
| | Strong passwords | show run \| inc secret | ☐ |
| | Password encryption | show run \| inc password-encryption | ☐ |
| **Logging** | Syslog configured | show logging | ☐ |
| | Timestamps enabled | show run \| inc timestamp | ☐ |
| | Buffer configured | show logging | ☐ |
| **SNMP** | SNMPv3 configured | show snmp | ☐ |
| | No default community | show run \| sec snmp | ☐ |
| **Access Control** | Management ACL | show access-lists | ☐ |
| | Interface ACLs | show ip interface | ☐ |
| **Protocols** | BGP auth (if used) | show run \| sec router bgp | ☐ |
| | OSPF auth (if used) | show ip ospf interface | ☐ |
| **Hardening** | Unused services off | show run \| inc no service | ☐ |
| | Banner configured | show run \| sec banner | ☐ |
| | Console timeout | show run \| sec line | ☐ |

### Compliance Reporting

After running security audit preset:

```bash
routercli run --device <device> --preset security_audit --json > security_audit.json
```

Parse JSON output and check against baseline requirements to generate compliance report.

### Non-Compliance Remediation

Common findings and fixes:

**1. Telnet Enabled:**
```
line vty 0 4
 transport input ssh
 no transport input telnet
```

**2. Weak SNMP Community:**
```
no snmp-server community public
no snmp-server community private
snmp-server community <strong-string> RO MGMT-ACCESS
```

**3. No Management ACL:**
```
ip access-list standard MGMT-ACCESS
 permit 10.0.0.0 0.255.255.255
 deny any log
!
line vty 0 4
 access-class MGMT-ACCESS in
```

**4. No Logging:**
```
logging host 10.1.1.100
logging trap informational
logging buffered 64000
service timestamps log datetime msec
service sequence-numbers
```

---

## Automated Compliance Workflow

1. **Baseline Collection:**
   ```bash
   routercli run --device <device> --preset security_audit --json
   ```

2. **Parse Results:**
   Compare against security baseline requirements

3. **Generate Report:**
   List non-compliant items with severity

4. **Remediation:**
   Create configuration changes to fix issues

5. **Verification:**
   Re-run audit to confirm compliance

6. **Documentation:**
   Update compliance status and timestamp

Use RouterCLI Pro security_audit preset as starting point for automated compliance checking.
