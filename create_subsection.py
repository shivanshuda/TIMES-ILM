
from client import MigrationClient
import json
import config
import time

def create_subsection():
    client = MigrationClient()

    # The ID of the PARENT section (e.g., "Testing-By-Shivanshu-Agrawal")
    # Replace this with the MSID you got from the search/creation output
    PARENT_SECTION_ID = 128540976 

    # Define the payload for the new subsection
    payload = {
        "type": "1-0",
        "entityType": "SECTION",
        "persistableLiteMetadataMap": {
            "15": {
                "metatype": 15,
                "value": "Subsection Meta Title",
                "dataType": "STRING",
                "dbname": "Alttitle"
            },
            "16": {
                "metatype": 16,
                "value": "Subsection Meta Description",
                "dataType": "STRING",
                "dbname": "Altdescription"
            }
        },
        "parents": [
            {
                "parentId": PARENT_SECTION_ID, # Putting it INSIDE the parent section
                "hostId": config.DEFAULT_HOST_ID 
            }
        ],
        "artDate": int(time.time() * 1000), 
        "activationStatus": "ACTIVE",
        "seodescriptionXML": "Subsection Description",
        "synopsis": "This is a subsection.",
        "name": "Test Subsection by Shivanshu-Agrawal }",
        "liveBlogEntity": False,
        "photodatalength": 0,
        "seoTitle": "subsection",
        "tabHeading": "Subsection"
    }

    print(f"Creating Subsection under Parent ID: {PARENT_SECTION_ID}...")

    try:
        response = client.create_section(payload)
        print("Subsection Created Successfully!")
        print(json.dumps(response, indent=2))
    except Exception as e:
        print(f"Failed to create subsection: {e}")

if __name__ == "__main__":
    create_subsection()
