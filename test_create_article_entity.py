
from client import MigrationClient
import json
import time
import config

def test_create_article_entity():
    client = MigrationClient()
    TARGET_PARENT_ID = 128542051
    timestamp = int(time.time())
    
    # Try creating an ARTICLE via create_section (which hits /api/entity/create)
    payload = {
        "type": "2-0",
        "entityType": "ARTICLE",
        "persistableLiteMetadataMap": {
            "15": { "metatype": 15, "value": f"Entity Test {timestamp}", "dataType": "STRING", "dbname": "Alttitle" },
            "16": { "metatype": 16, "value": "Desc", "dataType": "STRING", "dbname": "Altdescription" },
        },
        "parents": [
            {
                "parentId": TARGET_PARENT_ID,
                "hostId": config.DEFAULT_HOST_ID,
                "activationStatus": "ACTIVE"
            }
        ],
        "name": f"Entity Test {timestamp}",
        "story": "<p>Content created via entity API</p>",
        "activationStatus": "ACTIVE",
        "seoTitle": f"entity-test-{timestamp}",
        "subject": "Synopsis",
        "summary": "Highlight",
        
        "authorsForCMSLiteList": [
            {
                "auid": 479268808, # Placeholder
                "auname": "Test Author"
            }
        ],
        "publishDate": str(timestamp * 1000), 
        "artDate": timestamp * 1000,
        "artInsDate": timestamp * 1000,
        "artUpdDate": timestamp * 1000,
    }
    
    print("Creating ARTICLE via /api/entity/create...")
    try:
        # Reusing create_section method as it posts to the right URL
        response = client.create_section(payload)
        print("Response:")
        print(json.dumps(response, indent=2))
        
        if "id" in response:
            print(f"Article Created via Entity API! ID: {response['id']}")
            
    except Exception as e:
        print(f"Creation failed: {e}")

if __name__ == "__main__":
    test_create_article_entity()
