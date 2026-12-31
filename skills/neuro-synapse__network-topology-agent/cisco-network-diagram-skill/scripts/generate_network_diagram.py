#!/usr/bin/env python3
"""
Cisco Network Diagram Generator

This script parses Cisco device configurations and generates Draw.io network diagrams.
It extracts topology information from configuration files and CDP/LLDP neighbor data.

Usage:
    python generate_network_diagram.py <config_directory> <output_file>

Example:
    python generate_network_diagram.py /mnt/user-data/uploads/configs network-diagram.drawio
"""

import os
import re
import sys
import argparse
from pathlib import Path
from typing import Dict, List, Tuple, Optional, Set

try:
    from drawio_network_plot import create_graph, Node, Edge
except ImportError:
    print("Error: drawio-network-plot not installed")
    print("Install with: pip install drawio-network-plot --break-system-packages")
    sys.exit(1)


class CiscoConfigParser:
    """Parser for Cisco device configurations"""
    
    @staticmethod
    def extract_hostname(config_text: str) -> str:
        """Extract hostname from configuration"""
        match = re.search(r'^hostname\s+(\S+)', config_text, re.MULTILINE)
        return match.group(1) if match else "Unknown"
    
    @staticmethod
    def infer_device_type(config_text: str) -> str:
        """Infer device type from configuration"""
        # Firewall indicators
        if re.search(r'(class-map|zone-pair|asa)', config_text, re.IGNORECASE):
            return "firewall"
        
        # Router indicators (routing protocols or ip routing)
        if re.search(r'router (ospf|bgp|eigrp|rip)', config_text, re.IGNORECASE):
            return "router"
        
        # L3 switch (ip routing + vlans)
        if re.search(r'ip routing', config_text, re.IGNORECASE):
            if re.search(r'vlan \d+', config_text, re.IGNORECASE):
                return "router"
        
        # Default to switch
        return "switch"
    
    @staticmethod
    def extract_mgmt_ip(config_text: str) -> str:
        """Extract management IP address"""
        # Try common management interfaces
        patterns = [
            r'interface\s+(GigabitEthernet0/0|Management\s*\d+|Vlan\s*1).*?ip address\s+(\S+)\s+(\S+)',
            r'interface\s+.*?management.*?ip address\s+(\S+)\s+(\S+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, config_text, re.IGNORECASE | re.DOTALL)
            if match:
                groups = match.groups()
                return groups[-2]  # IP address
        
        return "Unknown"
    
    @staticmethod
    def parse_cdp_neighbors(cdp_text: str) -> List[Dict]:
        """Parse CDP neighbors detail output"""
        neighbors = []
        
        # Split into device blocks
        device_blocks = re.split(r'-{5,}', cdp_text)
        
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
            
            # Local Interface
            match = re.search(r'Interface:\s*(\S+)', block)
            if match:
                neighbor['local_interface'] = match.group(1)
            
            # Remote Interface (Port ID)
            match = re.search(r'Port ID.*?:\s*(\S+)', block)
            if match:
                neighbor['remote_interface'] = match.group(1)
            
            if 'device_id' in neighbor:
                neighbors.append(neighbor)
        
        return neighbors
    
    @staticmethod
    def normalize_interface_name(interface: str) -> str:
        """Normalize interface names to short form"""
        # Create mapping of abbreviations
        mappings = {
            'GigabitEthernet': 'Gi',
            'TenGigabitEthernet': 'Te',
            'FortyGigabitEthernet': 'Fo',
            'FastEthernet': 'Fa',
            'Ethernet': 'Et',
            'Port-channel': 'Po',
        }
        
        for full, short in mappings.items():
            interface = interface.replace(full, short)
        
        return interface


class NetworkDiagramGenerator:
    """Generate Draw.io network diagrams from parsed configurations"""
    
    def __init__(self, direction: str = "TB"):
        self.direction = direction
        self.devices: Dict[str, Dict] = {}
        self.connections: List[Dict] = []
        self.graph = None
    
    def add_device(self, hostname: str, device_type: str, mgmt_ip: str):
        """Add a device to the topology"""
        self.devices[hostname] = {
            'type': device_type,
            'mgmt_ip': mgmt_ip
        }
    
    def add_connection(self, source: str, source_int: str, 
                      target: str, target_int: str, 
                      label_info: str = ""):
        """Add a connection between devices"""
        self.connections.append({
            'source': source,
            'source_int': source_int,
            'target': target,
            'target_int': target_int,
            'label_info': label_info
        })
    
    def generate_diagram(self, output_file: str):
        """Generate the Draw.io diagram"""
        self.graph = create_graph(filename=output_file, direction=self.direction)
        
        # Add devices as nodes
        for hostname, info in self.devices.items():
            label = f"{hostname}\n{info['mgmt_ip']}"
            node = Node(
                id=hostname,
                label=label,
                device_type=info['type']
            )
            self.graph.add_node(node)
        
        # Add connections as edges (deduplicate bidirectional links)
        seen_connections: Set[Tuple] = set()
        
        for conn in self.connections:
            # Create a normalized connection key
            conn_key = tuple(sorted([
                f"{conn['source']}:{conn['source_int']}", 
                f"{conn['target']}:{conn['target_int']}"
            ]))
            
            if conn_key in seen_connections:
                continue
            
            # Normalize interface names
            source_int = CiscoConfigParser.normalize_interface_name(conn['source_int'])
            target_int = CiscoConfigParser.normalize_interface_name(conn['target_int'])
            
            # Build label
            label = f"{source_int} ↔ {target_int}"
            if conn['label_info']:
                label += f"\n{conn['label_info']}"
            
            edge = Edge(
                source=conn['source'],
                target=conn['target'],
                label=label
            )
            self.graph.add_edge(edge)
            seen_connections.add(conn_key)
        
        # Generate the diagram
        self.graph.draw()
        print(f"✓ Diagram generated: {output_file}")


def process_config_directory(config_dir: Path, output_file: str):
    """Process all configuration files in a directory"""
    
    parser = CiscoConfigParser()
    generator = NetworkDiagramGenerator(direction="TB")
    
    print(f"Processing configurations in: {config_dir}")
    
    # Find all config files
    config_files = []
    for ext in ['*.txt', '*.cfg', '*.conf']:
        config_files.extend(config_dir.glob(ext))
    
    if not config_files:
        print(f"Error: No configuration files found in {config_dir}")
        sys.exit(1)
    
    print(f"Found {len(config_files)} configuration files")
    
    # Parse each configuration file
    device_neighbors = {}
    
    for config_file in config_files:
        print(f"  - Parsing {config_file.name}")
        
        try:
            with open(config_file, 'r', encoding='utf-8', errors='ignore') as f:
                config_text = f.read()
            
            # Extract device information
            hostname = parser.extract_hostname(config_text)
            device_type = parser.infer_device_type(config_text)
            mgmt_ip = parser.extract_mgmt_ip(config_text)
            
            # Add device to diagram
            generator.add_device(hostname, device_type, mgmt_ip)
            
            # Try to find CDP/LLDP neighbor information
            # Look for files with same name but _cdp or _neighbors suffix
            neighbor_file = None
            for suffix in ['_cdp', '_neighbors', '_lldp']:
                potential_file = config_file.parent / f"{config_file.stem}{suffix}.txt"
                if potential_file.exists():
                    neighbor_file = potential_file
                    break
            
            # Also check if the config file itself contains CDP output
            if 'Device ID:' in config_text:
                neighbors = parser.parse_cdp_neighbors(config_text)
                device_neighbors[hostname] = neighbors
            elif neighbor_file:
                print(f"    Found neighbor data: {neighbor_file.name}")
                with open(neighbor_file, 'r', encoding='utf-8', errors='ignore') as f:
                    neighbor_text = f.read()
                
                if 'Device ID:' in neighbor_text:
                    neighbors = parser.parse_cdp_neighbors(neighbor_text)
                    device_neighbors[hostname] = neighbors
            
        except Exception as e:
            print(f"    Warning: Error parsing {config_file.name}: {e}")
            continue
    
    # Add connections from neighbor data
    print("\nProcessing neighbor relationships...")
    for hostname, neighbors in device_neighbors.items():
        for neighbor in neighbors:
            generator.add_connection(
                source=hostname,
                source_int=neighbor.get('local_interface', 'Unknown'),
                target=neighbor.get('device_id', 'Unknown'),
                target_int=neighbor.get('remote_interface', 'Unknown')
            )
    
    # Generate the diagram
    print("\nGenerating diagram...")
    generator.generate_diagram(output_file)
    
    # Print summary
    print(f"\nSummary:")
    print(f"  Devices: {len(generator.devices)}")
    print(f"  Connections: {len(generator.connections)}")
    print(f"  Output: {output_file}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Generate Draw.io network diagrams from Cisco configurations",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process configs and create diagram
  python generate_network_diagram.py /path/to/configs network.drawio
  
  # Use horizontal layout
  python generate_network_diagram.py /path/to/configs network.drawio --direction LR
        """
    )
    
    parser.add_argument(
        'config_directory',
        type=str,
        help='Directory containing Cisco configuration files'
    )
    
    parser.add_argument(
        'output_file',
        type=str,
        help='Output Draw.io diagram file (.drawio)'
    )
    
    parser.add_argument(
        '--direction',
        type=str,
        choices=['TB', 'LR'],
        default='TB',
        help='Diagram layout direction (TB=top-bottom, LR=left-right)'
    )
    
    args = parser.parse_args()
    
    # Validate input directory
    config_dir = Path(args.config_directory)
    if not config_dir.exists():
        print(f"Error: Directory not found: {config_dir}")
        sys.exit(1)
    
    if not config_dir.is_dir():
        print(f"Error: Not a directory: {config_dir}")
        sys.exit(1)
    
    # Ensure output filename has correct extension
    output_file = args.output_file
    if not output_file.endswith('.drawio'):
        output_file += '.drawio'
    
    # Process configurations and generate diagram
    try:
        process_config_directory(config_dir, output_file)
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
