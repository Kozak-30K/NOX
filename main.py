
from core.engine import NOXEngine
from controllers.windows.windows_controller import WindowsController
from storage.json_store import JSONStore

def main():

    print(f"""
    {"="*20}
    {" "*8}Network Observation eXplorer{" "*8}
    {"="*20}
    """)
    
    # Initialize core engine
    engine = NOXEngine()

    # Collect network observations
    snapshot = engine.collect_snapshot()


    
    # Display results
    print("\n========== NOX SNAPSHOT ==========")

    print("\n[+] Interfaces")
    for name, details in snapshot["interfaces"].items():
        print(f"\nInterface: {name}")
        print(f"Details: {details}")

    print("\n[+] Neighbours")
    for neighbour in snapshot["neighbors"]:
        print(neighbour)

    print("\n[+] Routes")
    for route in snapshot["routes"]:
            print(route)

    print("\n[+] Capabilities")
    for capability in snapshot["capabilities"]:
        print(f"- {capability}")

    

    #store data
    store = JSONStore()
    
    saved_file = store.save(snapshot)


    print(f"\n[+] Snapshot saved to: {saved_file}")
    
    print("\n[+] Timestamp:", snapshot["timestamp"])


if __name__ == "__main__":
    main()
