
from client import MigrationClient
import json

def test_cms_upload():
    client = MigrationClient()
    print("Uploading img-1.jpg via upload_image_section...")
    try:
        # This API /api/upload/file might return a different structure
        resp = client.upload_image_section("img-1.jpg")
        print("Response:")
        print(json.dumps(resp, indent=2))
        
        # Check if we get an ID
        if "id" in resp:
            print(f"Got ID: {resp['id']}")
        if "msid" in resp:
             print(f"Got MSID: {resp['msid']}")
             
    except Exception as e:
        print(f"Upload failed: {e}")

if __name__ == "__main__":
    test_cms_upload()
