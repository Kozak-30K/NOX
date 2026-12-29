
import sys
from datetime import datetime, timezone

from processor.interface_processor import InterfaceProcessor
from processor.neighbor_processor import NeighborProcessor
from processor.route_processor import RouteProcessor
from processor.DNSProcessor import DNSProcessor


# ============================================================
# 1. MAJOR SECTION: NOX ENGINE
# ============================================================

class NOXEngine:

    # --------------------------------------------------------
    # 1.1 INITIALIZATION AND CONTROLLER SELECTION
    # --------------------------------------------------------

    def __init__(self):

        self.controller = self._select_controller()

        # Initialize processors.
        self.interface_processor = InterfaceProcessor()
        self.neighbor_processor = NeighborProcessor()
        self.route_processor = RouteProcessor()
        self.dns_processor = DNSProcessor()


    def _select_controller(self):

        os_name = "win32"

        if os_name == "win32":
            from controllers.windows.windows_controller import WindowsController
            return WindowsController()

        elif os_name == "linux":
            from controllers.linux.linux_controller import LinuxController
            return LinuxController()

        elif os_name == "darwin":
            from controllers.macos.macos_controller import MacosController
            return MacosController()

        else:
            raise RuntimeError(
                f"Unsupported Operating System: {os_name}"
            )


    # --------------------------------------------------------
    # 1.2 RAW DATA COLLECTION
    # --------------------------------------------------------

    def collect_snapshot(self):

        print("[*] Collecting raw network information...")

        interfaces = self.controller.get_interfaces()
        neighbors = self.controller.get_neighbors()
        capabilities = self.controller.get_capabilities()
        routes = self.controller.get_routes()
        dns = self.controller.get_dns()

        snapshot = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "interfaces": interfaces,
            "neighbors": neighbors,
            "capabilities": sorted(capabilities),
            "dns": dns,
            "routes": routes
        }

        print("[+] Raw collection completed.")

        return snapshot


    # --------------------------------------------------------
    # 1.3 DATA STANDARDIZATION
    # --------------------------------------------------------

    def process_snapshot(self, snapshot):

        print("[*] Standardizing network information...")

        processed = {
            "timestamp": snapshot.get("timestamp"),

            "interfaces": self.interface_processor.process(snapshot),

            "neighbors": self.neighbor_processor.process(snapshot),

            "routes": self.route_processor.process(snapshot),

            "dns": self.dns_processor.process(snapshot)
        }

        print("[+] Standardization completed.")

        return processed


    # --------------------------------------------------------
    # 1.4 MAIN ENGINE EXECUTION
    # --------------------------------------------------------

    def run(self):

        print("[*] NOX: Starting network observation...")

        raw_snapshot = self.collect_snapshot()

        processed_snapshot = self.process_snapshot(raw_snapshot)

        print("[+] NOX execution completed.")

        return {
            "raw": raw_snapshot,
            "processed": processed_snapshot
        }
