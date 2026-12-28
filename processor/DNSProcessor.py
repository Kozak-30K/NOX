
import ipaddress

# ============================================================
# 1. MAJOR SECTION: DNS PROCESSOR
# ============================================================

class DNSProcessor:

    # --------------------------------------------------------
    # 1.1 CONSTANTS
    # --------------------------------------------------------

    # Windows AddressFamily values
    ADDRESS_FAMILIES = {
        2: "IPv4",
        23: "IPv6"
    }

    # --------------------------------------------------------
    # 1.2 SERVER ADDRESS VALIDATION
    # --------------------------------------------------------

    @staticmethod
    def _process_server_address(address, address_family):

        ip = ipaddress.ip_address(address)

        expected_version = {
            "IPv4": 4,
            "IPv6": 6
        }.get(address_family)

        if ip.version != expected_version:
            raise ValueError(
                "DNS server IP version does not match address family."
            )

        return {
            "address": str(ip)
        }

    # --------------------------------------------------------
    # 1.3 DNS SERVER PROCESSING
    # --------------------------------------------------------

    def _process_servers(self, raw_servers):

        processed_servers = []

        for record in raw_servers:

            if not isinstance(record, dict):
                processed_servers.append({
                    "raw": record,
                    "validation": {
                        "is_valid": False,
                        "warnings": [],
                        "errors": [
                            "DNS server record is not a dictionary."
                        ]
                    }
                })
                continue

            errors = []
            warnings = []

            interface = {
                "alias": record.get("interface"),
                "index": record.get("interface_index")
            }

            raw_family = record.get("address_family")

            address_family = self.ADDRESS_FAMILIES.get(raw_family)

            if address_family is None:
                errors.append("DNS address family is missing or invalid.")

            raw_addresses = record.get("servers")

            if raw_addresses is None:
                raw_addresses = []
                warnings.append("DNS server collection is missing.")

            elif not isinstance(raw_addresses, list):
                errors.append("DNS server collection has an unexpected type.")

            if errors:
                processed_servers.append({
                    "raw": record,
                    "validation": {
                        "is_valid": False,
                        "warnings": warnings,
                        "errors": errors
                    }
                })
                continue

            servers = []

            for index, address in enumerate(raw_addresses):

                try:
                    server = self._process_server_address(
                        address,
                        address_family
                    )

                    servers.append(server)

                except (ValueError, TypeError):
                    warnings.append(
                        f"DNS server address at index {index} is invalid."
                    )

            processed_servers.append({
                "interface": interface,
                "address_family": address_family,
                "servers": servers,
                "validation": {
                    "is_valid": True,
                    "warnings": warnings,
                    "errors": []
                }
            })

        return processed_servers

    # --------------------------------------------------------
    # 1.4 CONNECTION-SPECIFIC SUFFIX PROCESSING
    # --------------------------------------------------------

    @staticmethod
    def _process_suffixes(raw_suffixes):

        processed_suffixes = []

        for record in raw_suffixes:

            if not isinstance(record, dict):

                processed_suffixes.append({
                    "raw": record,
                    "validation": {
                        "is_valid": False,
                        "warnings": [],
                        "errors": [
                            "DNS suffix record is not a dictionary."
                        ]
                    }
                })

                continue

            suffix = record.get("connection_specific_suffix")

            warnings = []

            if suffix is not None and not isinstance(suffix, str):
                warnings.append(
                    "Connection-specific DNS suffix has an unexpected type."
                )
                suffix = None

            processed_suffixes.append({
                "interface": {
                    "alias": record.get("interface"),
                    "index": record.get("interface_index")
                },

                "connection_specific_suffix": suffix or None,

                "validation": {
                    "is_valid": True,
                    "warnings": warnings,
                    "errors": []
                }
            })

        return processed_suffixes

    # --------------------------------------------------------
    # 1.5 MAIN PROCESSING
    # --------------------------------------------------------

    def process(self, snapshot):

        if not isinstance(snapshot, dict):
            raise TypeError("Snapshot must be a dictionary.")

        raw_dns = snapshot.get("dns", {})

        if not isinstance(raw_dns, dict):
            raise TypeError("DNS collection must be a dictionary.")

        raw_servers = raw_dns.get("servers", [])
        raw_suffixes = raw_dns.get("suffixes", [])

        if not isinstance(raw_servers, list):
            raise TypeError("DNS servers collection must be a list.")

        if not isinstance(raw_suffixes, list):
            raise TypeError("DNS suffixes collection must be a list.")

        return {
            "servers": self._process_servers(raw_servers),
            "suffixes": self._process_suffixes(raw_suffixes)
        }
