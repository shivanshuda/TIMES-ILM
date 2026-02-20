
from client import MigrationClient
import config
import json

def main():
    # Initialize client (it will pick up token from config.py or env var)
    client = MigrationClient()
    
    print("--- 1. Search Section ---")
    try:
        search_results = client.search_section(
            search_terms="By Shivanshu Agrawal",
            host_id=config.DEFAULT_HOST_ID
        )
        print("Search Results:", json.dumps(search_results, indent=2))
    except Exception as e:
        print(f"Search Section failed: {e}")

    print("\n--- 2. Get Subsection ---")
    try:
        subsections = client.get_subsection(
            parent_id=2147477916,
            host_id=config.DEFAULT_HOST_ID
        )
        print("Subsections:", json.dumps(subsections, indent=2))
    except Exception as e:
        print(f"Get Subsection failed: {e}")

    # Example payload for Section Creation
    section_payload = {
        "type": "1-0",
        "entityType": "SECTION",
        "persistableLiteMetadataMap": {
             "15": { "metatype": 15, "value": "Test Meta title", "dataType": "STRING", "dbname": "Alttitle" },
             # ... other metadata ...
        },
        "parents": [{ "parentId": 2147478164, "hostId": 432 }],
        "name": "Politics (dummy)",
        "activiationStatus": "ACTIVE"
    }
    
    # print("\n--- 3. Create Section (Dry Run - Commented out) ---")
    # try:
    #     section_response = client.create_section(section_payload)
    #     print("Section Created:", json.dumps(section_response, indent=2))
    # except Exception as e:
    #     print(f"Create Section failed: {e}")

    print("\n--- Usage complete. Uncomment specific blocks to run actual creation/updates. ---")

if __name__ == "__main__":
    main()
