

import json
import subprocess

from controllers.base_controller import BaseController
from controllers.windows.dns import DNSCollector

class WindowsController(BaseController):

    def _run_powershell_json(self, command):
        """Execute PowerShell command and return parsed JSON."""

        try:
            result = subprocess.run(
                [
                    "powershell.exe",
                    "-NoProfile",
                    "-NonInteractive",
                    "-Command",
                    f"$ErrorActionPreference = 'Stop'; {command}"
                ],
                capture_output=True,
                text=True,
                timeout=15,
                check=True
            )

        except FileNotFoundError as e:
            raise RuntimeError(
                "PowerShell was not found."
            ) from e

        except subprocess.TimeoutExpired as e:
            raise RuntimeError(
                "PowerShell execution timed out."
            ) from e

        except subprocess.CalledProcessError as e:
            error = (e.stderr or "").strip()

            raise RuntimeError(
                f"PowerShell command failed: {error or e}"
            ) from e

        except OSError as e:
            raise RuntimeError(
                f"Unable to execute PowerShell: {e}"
            ) from e

        if not result.stdout.strip():
            return None

        try:
            return json.loads(result.stdout)

        except json.JSONDecodeError as e:
            raise RuntimeError(
                "PowerShell returned invalid JSON."
            ) from e

    @staticmethod
    def _as_list(data):
        """Normalize PowerShell output into a list."""

        if data is None:
            return []

        if isinstance(data, list):
            return data

        if isinstance(data, (dict, str)):
            return [data]

        raise TypeError(
            f"Expected dict, list, str or None, "
            f"received {type(data).__name__}"
        )

    
    @classmethod
    def _as_records(cls, data):
        """Ensure collection output contains dictionary records."""

        records = cls._as_list(data)

        for index, item in enumerate(records):
            if not isinstance(item, dict):
                raise TypeError(
                f"Expected dictionary at record {index}, "
                f"received {type(item).__name__}"
            )

        return records


    def get_interfaces(self):

        command = """
    $adapters = Get-NetAdapter
    $ipInterfaces = Get-NetIPInterface

    Get-NetIPConfiguration |
    ForEach-Object {
        $config = $_

        $adapter = $adapters |
            Where-Object {
                $_.InterfaceIndex -eq $config.InterfaceIndex
            } |
            Select-Object -First 1

        $ipConfig = $ipInterfaces |
            Where-Object {
                $_.InterfaceIndex -eq $config.InterfaceIndex
            }

        $ipv4Interface = $ipConfig |
            Where-Object { $_.AddressFamily -eq 2 } |
            Select-Object -First 1

        $ipv6Interface = $ipConfig |
            Where-Object { $_.AddressFamily -eq 23 } |
            Select-Object -First 1

        [PSCustomObject]@{
            InterfaceAlias = $config.InterfaceAlias
            InterfaceDescription = $config.InterfaceDescription
            InterfaceIndex = $config.InterfaceIndex

            MacAddress = $adapter.MacAddress

            AdminStatus = $adapter.AdminStatus
            OperationalStatus = $adapter.Status
            MediaConnectionState = $adapter.MediaConnectionState

            LinkSpeed = $adapter.LinkSpeed
            FullDuplex = $adapter.FullDuplex
            MediaType = $adapter.MediaType
            PhysicalMediaType = $adapter.PhysicalMediaType

            IPv4Mtu = $ipv4Interface.NlMtu
            IPv6Mtu = $ipv6Interface.NlMtu

            IPv4 = @($config.IPv4Address | ForEach-Object {
                @{
                    Address = $_.IPAddress
                    PrefixLength = $_.PrefixLength
                }
            })

            IPv6 = @($config.IPv6Address | ForEach-Object {
                @{
                    Address = $_.IPAddress
                    PrefixLength = $_.PrefixLength
                }
            })

            IPv4Gateways = @(
                $config.IPv4DefaultGateway |
                ForEach-Object { $_.NextHop }
            )

            IPv6Gateways = @(
                $config.IPv6DefaultGateway |
                ForEach-Object { $_.NextHop }
            )
        }
    } | ConvertTo-Json -Depth 5
    """

        data = self._as_records(
        self._run_powershell_json(command))

        interfaces = {}

        for item in data:

            alias = item.get("InterfaceAlias")

            if not alias:
                continue

            interfaces[alias] = {
            "index": item.get("InterfaceIndex"),
            "mac_address": item.get("MacAddress"),
            "description": item.get("InterfaceDescription"),

            "admin_status": item.get("AdminStatus"),
            "operational_status": item.get("OperationalStatus"),
            "media_connection_state": item.get("MediaConnectionState"),

            "link": {
                "speed": item.get("LinkSpeed"),
                "full_duplex": item.get("FullDuplex"),
                "media_type": item.get("MediaType"),
                "physical_media_type": item.get("PhysicalMediaType"),
                "mtu": {
                    "ipv4": item.get("IPv4Mtu"),
                    "ipv6": item.get("IPv6Mtu")
                }
            },

            "ipv4": self._as_list(item.get("IPv4")),
            "ipv6": self._as_list(item.get("IPv6")),

            "ipv4_gateways": self._as_list(
                item.get("IPv4Gateways")
            ),

            "ipv6_gateways": self._as_list(
                item.get("IPv6Gateways")
            )
        }

        return interfaces



    def get_neighbors(self):

        command = """
        Get-NetNeighbor |
        Select-Object InterfaceAlias, IPAddress,
        LinkLayerAddress, State,
        @{Name='AddressFamily'; Expression={
            if ($_.IPAddress -match ':') {
                'IPv6'
            }
            else {
                'IPv4'
            }
        }} |
        ConvertTo-Json -Depth 4
        """

        data = self._as_records(
            self._run_powershell_json(command)
        )

        neighbors = []

        for item in data:

            neighbors.append({
                "interface": item.get("InterfaceAlias"),
                "ip_address": item.get("IPAddress"),
                "mac_address": item.get("LinkLayerAddress"),
                "state": item.get("State"),
                "address_family": item.get("AddressFamily")
            })

        return neighbors

    def get_routes(self):

        command = """
        Get-NetRoute |
        Select-Object DestinationPrefix, NextHop,
        InterfaceAlias, InterfaceIndex,
        RouteMetric, AddressFamily, Protocol |
        ConvertTo-Json -Depth 4
        """

        data = self._as_records(
            self._run_powershell_json(command)
        )

        routes = []

        for item in data:

            routes.append({
                "destination": item.get("DestinationPrefix"),
                "gateway": item.get("NextHop"),
                "interface": item.get("InterfaceAlias"),
                "interface_index": item.get("InterfaceIndex"),
                "metric": item.get("RouteMetric"),
                "address_family": item.get("AddressFamily"),
                "protocol": item.get("Protocol")
            })

        return routes

    def get_dns(self):
        
        collector = DNSCollector(self._run_powershell_json)

        return collector.collect()

    def discover_devices(self, network, interface):
        raise NotImplementedError(
            "Active discovery is not implemented yet."
        )

    def get_capabilities(self):
        return {
            "interface_enumeration",
            "neighbor_table",
            "routing_table",
            "dns_configuration"
        }


