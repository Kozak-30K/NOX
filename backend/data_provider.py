# ============================================================
# 1. MAJOR SECTION: BACKEND DATA PROVIDER
# ============================================================

class DataProvider:

    # --------------------------------------------------------
    # 1.1 INITIALIZATION
    # --------------------------------------------------------

    def __init__(self, engine):

        self._engine = engine
        self._processed_output = {}


    def refresh(self):
        """Collect a new snapshot from the backend and return it."""

        self._processed_output = self._engine.run()["processed"]
        return self._processed_output


    # --------------------------------------------------------
    # 1.2 DATA ACCESS
    # --------------------------------------------------------

    def get_network_data(self):
        """Return the complete standardized network snapshot."""

        return self._processed_output


    def get_interfaces(self):
        return self._processed_output.get("interfaces", [])


    def get_neighbors(self):
        return self._processed_output.get("neighbors", {})


    def get_routes(self):
        return self._processed_output.get("routes", [])


    def get_dns(self):
        return self._processed_output.get("dns", {})