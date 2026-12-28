
import ipaddress


# ============================================================
# 1. MAJOR SECTION: INTERFACE PROCESSOR
# ============================================================

class InterfaceProcessor:

    # --------------------------------------------------------
    # 1.1 INTERFACE CLASSIFICATION
    # --------------------------------------------------------

    @staticmethod
    def _classify_interface(description, alias=None):
        """
        Classify an interface using its adapter description and alias.
        This is an inference, not guaranteed hardware identification.
        """

        description = (description or "").lower()
        alias = (alias or "").lower()

        if "loopback" in description or "loopback" in alias:
            return "loopback"

        if any(term in description or term in alias
               for term in ("virtualbox", "hyper-v", "virtual", "vethernet")):
            return "virtual"

        if any(term in description or term in alias
               for term in ("wireless", "wi-fi", "wifi")):
            return "wireless"

        if any(term in description or term in alias
               for term in ("ethernet", "gbe")):
            return "ethernet"

        return "unknown"


    # --------------------------------------------------------
    # 1.2 ADDRESS NORMALIZATION AND VALIDATION
    # --------------------------------------------------------

    @staticmethod
    def _normalize_addresses(addresses, expected_version):
        """
        Validate and standardize IP address records.

        Returns:
            normalized: Valid address records.
            warnings: Issues found in individual records.
        """

        normalized = []
        warnings = []

        if addresses is None:
            return normalized, warnings

        if not isinstance(addresses, list):
            warnings.append("Address collection has an unexpected type.")
            return normalized, warnings

        for index, address in enumerate(addresses):

            if not isinstance(address, dict):
                warnings.append(
                    f"Address record {index} is not a dictionary."
                )
                continue

            ip = address.get("Address")
            prefix = address.get("PrefixLength")

            if not ip:
                warnings.append(
                    f"Address record {index} has no IP address."
                )
                continue

            try:
                parsed_ip = ipaddress.ip_address(ip)

                if parsed_ip.version != expected_version:
                    raise ValueError("IP version does not match collection.")

            except (ValueError, TypeError):
                warnings.append(
                    f"Address record {index} contains an invalid IP address."
                )
                continue

            if (
                not isinstance(prefix, int)
                or isinstance(prefix, bool)
                or not 0 <= prefix <= parsed_ip.max_prefixlen
            ):
                warnings.append(
                    f"Address record {index} has an invalid prefix length."
                )
                continue

            normalized.append({
                "address": str(parsed_ip),
                "prefix_length": prefix
            })

        return normalized, warnings


    # --------------------------------------------------------
    # 1.3 GATEWAY NORMALIZATION AND VALIDATION
    # --------------------------------------------------------

    @staticmethod
    def _normalize_gateways(gateways, expected_version):
        """
        Validate gateway addresses and preserve valid entries.
        """

        normalized = []
        warnings = []

        if gateways is None:
            return normalized, warnings

        if isinstance(gateways, str):
            gateways = [gateways]

        if not isinstance(gateways, list):
            warnings.append("Gateway collection has an unexpected type.")
            return normalized, warnings

        for index, gateway in enumerate(gateways):

            if not gateway:
                continue

            try:
                parsed_gateway = ipaddress.ip_address(gateway)

                if parsed_gateway.version != expected_version:
                    raise ValueError("Gateway IP version mismatch.")

                normalized.append(str(parsed_gateway))

            except (ValueError, TypeError):
                warnings.append(
                    f"Gateway record {index} contains an invalid IP address."
                )

        return normalized, warnings


    # --------------------------------------------------------
    # 1.4 INTERFACE RECORD VALIDATION
    # --------------------------------------------------------

    @staticmethod
    def _validate_interface(alias, details):
        """
        Validate the basic interface record structure.

        Returns:
            errors: Issues preventing correct record processing.
            warnings: Missing optional information.
        """

        errors = []
        warnings = []

        if not isinstance(details, dict):
            errors.append("Interface details are not a dictionary.")
            return errors, warnings

        if not alias or not isinstance(alias, str):
            errors.append("Interface alias is missing or invalid.")

        if details.get("index") is None:
            warnings.append("Interface index is missing.")

        if not details.get("mac_address"):
            warnings.append("MAC address is missing.")

        if not details.get("description"):
            warnings.append("Interface description is missing.")

        return errors, warnings


    # --------------------------------------------------------
    # 1.5 MAIN PROCESSING
    # --------------------------------------------------------

    def process(self, snapshot):
        """
        Standardize raw OS interface records and report validation issues.
        """

        if not isinstance(snapshot, dict):
            raise TypeError("Snapshot must be a dictionary.")

        raw_interfaces = snapshot.get("interfaces", {})

        if not isinstance(raw_interfaces, dict):
            raise TypeError("Interfaces collection must be a dictionary.")

        processed = []

        for alias, details in raw_interfaces.items():

            # Validate the basic interface record.
            errors, warnings = self._validate_interface(alias, details)

            # An invalid record cannot be standardized reliably.
            if errors:
                processed.append({
                    "status": "invalid",
                    "raw": details,
                    "validation": {
                        "is_valid": False,
                        "warnings": warnings,
                        "errors": errors
                    }
                })
                continue

            description = details.get("description")

            # Normalize IPv4 and IPv6 address records.
            ipv4, ipv4_warnings = self._normalize_addresses(
                details.get("ipv4"), 4
            )

            ipv6, ipv6_warnings = self._normalize_addresses(
                details.get("ipv6"), 6
            )

            warnings.extend(ipv4_warnings)
            warnings.extend(ipv6_warnings)

            # Normalize gateway records.
            ipv4_gateways, ipv4_gateway_warnings = self._normalize_gateways(
                details.get("ipv4_gateways"), 4
            )

            ipv6_gateways, ipv6_gateway_warnings = self._normalize_gateways(
                details.get("ipv6_gateways"), 6
            )

            warnings.extend(ipv4_gateway_warnings)
            warnings.extend(ipv6_gateway_warnings)

            # Build the standardized interface record.
            interface = {

                "alias": alias,

                "identity": {
                    "index": details.get("index"),
                    "mac_address": details.get("mac_address"),
                    "description": description,
                    "interface_type": self._classify_interface(
                        description, alias
                    )
                },

                "status": {
                    "admin_status": details.get("admin_status"),
                    "operational_status": details.get("operational_status"),
                    "media_connection_state": details.get(
                        "media_connection_state"
                    )
                },

                "configuration": {
                    "ipv4": ipv4,
                    "ipv6": ipv6,

                    "gateways": {
                        "ipv4": ipv4_gateways,
                        "ipv6": ipv6_gateways
                    }
                },

                "validation": {
                    "is_valid": len(errors) == 0,
                    "warnings": warnings,
                    "errors": errors
                }
            }

            processed.append(interface)

        return processed
