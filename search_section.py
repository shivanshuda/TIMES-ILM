
from client import MigrationClient
import config
import json

def search_section():
    client = MigrationClient()
    
    # The name of the section you created
    search_term = "Testing-By-Shivanshu-Agrawal"
    
    print(f"Searching for section with name: '{search_term}'...")
    
    try:
        # Note: Depending on the API, search might take a few seconds to index new content.
        # But for 'autocomplete' intent it might be faster.
        results = client.search_section(
            search_terms=search_term,
            host_id=config.DEFAULT_HOST_ID,
            search_intent="autocomplete" 
        )
        print("\nSearch Results:")
        print(json.dumps(results, indent=2))
        
    except Exception as e:
        print(f"Search failed: {e}")

if __name__ == "__main__":
    search_section()
