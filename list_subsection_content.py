
from client import MigrationClient
import json

def list_content():
    client = MigrationClient()
    PARENT_ID = 128542051
    HOST_ID = 140 # Default host from config is usually this or from client defaults
    
    print(f"Listing content of Section {PARENT_ID}...")
    try:
        # client.get_subsection
        resp = client.get_subsection(parent_id=PARENT_ID, host_id=HOST_ID, records_per_page=20)
        print("Content:")
        # The response usually has a list of items
        if "data" in resp:
            items = resp["data"]
            for item in items:
                print(f"ID: {item.get('id')} | Type: {item.get('entityType')} | Name: {item.get('name')}")
                if item.get('entityType') == 'IMAGE':
                    print("--- IMAGE FOUND ---")
                    print(json.dumps(item, indent=2))
        else:
            print(json.dumps(resp, indent=2))
            
    except Exception as e:
        print(f"List failed: {e}")

if __name__ == "__main__":
    list_content()
