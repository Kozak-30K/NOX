
import json
import subprocess

from controllers.base_controller import BaseController


class WindowsController(BaseController):

    def _run_powershell_json(self, command): # Used to Run Powershell Commands to retain information

        try:    
            result = subprocess.run([              #Initializes Powershell with given Settings
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                f"$ErrorActionPreference = 'Stop'; {command}"
            ],capture_output=True,text=True,timeout=15)

        except FileNotFoundError as e:
            raise RuntimeError("Powershell was not found") from e #Raises Error for Missing Powershell executable

        except subprocess.TimeoutExpired as e:
            raise RuntimeError("Powershell execution timed out") from e #Command exceeded Execution time

        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"PowerShell command failed : {e.stderr}") from e #Powershell Returned a non-zero exit status

        except OSError as e:
            raise RuntimeError(f"Unable to execute Powershell : {e}") from e #Other Process execution errors

        if not result.stdout.strip():
            return None
        
        try:
            return json.loads(result.stdout)

        except json.JSONDecodeError as e:

            raise RuntimeError("PowerShell returned invalid JSON.") from e #Bad Parsing 
        
       

    @staticmethod
    def _as_list(data):

        if data is None:
            return []

        if isinstance(data, list):
            return data

        if isinstance(data, (dict, str)):
            return [data]

        raise TypeError(
        f"Expected dict, list, str or None, received {type(data).__name__}"
    )

  
    def get_interfaces(self):

        command = """
        Get-NetIPConfiguration |
    Select-Object InterfaceAlias, InterfaceDescription,

    @{Name='IPv4'; Expression={
    @($_.IPv4Address | ForEach-Object {
        @{
            Address = $_.IPAddress
            PrefixLength = $_.PrefixLength
        }
    })
}},

@{Name='IPv6'; Expression={
    @($_.IPv6Address | ForEach-Object {
        @{
            Address = $_.IPAddress
            PrefixLength = $_.PrefixLength
        }
    })
}},

@{Name='IPv4Gateways'; Expression={
    @($_.IPv4DefaultGateway | ForEach-Object {$_.NextHop})
}},

@{Name='IPv6Gateways'; Expression={
    @($_.IPv6DefaultGateway | ForEach-Object {$_.NextHop})
}} |
ConvertTo-Json -Depth 5

        """

        data = self._as_list(self._run_powershell_json(command))

        interfaces = {}

        for item in data:

            alias = item.get("InterfaceAlias")

            if not alias:
                continue

            interfaces[alias] = {
                "description": item.get("InterfaceDescription"),

                "ipv4": self._as_list(item.get("IPv4")),

                "ipv6": self._as_list(item.get("IPv6")),

                "ipv4_gateways": self._as_list(item.get("IPv4Gateways")),

                "ipv6_gateways": self._as_list(item.get("IPv6Gateways"))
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
        else {'IPv4'}}} |
         ConvertTo-Json -Depth 4
        """

        data = self._as_list(
            self._run_powershell_json(command))

        neighbors = []

        for item in data:

            neighbors.append({
            "interface": item.get("InterfaceAlias"),
            "ip": item.get("IPAddress"),
            "mac": item.get("LinkLayerAddress"),
            "state": item.get("State"),
            "address_family": item.get("AddressFamily")
        })

        return neighbors

    
    def get_routes(self):

        command = """
        Get-NetRoute |
        Select-Object DestinationPrefix, NextHop,
        InterfaceAlias, RouteMetric, AddressFamily, Protocol |
        ConvertTo-Json -Depth 4
        """

        data = self._as_list(
        self._run_powershell_json(command))

        routes = []

        for item in data:

            routes.append({
            "destination": item.get("DestinationPrefix"),
            "gateway": item.get("NextHop"),
            "interface": item.get("InterfaceAlias"),
            "metric": item.get("RouteMetric"),
            "address_family": item.get("AddressFamily"),
            "protocol": item.get("Protocol")})

        return routes



    def discover_devices(self, network, interface):
        raise NotImplementedError(
            "Active discovery is not implemented yet."
        )

    def get_capabilities(self):
        return {
            "interface_enumeration",
            "neighbor_table",
             "routing_table"
        }

