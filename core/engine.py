import sys
from datetime import datetime, timezone

class NOXEngine:

    def __init__(self):
        self.controller = self._select_controller()


    def _select_controller(self)->function:
        os_name = "win32" #sys.platform.lower()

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
            raise RuntimeError(f"Unsupported Operating System :{os_name}")

        
    def collect_snapshot(self):

        print("[*] NOX: Starting network observation...")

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
            "routes":routes
        }

        print("[+] Network observation completed.")

        return snapshot
