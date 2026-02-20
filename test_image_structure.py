
from client import MigrationClient
import time
import json
import config

def test_image_attachment():
    client = MigrationClient()
    TARGET_PARENT_ID = 128542051 
    timestamp = int(time.time())
    
    # We already have an uploaded image ID from previous run: 60a85d436c59eab4ca3c7ecc0ff8377e
    # And URI: /apis/image/DAMImage?datasource=DEMO6&id=6996e4420c10c0225e89efa8...
    # Let's try to search for an existing article with an image to see its structure? 
    # Or just try a standard "leadMedia" structure.
    
    img_id = "60a85d436c59eab4ca3c7ecc0ff8377e"
    img_uri = "/apis/image/DAMImage?datasource=DEMO6&id=6996e4420c10c0225e89efa8&mimetype=WEBP&securitykey=2992654ae785c210778b384d5cb39ef5"

    payload = {
        "type": "2-0",
        "entityType": "ARTICLE",
        "persistableLiteMetadataMap": {
             "15": { "metatype": 15, "value": f"Image Test {timestamp}", "dataType": "STRING", "dbname": "Alttitle" },
        },
        "parents": [ { "parentId": TARGET_PARENT_ID, "hostId": config.DEFAULT_HOST_ID, "activationStatus": "ACTIVE" } ],
        "name": f"Image Test {timestamp}",
        "story": "<p>Testing image attachment.</p>",
        "activationStatus": "ACTIVE",
        "seoTitle": f"img-test-{timestamp}",
        
        # TRYING LEAD MEDIA STRUCTURE
        "leadMedia": {
            "image": {
                "id": img_id,
                "u": img_uri,
                "c": "Image Caption"
            }
        },
        # ALSO TRYING DIRECT FIELDS
        "imageId": img_id,
        "imageUrl": img_uri
    }
    
    print("Publishing with LeadMedia...")
    try:
        response = client.publish_article(payload)
        print(json.dumps(response, indent=2))
        if "publishUrl" in response:
            print(f"URL: {response['publishUrl']}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_image_attachment()
