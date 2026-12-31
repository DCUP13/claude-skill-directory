# Draw.io Network Diagram Examples

Complete working examples for different network topology scenarios.

## Table of Contents

1. [Simple Three-Router Network](#simple-three-router-network)
2. [Data Center with Spine-Leaf](#data-center-with-spine-leaf)
3. [Branch Office WAN](#branch-office-wan)
4. [Campus Network](#campus-network)
5. [MPLS Service Provider](#mpls-service-provider)
6. [Multi-Layer Visualization](#multi-layer-visualization)

## Simple Three-Router Network

Basic topology with three routers connected in a triangle.

```python
from drawio_network_plot import create_graph, Node, Edge

# Create graph
graph = create_graph(filename="simple-network.drawio", direction="LR")

# Add routers
r1 = Node(id="R1", label="Router-1\n10.0.0.1", device_type="router")
r2 = Node(id="R2", label="Router-2\n10.0.0.2", device_type="router")
r3 = Node(id="R3", label="Router-3\n10.0.0.3", device_type="router")

graph.add_node(r1)
graph.add_node(r2)
graph.add_node(r3)

# Add connections
e1 = Edge(
    source="R1",
    target="R2",
    label="Gi0/0 ↔ Gi0/0\n10.1.1.0/30\nOSPF Area 0"
)
e2 = Edge(
    source="R2",
    target="R3",
    label="Gi0/1 ↔ Gi0/0\n10.1.2.0/30\nOSPF Area 0"
)
e3 = Edge(
    source="R3",
    target="R1",
    label="Gi0/1 ↔ Gi0/1\n10.1.3.0/30\nOSPF Area 0"
)

graph.add_edge(e1)
graph.add_edge(e2)
graph.add_edge(e3)

# Generate
graph.draw()
```

## Data Center with Spine-Leaf

Two-tier Clos architecture with spine and leaf switches.

```python
from drawio_network_plot import create_graph, Node, Edge, Container

# Create graph with top-down layout
graph = create_graph(filename="datacenter.drawio", direction="TB")

# Spine layer
spine1 = Node(
    id="Spine-1",
    label="Spine-Switch-1\n172.16.1.1",
    device_type="router",
    fill_color="#4A90E2"
)
spine2 = Node(
    id="Spine-2",
    label="Spine-Switch-2\n172.16.1.2",
    device_type="router",
    fill_color="#4A90E2"
)

# Leaf layer
leaf1 = Node(
    id="Leaf-1",
    label="Leaf-Switch-1\n172.16.2.1",
    device_type="switch",
    fill_color="#50C878"
)
leaf2 = Node(
    id="Leaf-2",
    label="Leaf-Switch-2\n172.16.2.2",
    device_type="switch",
    fill_color="#50C878"
)
leaf3 = Node(
    id="Leaf-3",
    label="Leaf-Switch-3\n172.16.2.3",
    device_type="switch",
    fill_color="#50C878"
)

# Servers
server1 = Node(id="Server-1", label="Web-Server-1", device_type="server")
server2 = Node(id="Server-2", label="DB-Server-1", device_type="server")
server3 = Node(id="Server-3", label="App-Server-1", device_type="server")

# Add nodes
for node in [spine1, spine2, leaf1, leaf2, leaf3, server1, server2, server3]:
    graph.add_node(node)

# Spine to Leaf connections (full mesh)
connections = [
    ("Spine-1", "Leaf-1", "Te1/1 ↔ Te1/1\n40Gbps"),
    ("Spine-1", "Leaf-2", "Te1/2 ↔ Te1/1\n40Gbps"),
    ("Spine-1", "Leaf-3", "Te1/3 ↔ Te1/1\n40Gbps"),
    ("Spine-2", "Leaf-1", "Te1/1 ↔ Te1/2\n40Gbps"),
    ("Spine-2", "Leaf-2", "Te1/2 ↔ Te1/2\n40Gbps"),
    ("Spine-2", "Leaf-3", "Te1/3 ↔ Te1/2\n40Gbps"),
]

for source, target, label in connections:
    graph.add_edge(Edge(source=source, target=target, label=label))

# Leaf to Server connections
server_connections = [
    ("Leaf-1", "Server-1", "Gi1/1 ↔ eth0\n10Gbps"),
    ("Leaf-2", "Server-2", "Gi1/1 ↔ eth0\n10Gbps"),
    ("Leaf-3", "Server-3", "Gi1/1 ↔ eth0\n10Gbps"),
]

for source, target, label in server_connections:
    graph.add_edge(Edge(source=source, target=target, label=label))

# Create containers
spine_container = Container(
    id="spine-layer",
    label="Spine Layer",
    children=["Spine-1", "Spine-2"]
)
leaf_container = Container(
    id="leaf-layer",
    label="Leaf Layer",
    children=["Leaf-1", "Leaf-2", "Leaf-3"]
)

graph.add_container(spine_container)
graph.add_container(leaf_container)

# Generate
graph.draw()
```

## Branch Office WAN

Hub-and-spoke topology with MPLS connectivity.

```python
from drawio_network_plot import create_graph, Node, Edge

graph = create_graph(filename="branch-wan.drawio", direction="LR")

# Headquarters
hq_router = Node(
    id="HQ-Router",
    label="HQ-Core-Router\n192.168.0.1",
    device_type="router",
    fill_color="#FF6B6B"
)
hq_firewall = Node(
    id="HQ-FW",
    label="HQ-Firewall\n192.168.0.2",
    device_type="firewall"
)

# MPLS Cloud
mpls_cloud = Node(
    id="MPLS",
    label="MPLS Network\nProvider WAN",
    device_type="cloud"
)

# Branch offices
branch1 = Node(
    id="Branch-1",
    label="Branch-1-Router\n10.1.0.1",
    device_type="router"
)
branch2 = Node(
    id="Branch-2",
    label="Branch-2-Router\n10.2.0.1",
    device_type="router"
)
branch3 = Node(
    id="Branch-3",
    label="Branch-3-Router\n10.3.0.1",
    device_type="router"
)

# Internet
internet = Node(id="Internet", label="Internet", device_type="cloud")

# Add nodes
for node in [hq_router, hq_firewall, mpls_cloud, branch1, branch2, branch3, internet]:
    graph.add_node(node)

# HQ connections
graph.add_edge(Edge(
    source="HQ-Router",
    target="HQ-FW",
    label="Gi0/0 ↔ Gi0/0\n10.0.0.0/30"
))
graph.add_edge(Edge(
    source="HQ-FW",
    target="Internet",
    label="Outside\n1Gbps"
))

# HQ to MPLS (primary)
graph.add_edge(Edge(
    source="HQ-Router",
    target="MPLS",
    label="Primary\nGi0/1 → PE1\n100Mbps MPLS",
    style="solid"
))

# HQ to MPLS (backup)
graph.add_edge(Edge(
    source="HQ-Router",
    target="MPLS",
    label="Backup\nGi0/2 → PE2\n100Mbps MPLS",
    style="dashed",
    color="#999999"
))

# Branch to MPLS connections
branches_config = [
    ("Branch-1", "20Mbps", "Gi0/0"),
    ("Branch-2", "20Mbps", "Gi0/0"),
    ("Branch-3", "10Mbps", "Gi0/0")
]

for branch_id, bandwidth, interface in branches_config:
    graph.add_edge(Edge(
        source=branch_id,
        target="MPLS",
        label=f"{interface}\n{bandwidth} MPLS"
    ))

# Generate
graph.draw()
```

## Campus Network

Three-tier hierarchical design with core, distribution, and access layers.

```python
from drawio_network_plot import create_graph, Node, Edge, Container

graph = create_graph(filename="campus.drawio", direction="TB")

# Core layer
core1 = Node(
    id="Core-1",
    label="Core-Switch-1\n10.10.0.1",
    device_type="router",
    fill_color="#E74C3C"
)
core2 = Node(
    id="Core-2",
    label="Core-Switch-2\n10.10.0.2",
    device_type="router",
    fill_color="#E74C3C"
)

# Distribution layer - Building A
dist_a1 = Node(
    id="Dist-A1",
    label="Dist-A-Switch-1\n10.20.1.1",
    device_type="router",
    fill_color="#3498DB"
)
dist_a2 = Node(
    id="Dist-A2",
    label="Dist-A-Switch-2\n10.20.1.2",
    device_type="router",
    fill_color="#3498DB"
)

# Distribution layer - Building B
dist_b1 = Node(
    id="Dist-B1",
    label="Dist-B-Switch-1\n10.20.2.1",
    device_type="router",
    fill_color="#3498DB"
)
dist_b2 = Node(
    id="Dist-B2",
    label="Dist-B-Switch-2\n10.20.2.2",
    device_type="router",
    fill_color="#3498DB"
)

# Access layer - Building A
access_a1 = Node(id="Access-A1", label="Access-A-SW-1", device_type="switch")
access_a2 = Node(id="Access-A2", label="Access-A-SW-2", device_type="switch")

# Access layer - Building B
access_b1 = Node(id="Access-B1", label="Access-B-SW-1", device_type="switch")
access_b2 = Node(id="Access-B2", label="Access-B-SW-2", device_type="switch")

# Add all nodes
nodes = [
    core1, core2,
    dist_a1, dist_a2, dist_b1, dist_b2,
    access_a1, access_a2, access_b1, access_b2
]
for node in nodes:
    graph.add_node(node)

# Core interconnect
graph.add_edge(Edge(
    source="Core-1",
    target="Core-2",
    label="Po1 (10Gbps)\nVSS"
))

# Core to Distribution - Building A
for dist in ["Dist-A1", "Dist-A2"]:
    for core in ["Core-1", "Core-2"]:
        graph.add_edge(Edge(
            source=core,
            target=dist,
            label="10Gbps"
        ))

# Core to Distribution - Building B
for dist in ["Dist-B1", "Dist-B2"]:
    for core in ["Core-1", "Core-2"]:
        graph.add_edge(Edge(
            source=core,
            target=dist,
            label="10Gbps"
        ))

# Distribution to Access - Building A
for access in ["Access-A1", "Access-A2"]:
    for dist in ["Dist-A1", "Dist-A2"]:
        graph.add_edge(Edge(
            source=dist,
            target=access,
            label="1Gbps Trunk"
        ))

# Distribution to Access - Building B
for access in ["Access-B1", "Access-B2"]:
    for dist in ["Dist-B1", "Dist-B2"]:
        graph.add_edge(Edge(
            source=dist,
            target=access,
            label="1Gbps Trunk"
        ))

# Create containers
core_container = Container(
    id="core-layer",
    label="Core Layer",
    children=["Core-1", "Core-2"]
)

building_a_container = Container(
    id="building-a",
    label="Building A",
    children=["Dist-A1", "Dist-A2", "Access-A1", "Access-A2"]
)

building_b_container = Container(
    id="building-b",
    label="Building B",
    children=["Dist-B1", "Dist-B2", "Access-B1", "Access-B2"]
)

graph.add_container(core_container)
graph.add_container(building_a_container)
graph.add_container(building_b_container)

# Generate
graph.draw()
```

## MPLS Service Provider

Provider Edge (PE) and Customer Edge (CE) routers with VRFs.

```python
from drawio_network_plot import create_graph, Node, Edge

graph = create_graph(filename="mpls-provider.drawio", direction="LR")

# Provider core
p1 = Node(
    id="P1",
    label="Provider-Core-1\nLSR",
    device_type="router",
    fill_color="#9B59B6"
)
p2 = Node(
    id="P2",
    label="Provider-Core-2\nLSR",
    device_type="router",
    fill_color="#9B59B6"
)

# Provider Edge routers
pe1 = Node(
    id="PE1",
    label="PE-Router-1\n10.0.1.1",
    device_type="router",
    fill_color="#E67E22"
)
pe2 = Node(
    id="PE2",
    label="PE-Router-2\n10.0.2.1",
    device_type="router",
    fill_color="#E67E22"
)

# Customer Edge routers
ce1 = Node(
    id="CE1",
    label="Customer-1-CE\n192.168.1.1",
    device_type="router"
)
ce2 = Node(
    id="CE2",
    label="Customer-2-CE\n192.168.2.1",
    device_type="router"
)

# Add nodes
for node in [p1, p2, pe1, pe2, ce1, ce2]:
    graph.add_node(node)

# Provider core mesh
graph.add_edge(Edge(
    source="P1",
    target="P2",
    label="MPLS LSP\n10Gbps"
))
graph.add_edge(Edge(
    source="PE1",
    target="P1",
    label="MPLS\n10Gbps"
))
graph.add_edge(Edge(
    source="PE1",
    target="P2",
    label="MPLS\n10Gbps"
))
graph.add_edge(Edge(
    source="PE2",
    target="P1",
    label="MPLS\n10Gbps"
))
graph.add_edge(Edge(
    source="PE2",
    target="P2",
    label="MPLS\n10Gbps"
))

# PE to CE connections
graph.add_edge(Edge(
    source="PE1",
    target="CE1",
    label="VRF: Customer-1\nBGP AS 65001\n100Mbps"
))
graph.add_edge(Edge(
    source="PE2",
    target="CE2",
    label="VRF: Customer-2\nBGP AS 65002\n100Mbps"
))

# Virtual connection (L3VPN)
graph.add_edge(Edge(
    source="CE1",
    target="CE2",
    label="L3VPN\nVRF Route Exchange",
    style="dashed",
    color="#3498DB"
))

# Generate
graph.draw()
```

## Multi-Layer Visualization

Create separate diagrams for physical, L2, and L3 views.

### Physical Layer

```python
from drawio_network_plot import create_graph, Node, Edge

# Physical connectivity only
graph = create_graph(filename="physical-layer.drawio", direction="TB")

devices = {
    "R1": Node(id="R1", label="Core Router 1", device_type="router"),
    "R2": Node(id="R2", label="Core Router 2", device_type="router"),
    "SW1": Node(id="SW1", label="Switch 1", device_type="switch"),
    "SW2": Node(id="SW2", label="Switch 2", device_type="switch"),
}

for node in devices.values():
    graph.add_node(node)

# Physical connections with cable types
connections = [
    ("R1", "R2", "Fiber\n10GBASE-SR"),
    ("R1", "SW1", "Fiber\n1000BASE-SX"),
    ("R2", "SW2", "Fiber\n1000BASE-SX"),
    ("SW1", "SW2", "Copper\n1000BASE-T"),
]

for source, target, label in connections:
    graph.add_edge(Edge(source=source, target=target, label=label))

graph.draw()
```

### Layer 2 (VLAN) View

```python
# VLAN and trunk visualization
graph = create_graph(filename="layer2-vlans.drawio", direction="TB")

# Use same devices but focus on L2
for node in devices.values():
    graph.add_node(node)

# Trunk links with VLANs
trunks = [
    ("R1", "SW1", "Trunk\nVLANs: 10,20,30,100"),
    ("R2", "SW2", "Trunk\nVLANs: 10,20,30,100"),
    ("SW1", "SW2", "Trunk\nVLANs: 10,20,30"),
]

for source, target, label in trunks:
    graph.add_edge(Edge(source=source, target=target, label=label))

graph.draw()
```

### Layer 3 (Routing) View

```python
# Routing and subnets
graph = create_graph(filename="layer3-routing.drawio", direction="TB")

# Only show L3 devices
l3_devices = {k: v for k, v in devices.items() if k.startswith('R')}
for node in l3_devices.values():
    graph.add_node(node)

# L3 connections with subnets and protocols
l3_connections = [
    ("R1", "R2", "10.0.0.0/30\nOSPF Area 0\nCost: 1"),
]

for source, target, label in l3_connections:
    graph.add_edge(Edge(source=source, target=target, label=label))

# Add routing protocol info as node metadata
# (This would typically be displayed as annotations)

graph.draw()
```

## Tips for Complex Diagrams

### Use Manual Positioning for Large Networks

```python
# Calculate positions programmatically
row_height = 150
col_width = 200

# Place spine switches
for i, spine in enumerate(spine_switches):
    node = Node(
        id=spine,
        label=spine,
        device_type="router",
        x=i * col_width,
        y=0
    )
    graph.add_node(node)

# Place leaf switches
for i, leaf in enumerate(leaf_switches):
    node = Node(
        id=leaf,
        label=leaf,
        device_type="switch",
        x=i * col_width,
        y=row_height
    )
    graph.add_node(node)
```

### Group Devices by Function

```python
# Create functional groups
from drawio_network_plot import Container

dmz_devices = ["web-srv-1", "web-srv-2", "fw-dmz"]
internal_devices = ["db-srv-1", "app-srv-1", "fw-internal"]

dmz_container = Container(
    id="dmz-zone",
    label="DMZ Zone",
    children=dmz_devices,
    fill_color="#FFE5E5"
)

internal_container = Container(
    id="internal-zone",
    label="Internal Zone",
    children=internal_devices,
    fill_color="#E5FFE5"
)

graph.add_container(dmz_container)
graph.add_container(internal_container)
```

### Add Legends

```python
# Create legend as separate nodes
legend_items = [
    Node(id="legend-router", label="Router", device_type="router", x=0, y=0),
    Node(id="legend-switch", label="Switch", device_type="switch", x=0, y=50),
    Node(id="legend-firewall", label="Firewall", device_type="firewall", x=0, y=100),
]

for item in legend_items:
    graph.add_node(item)
```

## Best Practices from Examples

1. **Use consistent naming**: Standardize device ID formats
2. **Color code by role**: Core (red), Distribution (blue), Access (green)
3. **Label connections clearly**: Include interfaces, bandwidth, protocols
4. **Group logically**: Use containers for buildings, VLANs, security zones
5. **Show redundancy**: Use dashed lines for backup paths
6. **Indicate protocol info**: Add OSPF areas, BGP AS numbers, VLAN IDs
7. **Keep it simple**: Create multiple focused diagrams rather than one complex diagram
