import ipaddress

# ============================================================
# 1. MAJOR SECTION: ROUTE PROCESSOR
# ============================================================

class RouteProcessor:

    # --------------------------------------------------------
    # 1.1 DESTINATION PARSING AND CLASSIFICATION
    # --------------------------------------------------------

    @staticmethod
    def _parse_destination(destination):

        network = ipaddress.ip_network(destination, strict=False)

        is_broadcast = (
            network.version == 4
            and network.prefixlen == 32
            and network.network_address
            == ipaddress.IPv4Address("255.255.255.255")
        )

        return {
            "network_address": str(network.network_address),
            "prefix_length": network.prefixlen,
            "cidr": str(network),
            "address_family": (
                "IPv4" if network.version == 4 else "IPv6"
            ),
            "is_default": network.prefixlen == 0,
            "is_host_route": (
                network.prefixlen == network.max_prefixlen
            ),
            "is_multicast": network.is_multicast,
            "is_broadcast": is_broadcast,
            "is_loopback": network.is_loopback,
            "is_link_local": network.is_link_local
        }

    # --------------------------------------------------------
    # 1.2 GATEWAY CLASSIFICATION
    # --------------------------------------------------------

    @staticmethod
    def _classify_gateway(gateway, ip_version):

        if gateway is None or gateway == "":
            raise ValueError("Gateway is missing.")

        address = ipaddress.ip_address(gateway)

        if address.version != ip_version:
            raise ValueError(
                "Gateway and destination IP versions differ."
            )

        if address.is_unspecified:
            return {
                "type": "direct",
                "address": None
            }

        return {
            "type": "next_hop",
            "address": str(address)
        }

    # --------------------------------------------------------
    # 1.3 ROUTE RECORD VALIDATION
    # --------------------------------------------------------

    @staticmethod
    def _validate_route(route):

        errors = []
        warnings = []

        if not isinstance(route, dict):
            errors.append("Route record is not a dictionary.")
            return errors, warnings

        destination = route.get("destination")

        if not destination:
            errors.append("Route destination is missing.")
        else:
            try:
                ipaddress.ip_network(destination, strict=False)
            except (ValueError, TypeError):
                errors.append("Route destination is invalid.")

        gateway = route.get("gateway")

        if gateway is None or gateway == "":
            errors.append("Route gateway is missing.")

        metric = route.get("metric")

        if metric is not None:
            if (
                not isinstance(metric, int)
                or isinstance(metric, bool)
                or metric < 0
            ):
                warnings.append("Route metric is invalid.")

        if route.get("interface") is None:
            warnings.append("Route interface is missing.")

        return errors, warnings

    # --------------------------------------------------------
    # 1.4 MAIN PROCESSING
    # --------------------------------------------------------

    def process(self, snapshot):

        if not isinstance(snapshot, dict):
            raise TypeError("Snapshot must be a dictionary.")

        raw_routes = snapshot.get("routes", [])

        if not isinstance(raw_routes, list):
            raise TypeError("Routes collection must be a list.")

        processed_routes = []

        for route in raw_routes:

            errors, warnings = self._validate_route(route)

            if errors:
                processed_routes.append({
                    "raw": route,
                    "validation": {
                        "is_valid": False,
                        "warnings": warnings,
                        "errors": errors
                    }
                })
                continue

            try:
                destination = route.get("destination")
                gateway = route.get("gateway")

                destination_details = self._parse_destination(
                    destination
                )

                ip_version = (
                    4 if destination_details["address_family"] == "IPv4"
                    else 6
                )

                path_details = self._classify_gateway(
                    gateway,
                    ip_version
                )

                metric = route.get("metric")

                if (
                    metric is not None
                    and (
                        not isinstance(metric, int)
                        or isinstance(metric, bool)
                        or metric < 0
                    )
                ):
                    metric = None

                processed_routes.append({
                    "destination": {
                        "raw": destination,
                        **destination_details
                    },

                    "path": {
                        **path_details,
                        "interface": route.get("interface"),
                        "interface_index": route.get("interface_index")
                    },

                    "attributes": {
                        "metric": metric
                    },

                    "validation": {
                        "is_valid": True,
                        "warnings": warnings,
                        "errors": []
                    }
                })

            except (ValueError, TypeError, AttributeError) as error:

                processed_routes.append({
                    "raw": route,
                    "validation": {
                        "is_valid": False,
                        "warnings": warnings,
                        "errors": [str(error)]
                    }
                })

        return processed_routes
