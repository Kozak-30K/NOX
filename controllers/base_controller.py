from abc import ABC , abstractmethod

from models.device import Device


class BaseController(ABC):
    

    """ 
    Common interface for all NOX Operating-System Controllers
    """

    @abstractmethod
    def get_interfaces(self)-> dict:
        """ 
        return Available network interfaces and their properties
        """
        raise NotImplementedError

    @abstractmethod
    def get_neighbors(self) -> list[dict]:
        """
        Return entries from Operating System's Neighbour table
        """
        raise NotImplementedError

    
    @abstractmethod
    def get_routes(self) -> list[dict]:
        """
        Return routing table entries from the operating system.

        Each entry should contain destination, gateway,
        interface and route metric where available.
        """
        raise NotImplementedError
    
    @abstractmethod
    def get_dns(self) -> dict:
        """Return DNS server configuration and connection-specific suffixes."""
        raise NotImplementedError
    


    @abstractmethod
    def discover_devices( self,network: str,interface: str) -> list[Device]:
        """
        Perform active device discovery on a network.
        """
        raise NotImplementedError

    @abstractmethod
    def get_capabilities(self) -> set[str]:
        """
        Return currently available networking capabilities.
        """
        raise NotImplementedError

    