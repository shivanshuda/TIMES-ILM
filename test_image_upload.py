
from client import MigrationClient
import json

def test_upload():
    client = MigrationClient()
    file_path = "img-1.jpg"
    print(f"Uploading {file_path}...")
    
    try:
        # Trying upload_image_article first as it seems relevant for articles
        response = client.upload_image_article(file_path)
        print("Upload Response:")
        print(json.dumps(response, indent=2))
    except Exception as e:
        print(f"Upload failed: {e}")

if __name__ == "__main__":
    test_upload()
