
from client import MigrationClient
import json
import config
import time

def create_section():
    client = MigrationClient()

    # Define the payload for the new section
    payload = {
        "type": "1-0",
        "entityType": "SECTION",
        "persistableLiteMetadataMap": {
            "15": {
                "metatype": 15,
                "value": "Test Meta title",
                "dataType": "STRING",
                "dbname": "Alttitle"
            },
            "16": {
                "metatype": 16,
                "value": "Test Meta description",
                "dataType": "STRING",
                "dbname": "Altdescription"
            }
        },
        "parents": [
            {
                "parentId": 2147478150, # Root Channel ID for Host 418
                "hostId": config.DEFAULT_HOST_ID 
            }
        ],
        "artDate": int(time.time() * 1000), 
        "activationStatus": "ACTIVE",
        "seodescriptionXML": "Politics (dummy)",
        "synopsis": "Stay informed about current events...",
        "name": "Testing-By-Shivanshu-Agrawal",
        "liveBlogEntity": False,
        "photodatalength": 0,
        "seoTitle": "politics",
        "tabHeading": "Section: Politics (dummy)"
    }

    try:
        response = client.create_section(payload)
        print("Section Created Successfully!")
        print(json.dumps(response, indent=2))
    except Exception as e:
        print(f"Failed to create section: {e}")

if __name__ == "__main__":
    create_section()
