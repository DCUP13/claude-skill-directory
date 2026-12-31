# Cisco Configuration Parser Reference

This document provides detailed patterns and functions for parsing Cisco IOS/IOS-XE/NX-OS configurations.

## Table of Contents

1. [Device Information](#device-information)
2. [Interface Parsing](#interface-parsing)
3. [CDP/LLDP Neighbor Discovery](#cdplldp-neighbor-discovery)
4. [VLAN Configuration](#vlan-configuration)
5. [Routing Protocols](#routing-protocols)
6. [Port Channels](#port-channels)
7. [Complete Parser Functions](#complete-parser-functions)

## Device Information

### Hostname Extraction

**Pattern:**
```python
import re

def extract_hostname(config_text):
    """Extract hostname from configuration"""
    match = re.search(r'^hostname\s+(\S+)', config_text, re.MULTILINE)
    return match.group(1) if match else "Unknown"
```

### Device Type Inference

**Pattern:**
```python
def infer_device_type(config_text):
    """Infer device type from configuration elements"""
    
    # Check for router indicators
    if re.search(r'router (ospf|bgp|eigrp|rip)', config_text, re.IGNORECASE):
        return "router"
    
    # Check for firewall indicators
    if re.search(r'(class-map|policy-map|zone-pair|asa)', config_text, re.IGNORECASE):
        return "firewall"
    
    # Check for L3 switch indicators
    if re.search(r'ip routing', config_text, re.IGNORECASE):
        if re.search(r'vlan \d+', config_text, re.IGNORECASE):
            return "router"  # L3 switch acting as router
    
    # Default to switch
    return "switch"
```

### Management IP Extraction

**Pattern:**
```python
def extract_mgmt_ip(config_text):
    """Extract management IP address"""
    
    # Try common management interfaces
    mgmt_patterns = [
        r'interface\s+(GigabitEthernet0/0|Management\s*\d+|Vlan\s*1).*?ip address\s+(\S+)\s+(\S+)',
        r'interface\s+.*?management.*?ip address\s+(\S+)\s+(\S+)'
    ]
    
    for pattern in mgmt_patterns:
        match = re.search(pattern, config_text, re.IGNORECASE | re.DOTALL)
        if match:
            groups = match.groups()
            return groups[-2]  # IP address (second to last group)
    
    return "Unknown"
```

## Interface Parsing

### Extract All Interfaces

**Pattern:**
```python
def extract_interfaces(config_text):
    """Extract all interface configurations"""
    
    interfaces = []
    
    # Split by interface blocks
    interface_blocks = re.findall(
        r'interface\s+(\S+).*?(?=^interface\s|\Z)',
        config_text,
        re.MULTILINE | re.DOTALL | re.IGNORECASE
    )
    
    for interface_name, interface_config in re.findall(
        r'interface\s+(\S+)\s+(.*?)(?=^interface\s|\Z)',
        config_text,
        re.MULTILINE | re.DOTALL | re.IGNORECASE
    ):
        interface_data = {
            'name': interface_name,
            'description': extract_interface_description(interface_config),
            'ip_address': extract_interface_ip(interface_config),
            'subnet_mask': extract_interface_mask(interface_config),
            'status': extract_interface_status(interface_config),
            'vlan': extract_interface_vlan(interface_config),
            'is_trunk': is_trunk_port(interface_config),
            'allowed_vlans': extract_trunk_vlans(interface_config)
        }
        interfaces.append(interface_data)
    
    return interfaces
```

### Interface Details

**Description:**
```python
def extract_interface_description(interface_config):
    match = re.search(r'description\s+(.+?)$', interface_config, re.MULTILINE)
    return match.group(1).strip() if match else ""
```

**IP Address:**
```python
def extract_interface_ip(interface_config):
    match = re.search(r'ip address\s+(\S+)\s+\S+', interface_config)
    return match.group(1) if match else None
```

**Subnet Mask:**
```python
def extract_interface_mask(interface_config):
    match = re.search(r'ip address\s+\S+\s+(\S+)', interface_config)
    return match.group(1) if match else None
```

**Status:**
```python
def extract_interface_status(interface_config):
    if re.search(r'^\s*shutdown', interface_config, re.MULTILINE):
        return "down"
    return "up"
```

## CDP/LLDP Neighbor Discovery

### Parse CDP Neighbors Detail

**Input format:**
```
Device ID: Switch-01
Entry address(es):
  IP address: 10.1.1.2
Platform: cisco WS-C3850-24P, Capabilities: Switch IGMP
Interface: GigabitEthernet1/0/1, Port ID (outgoing port): GigabitEthernet1/0/24
```

**Pattern:**
```python
def parse_cdp_neighbors(cdp_output):
    """Parse 'show cdp neighbors detail' output"""
    
    neighbors = []
    
    # Split into device blocks
    device_blocks = re.split(r'-{5,}', cdp_output)
    
    for block in device_blocks:
        if not block.strip():
            continue
        
        neighbor = {}
        
        # Device ID
        match = re.search(r'Device ID:\s*(\S+)', block)
        if match:
            neighbor['device_id'] = match.group(1)
        
        # IP Address
        match = re.search(r'IP address:\s*(\S+)', block)
        if match:
            neighbor['ip_address'] = match.group(1)
        
        # Platform
        match = re.search(r'Platform:\s*([^,]+)', block)
        if match:
            neighbor['platform'] = match.group(1).strip()
        
        # Interface (local)
        match = re.search(r'Interface:\s*(\S+)', block)
        if match:
            neighbor['local_interface'] = match.group(1)
        
        # Port ID (remote)
        match = re.search(r'Port ID.*?:\s*(\S+)', block)
        if match:
            neighbor['remote_interface'] = match.group(1)
        
        if 'device_id' in neighbor:
            neighbors.append(neighbor)
    
    return neighbors
```

### Parse LLDP Neighbors

**Pattern:**
```python
def parse_lldp_neighbors(lldp_output):
    """Parse 'show lldp neighbors detail' output"""
    
    neighbors = []
    
    # Split into device blocks
    device_blocks = re.split(r'-{5,}', lldp_output)
    
    for block in device_blocks:
        if not block.strip():
            continue
        
        neighbor = {}
        
        # System Name
        match = re.search(r'System Name:\s*(\S+)', block)
        if match:
            neighbor['device_id'] = match.group(1)
        
        # Management Address
        match = re.search(r'Management Addresses.*?IP:\s*(\S+)', block, re.DOTALL)
        if match:
            neighbor['ip_address'] = match.group(1)
        
        # Local Interface
        match = re.search(r'Local Intf:\s*(\S+)', block)
        if match:
            neighbor['local_interface'] = match.group(1)
        
        # Remote Interface
        match = re.search(r'Port id:\s*(\S+)', block)
        if match:
            neighbor['remote_interface'] = match.group(1)
        
        if 'device_id' in neighbor:
            neighbors.append(neighbor)
    
    return neighbors
```

## VLAN Configuration

### Extract VLAN Information

**Pattern:**
```python
def extract_vlans(config_text):
    """Extract VLAN definitions"""
    
    vlans = {}
    
    # Find VLAN blocks
    for match in re.finditer(
        r'vlan\s+(\d+)\s+(.*?)(?=^vlan\s|\Z)',
        config_text,
        re.MULTILINE | re.DOTALL | re.IGNORECASE
    ):
        vlan_id = match.group(1)
        vlan_config = match.group(2)
        
        # Extract name
        name_match = re.search(r'name\s+(\S+)', vlan_config)
        vlan_name = name_match.group(1) if name_match else f"VLAN{vlan_id}"
        
        vlans[vlan_id] = {
            'id': vlan_id,
            'name': vlan_name
        }
    
    return vlans
```

### Interface VLAN Membership

**Access Port:**
```python
def extract_interface_vlan(interface_config):
    match = re.search(r'switchport access vlan\s+(\d+)', interface_config)
    return int(match.group(1)) if match else None
```

**Trunk Port:**
```python
def is_trunk_port(interface_config):
    return bool(re.search(r'switchport mode trunk', interface_config))

def extract_trunk_vlans(interface_config):
    match = re.search(r'switchport trunk allowed vlan\s+(.+?)$', interface_config, re.MULTILINE)
    if match:
        vlan_spec = match.group(1).strip()
        # Parse ranges like "10,20,30-35,100"
        return parse_vlan_ranges(vlan_spec)
    return []

def parse_vlan_ranges(vlan_spec):
    """Parse VLAN range specification"""
    vlans = []
    for part in vlan_spec.split(','):
        if '-' in part:
            start, end = part.split('-')
            vlans.extend(range(int(start), int(end) + 1))
        else:
            vlans.append(int(part))
    return vlans
```

## Routing Protocols

### OSPF Configuration

**Pattern:**
```python
def extract_ospf_config(config_text):
    """Extract OSPF configuration"""
    
    ospf_config = {
        'process_id': None,
        'router_id': None,
        'networks': [],
        'interfaces': {}
    }
    
    # Find OSPF process
    match = re.search(r'router ospf\s+(\d+)', config_text, re.IGNORECASE)
    if not match:
        return None
    
    ospf_config['process_id'] = match.group(1)
    
    # Extract OSPF block
    ospf_block = re.search(
        r'router ospf\s+\d+\s+(.*?)(?=^router\s|^end|\Z)',
        config_text,
        re.MULTILINE | re.DOTALL | re.IGNORECASE
    )
    
    if ospf_block:
        ospf_text = ospf_block.group(1)
        
        # Router ID
        router_id_match = re.search(r'router-id\s+(\S+)', ospf_text)
        if router_id_match:
            ospf_config['router_id'] = router_id_match.group(1)
        
        # Networks
        for network_match in re.finditer(
            r'network\s+(\S+)\s+(\S+)\s+area\s+(\S+)',
            ospf_text
        ):
            ospf_config['networks'].append({
                'network': network_match.group(1),
                'wildcard': network_match.group(2),
                'area': network_match.group(3)
            })
    
    # Extract interface OSPF config
    for interface_match in re.finditer(
        r'interface\s+(\S+)\s+(.*?)(?=^interface\s|\Z)',
        config_text,
        re.MULTILINE | re.DOTALL | re.IGNORECASE
    ):
        interface_name = interface_match.group(1)
        interface_config = interface_match.group(2)
        
        # Check for interface-specific OSPF config
        cost_match = re.search(r'ip ospf cost\s+(\d+)', interface_config)
        area_match = re.search(r'ip ospf\s+\d+\s+area\s+(\S+)', interface_config)
        
        if cost_match or area_match:
            ospf_config['interfaces'][interface_name] = {
                'cost': cost_match.group(1) if cost_match else None,
                'area': area_match.group(1) if area_match else None
            }
    
    return ospf_config
```

### BGP Configuration

**Pattern:**
```python
def extract_bgp_config(config_text):
    """Extract BGP configuration"""
    
    bgp_config = {
        'as_number': None,
        'router_id': None,
        'neighbors': []
    }
    
    # Find BGP process
    match = re.search(r'router bgp\s+(\d+)', config_text, re.IGNORECASE)
    if not match:
        return None
    
    bgp_config['as_number'] = match.group(1)
    
    # Extract BGP block
    bgp_block = re.search(
        r'router bgp\s+\d+\s+(.*?)(?=^router\s|^end|\Z)',
        config_text,
        re.MULTILINE | re.DOTALL | re.IGNORECASE
    )
    
    if bgp_block:
        bgp_text = bgp_block.group(1)
        
        # Router ID
        router_id_match = re.search(r'bgp router-id\s+(\S+)', bgp_text)
        if router_id_match:
            bgp_config['router_id'] = router_id_match.group(1)
        
        # Neighbors
        for neighbor_match in re.finditer(
            r'neighbor\s+(\S+)\s+remote-as\s+(\d+)',
            bgp_text
        ):
            neighbor = {
                'ip': neighbor_match.group(1),
                'remote_as': neighbor_match.group(2)
            }
            
            # Try to find description
            desc_match = re.search(
                rf'neighbor\s+{re.escape(neighbor["ip"])}\s+description\s+(.+?)$',
                bgp_text,
                re.MULTILINE
            )
            if desc_match:
                neighbor['description'] = desc_match.group(1).strip()
            
            bgp_config['neighbors'].append(neighbor)
    
    return bgp_config
```

## Port Channels

### Extract Port Channel Configuration

**Pattern:**
```python
def extract_port_channels(config_text):
    """Extract Port-channel configurations"""
    
    port_channels = {}
    
    # Find all Port-channel interfaces
    for match in re.finditer(
        r'interface\s+(Port-channel\d+)\s+(.*?)(?=^interface\s|\Z)',
        config_text,
        re.MULTILINE | re.DOTALL | re.IGNORECASE
    ):
        po_name = match.group(1)
        po_config = match.group(2)
        
        port_channels[po_name] = {
            'name': po_name,
            'description': extract_interface_description(po_config),
            'members': [],
            'protocol': None
        }
    
    # Find member interfaces
    for interface_match in re.finditer(
        r'interface\s+(\S+Ethernet\S+)\s+(.*?)(?=^interface\s|\Z)',
        config_text,
        re.MULTILINE | re.DOTALL | re.IGNORECASE
    ):
        interface_name = interface_match.group(1)
        interface_config = interface_match.group(2)
        
        # Check if part of channel-group
        channel_match = re.search(
            r'channel-group\s+(\d+)\s+mode\s+(\S+)',
            interface_config
        )
        if channel_match:
            channel_num = channel_match.group(1)
            protocol = channel_match.group(2)
            
            po_name = f"Port-channel{channel_num}"
            if po_name in port_channels:
                port_channels[po_name]['members'].append(interface_name)
                port_channels[po_name]['protocol'] = protocol
    
    return port_channels
```

## Complete Parser Functions

### Full Configuration Parser

**Pattern:**
```python
def parse_cisco_config(config_file_path):
    """Complete parser for Cisco configuration file"""
    
    with open(config_file_path, 'r') as f:
        config_text = f.read()
    
    device_data = {
        'hostname': extract_hostname(config_text),
        'device_type': infer_device_type(config_text),
        'mgmt_ip': extract_mgmt_ip(config_text),
        'interfaces': extract_interfaces(config_text),
        'vlans': extract_vlans(config_text),
        'port_channels': extract_port_channels(config_text),
        'ospf': extract_ospf_config(config_text),
        'bgp': extract_bgp_config(config_text)
    }
    
    return device_data
```

### CDP/LLDP Neighbor File Parser

**Pattern:**
```python
def parse_neighbor_file(neighbor_file_path):
    """Parse CDP or LLDP neighbors from file"""
    
    with open(neighbor_file_path, 'r') as f:
        neighbor_text = f.read()
    
    # Try CDP format first
    if 'Device ID:' in neighbor_text:
        return parse_cdp_neighbors(neighbor_text)
    
    # Try LLDP format
    if 'System Name:' in neighbor_text:
        return parse_lldp_neighbors(neighbor_text)
    
    return []
```

## Usage Example

```python
# Parse a single device configuration
device_data = parse_cisco_config('/path/to/router-config.txt')

print(f"Hostname: {device_data['hostname']}")
print(f"Type: {device_data['device_type']}")
print(f"Management IP: {device_data['mgmt_ip']}")
print(f"Interfaces: {len(device_data['interfaces'])}")

# Parse neighbor discovery
neighbors = parse_neighbor_file('/path/to/cdp-neighbors.txt')
for neighbor in neighbors:
    print(f"Neighbor: {neighbor['device_id']} via {neighbor['local_interface']}")
```

## Error Handling

Always include proper error handling:

```python
def safe_parse_config(config_file_path):
    """Parse configuration with error handling"""
    try:
        return parse_cisco_config(config_file_path)
    except FileNotFoundError:
        print(f"Config file not found: {config_file_path}")
        return None
    except Exception as e:
        print(f"Error parsing {config_file_path}: {e}")
        return None
```

## Best Practices

1. **Normalize interface names**: Convert "Gi1/0/1" → "GigabitEthernet1/0/1"
2. **Handle abbreviations**: Map "Fa", "Gi", "Te", "Po" to full names
3. **Validate IP addresses**: Use `ipaddress` module to validate
4. **Cross-reference data**: Match CDP device IDs with config hostnames
5. **Handle missing data**: Provide defaults for optional fields
6. **Log parsing issues**: Track which patterns fail to match for debugging
