
import ipaddress
import re

# ============================================================
# 1. MAJOR SECTION: NEIGHBOR PROCESSOR
# ============================================================

class NeighborProcessor:

    # --------------------------------------------------------
    # 1.1 CONSTANTS
    # --------------------------------------------------------

    STATE_MAP = {
        0: "unreachable",
        1: "incomplete",
        2: "probe",
        3: "delay",
        4: "stale",
        5: "reachable",
        6: "permanent"
    }

    # --------------------------------------------------------
    # 1.2 IP ADDRESS CLASSIFICATION
    # --------------------------------------------------------

    @staticmethod
    def _classify_ip(address, interface_networks):
        ip = ipaddress.ip_address(address)

        if ip.is_multicast:
            ip_type = "multicast"
        elif ip.is_unspecified:
            ip_type = "unspecified"
        elif ip.is_loopback:
            ip_type = "loopback"
        elif ip.is_link_local:
            ip_type = "link_local"
        else:
            ip_type = "unicast"

        if ip.is_loopback:
            ip_scope = "loopback"
        elif ip.is_link_local:
            ip_scope = "link_local"
        elif ip.is_multicast:
            ip_scope = "multicast"
        elif ip.is_unspecified:
            ip_scope = "unspecified"
        elif ip.is_reserved:
            ip_scope = "reserved"
        elif ip.is_private:
            ip_scope = "private"
        elif ip.is_global:
            ip_scope = "global"
        else:
            ip_scope = "other"

        # Check whether this address is the directed broadcast
        # address of one of the local interface networks.
        is_directed_broadcast = any(
            ip.version == network.version
            and network.prefixlen < network.max_prefixlen
            and ip == network.broadcast_address
            for network in interface_networks
        )

        if ip.version == 4 and str(ip) == "255.255.255.255":
            ip_type = "broadcast"
        elif is_directed_broadcast:
            ip_type = "broadcast"

        return {
            "ip_type": ip_type,
            "ip_scope": ip_scope,
            "is_valid_ip": True,
            "is_device_candidate": ip_type == "unicast"
        }

    # --------------------------------------------------------
    # 1.3 MAC ADDRESS CLASSIFICATION
    # --------------------------------------------------------

    @staticmethod
    def _classify_mac(mac_address):

        if mac_address is None or mac_address == "":
            return "missing", True

        if not isinstance(mac_address, str):
            return "invalid", False

        # Accept standard colon or hyphen separated MAC addresses.
        if not re.fullmatch(
            r"(?:[0-9A-Fa-f]{2}[:-]){5}[0-9A-Fa-f]{2}",
            mac_address
        ):
            return "invalid", False

        normalized_mac = mac_address.replace("-", ":").lower()
        octets = normalized_mac.split(":")
        first_octet = int(octets[0], 16)

        if normalized_mac == "ff:ff:ff:ff:ff:ff":
            return "broadcast", True

        if normalized_mac == "00:00:00:00:00:00":
            return "zero", True

        if first_octet & 1:
            return "multicast", True

        return "unicast", True

    # --------------------------------------------------------
    # 1.4 INTERFACE ASSOCIATION
    # --------------------------------------------------------

    @staticmethod
    def _get_interface_details(snapshot):

        interfaces = snapshot.get("interfaces", {})
        interface_details = {}

        for alias, details in interfaces.items():

            if not isinstance(details, dict):
                continue

            networks = []

            for version in ("ipv4", "ipv6"):
                for address in details.get(version, []):

                    if not isinstance(address, dict):
                        continue

                    ip = address.get("Address")
                    prefix = address.get("PrefixLength")

                    try:
                        if ip is not None and prefix is not None:
                            network = ipaddress.ip_interface(
                                f"{ip}/{prefix}"
                            ).network

                            networks.append(network)

                    except (ValueError, TypeError):
                        continue

            interface_details[alias] = {
                "index": details.get("index"),
                "networks": networks
            }

        return interface_details

    # --------------------------------------------------------
    # 1.5 NEIGHBOR RECORD VALIDATION
    # --------------------------------------------------------

    @staticmethod
    def _validate_neighbor(record):

        errors = []
        warnings = []

        if not isinstance(record, dict):
            errors.append("Neighbor record is not a dictionary.")
            return errors, warnings

        ip_address = record.get("ip_address")

        if not ip_address:
            errors.append("Neighbor IP address is missing.")
        else:
            try:
                ipaddress.ip_address(ip_address)
            except (ValueError, TypeError):
                errors.append("Neighbor IP address is invalid.")

        mac_address = record.get("mac_address")

        if mac_address is None or mac_address == "":
            warnings.append("MAC address is missing.")

        elif not isinstance(mac_address, str):
            warnings.append("MAC address has an unexpected type.")

        if record.get("interface") is None:
            warnings.append("Interface association is missing.")

        return errors, warnings

    # --------------------------------------------------------
    # 1.6 MAIN PROCESSING
    # --------------------------------------------------------

    def process(self, snapshot):

        if not isinstance(snapshot, dict):
            raise TypeError("Snapshot must be a dictionary.")

        raw_neighbors = snapshot.get("neighbors", [])

        if not isinstance(raw_neighbors, list):
            raise TypeError("Neighbors collection must be a list.")

        interface_details = self._get_interface_details(snapshot)

        processed = {
            "unicast": [],
            "multicast": [],
            "broadcast": [],
            "other": []
        }

        for record in raw_neighbors:

            errors, warnings = self._validate_neighbor(record)

            if errors:
                processed["other"].append({
                    "raw": record,
                    "validation": {
                        "is_valid": False,
                        "warnings": warnings,
                        "errors": errors
                    }
                })
                continue

            ip_address = record.get("ip_address")
            mac_address = record.get("mac_address")
            interface_alias = record.get("interface")

            details = interface_details.get(interface_alias, {})

            # IP classification
            parsed_ip = ipaddress.ip_address(ip_address)

            classification = self._classify_ip(
                ip_address,
                details.get("networks", [])
            )

            # MAC classification
            mac_type, mac_valid = self._classify_mac(mac_address)

            if not mac_valid:
                warnings.append("MAC address format is invalid.")

            classification["mac_type"] = mac_type

            # Neighbour state
            raw_state = record.get("state")
            current_state = self.STATE_MAP.get(
                raw_state,
                "unknown"
            )

            neighbor = {
                "identity": {
                    "ip_address": str(parsed_ip),
                    "mac_address": mac_address,
                    "address_family": (
                        "IPv4" if parsed_ip.version == 4 else "IPv6"
                    )
                },

                "interface": {
                    "alias": interface_alias,
                    "index": details.get("index")
                },

                "state": {
                    "current": current_state,
                    "raw": raw_state
                },

                "classification": classification,

                "validation": {
                    "is_valid": len(errors) == 0,
                    "warnings": warnings,
                    "errors": errors
                }
            }

            category = classification["ip_type"]

            if category not in processed:
                category = "other"

            processed[category].append(neighbor)

        return processed
