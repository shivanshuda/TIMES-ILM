
from client import MigrationClient
import config
import json

def list_root_sections():
    client = MigrationClient()
    try:
        # parent_id=0 usually fetches root sections or buckets
        # The user's main.py example used 2147477916 as parent_id for "Get Subsection"
        # Let's try to fetch that one first to see if it works with Host 418
        
        print("Fetching subsections for Parent ID = 0 and Host ID = 418")
        subsections = client.get_subsection(
            parent_id=0,
            host_id=config.DEFAULT_HOST_ID
        )
        print(json.dumps(subsections, indent=2))
        
    except Exception as e:
        print(f"Error fetching subsections: {e}")

if __name__ == "__main__":
    list_root_sections()
