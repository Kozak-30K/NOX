
class DNSCollector:

    def __init__(self, powershell_runner):
        self.run_powershell = powershell_runner

    @staticmethod
    def _as_list(data):
        """Normalize PowerShell output cardinality."""

        if data is None:
            return []

        if isinstance(data, list):
            return data

        if isinstance(data, (dict, str)):
            return [data]

        raise TypeError(
            f"Unexpected data type: {type(data).__name__}"
        )

    @classmethod
    def _as_records(cls, data):
        """Validate top-level collection records."""

        records = cls._as_list(data)

        for index, item in enumerate(records):
            if not isinstance(item, dict):
                raise TypeError(
                    f"Expected dictionary at record {index}, "
                    f"received {type(item).__name__}"
                )

        return records

    def get_dns_servers(self):

        command = """
        Get-DnsClientServerAddress |
        Select-Object InterfaceAlias, InterfaceIndex,
        AddressFamily, ServerAddresses |
        ConvertTo-Json -Depth 4
        """

        data = self._as_records(
            self.run_powershell(command)
        )

        servers = []

        for item in data:

            servers.append({
                "interface": item.get("InterfaceAlias"),
                "interface_index": item.get("InterfaceIndex"),
                "address_family": item.get("AddressFamily"),
                "servers": self._as_list(
                    item.get("ServerAddresses")
                )
            })

        return servers

    def get_dns_suffixes(self):

        command = """
        Get-DnsClient |
        Select-Object InterfaceAlias, InterfaceIndex,
        ConnectionSpecificSuffix |
        ConvertTo-Json -Depth 3
        """

        data = self._as_records(
            self.run_powershell(command)
        )

        suffixes = []

        for item in data:

            suffixes.append({
                "interface": item.get("InterfaceAlias"),
                "interface_index": item.get("InterfaceIndex"),
                "connection_specific_suffix": item.get(
                    "ConnectionSpecificSuffix"
                )
            })

        return suffixes

    def collect(self):

        return {
            "servers": self.get_dns_servers(),
            "suffixes": self.get_dns_suffixes()
        }
