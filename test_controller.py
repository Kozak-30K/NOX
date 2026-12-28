
import json
from pathlib import Path

from processor.interface_processor import InterfaceProcessor
from processor.neighbor_processor import NeighborProcessor


def main():

    # Load raw snapshot
    snapshot_path = Path("output/network_snapshot.json")

    with snapshot_path.open("r", encoding="utf-8") as file:
        snapshot = json.load(file)

    # Initialize processors
    interface_processor = InterfaceProcessor()
    neighbor_processor = NeighborProcessor()

    # Process snapshot
    interfaces = interface_processor.process(snapshot)
    neighbors = neighbor_processor.process(snapshot)

    # ==========================================
    # INTERFACE OUTPUT
    # ==========================================

    print("\n========== INTERFACES ==========")

    for interface in interfaces:

        identity = interface["identity"]
        config = interface["configuration"]

        print(f"\nInterface: {interface['alias']}")

        print("\n[IDENTITY]")
        print(f"Index:          {identity['index']}")
        print(f"MAC Address:    {identity['mac_address']}")
        print(f"Description:    {identity['description']}")
        print(f"Type:           {identity['interface_type']}")

        print("\n[IPV4]")
        for address in config["ipv4"]:
            print(
                f"{address['address']}/"
                f"{address['prefix_length']}"
            )

        print("\n[IPV6]")
        for address in config["ipv6"]:
            print(
                f"{address['address']}/"
                f"{address['prefix_length']}"
            )

        print("\n[GATEWAYS]")
        print(f"IPv4: {config['gateways']['ipv4']}")
        print(f"IPv6: {config['gateways']['ipv6']}")

    # ==========================================
    # NEIGHBOUR SUMMARY
    # ==========================================

    print("\n========== NEIGHBOUR SUMMARY ==========")

    total_neighbors = 0

    for category, entries in neighbors.items():

        print(f"{category.capitalize():15}: {len(entries)}")
        total_neighbors += len(entries)

    print(f"{'Total':15}: {total_neighbors}")

    # ==========================================
    # NEIGHBOUR DETAILS
    # ==========================================

    for category, entries in neighbors.items():

        print(f"\n========== {category.upper()} ==========")

        for neighbor in entries:

            classification = neighbor["classification"]
            state = neighbor["state"]

            print(f"\nInterface:       {neighbor['interface']}")
            print(f"IP:              {neighbor['ip']}")
            print(f"MAC:             {neighbor['mac']}")
            print(f"Address Family:  {neighbor['address_family']}")

            print("\n[CLASSIFICATION]")
            print(f"Valid:           {classification['valid']}")
            print(f"Address Type:    {classification['address_type']}")
            print(f"Scope:           {classification['scope']}")
            print(f"IP Version:      {classification['version']}")
            print(f"MAC Type:        {classification['mac_type']}")
            print(
                f"Device Candidate: "
                f"{classification['is_device_candidate']}"
            )

            print("\n[STATE]")
            print(f"Raw State:       {state['raw']}")
            print(f"State Name:      {state['name']}")

            print("-" * 50)

    # ==========================================
    # FINAL SUMMARY
    # ==========================================

    print("\n========== NOX TEST SUMMARY ==========")
    print(f"Interfaces recovered: {len(interfaces)}")
    print(f"Neighbours processed: {total_neighbors}")

    print("\nNeighbour categories:")

    for category, entries in neighbors.items():
        print(f"  {category}: {len(entries)}")

    print("\n======================================")


if __name__ == "__main__":
    main()
