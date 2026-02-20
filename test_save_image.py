
from client import MigrationClient
import json
import time

def test_save_image():
    client = MigrationClient()
    
    # 1. Upload
    print("Uploading img-1.jpg...")
    img_resp = client.upload_image_article("img-1.jpg")
    if "UploadIds" not in img_resp or not img_resp["UploadIds"]:
        print("Upload failed")
        return

    upload_data = img_resp["UploadIds"][0]
    upload_id = upload_data["id"] # This is the DAM ID / Temp ID
    print(f"Uploaded ID: {upload_id}")
    
    # 2. Save Image
    # Payload for saveImage needs to be constructed. 
    # Usually strictly requires: name, parents, etc.
    # It seems to be an Entity creation of type IMAGE.
    
    # --- USER PROVIDED PAYLOAD STRUCTURE ---
    # {
    #    "name": "_aaa",
    #    "imageUrl": "https://denmark.timesinternet.in/cmslite/api/app/images.jpg?damid=6805f692dc8e4c77d5f45dfc",
    #    "originalContentInfo": {
    #        "damType": {
    #            "damid": "6805f692dc8e4c77d5f45dfc",
    #            "dataSource": "ENGLISH2",
    #            "dataSourceId": "0f3e5112f56e70b75895887c3ba5392f",
    #            "mimetype": "WEBP"
    #        },
    #        ...
    #    },
    #    "type": "3-0",
    #    "entityType": "IMAGES",
    #    ...
    # }

    dam_id = upload_data.get("id")
    datasource = upload_data.get("datasource")
    upload_id_val = upload_data.get("uploadId")
    mimetype = upload_data.get("mimetype")
    
    timestamp = int(time.time())
    
    save_payload = {
        "name": f"Test Image {timestamp}",
        # imageUrl seems optional or constructed, but let's try to mimic the structure if needed. 
        # Actually saveImage usually generates it. The user example showed it in input but let's see.
        
        "originalContentInfo": {
           "damType": {
               "damid": dam_id,
               "dataSource": datasource,
               "dataSourceId": upload_id_val,
               "mimetype": mimetype
           },
           "originalContentDam": {
               "damid": dam_id,
               "dataSource": datasource,
               "dataSourceId": upload_id_val, # Assuming same
               "mimetype": mimetype
           }
        },
        "type": "3-0",
        "entityType": "IMAGES", # User example says IMAGES (plural?)
        "parents": [
            {
                "parentId": 128542051, 
                "hostId": 140, # User used 180, I'll stick to config or 140
                "activationStatus": "ACTIVE"
            }
        ],
        "activationStatus": "ACTIVE",
         # imageInput block also in user example
        "imageInput": {
            "id": dam_id,
            "dataSource": datasource,
            "imageSource": "DAMTEMPMEDIA", # User example
            "type": "1",
            "mimeType": mimetype
        }
    }
    
    print("Saving Image via save_image_article API...")
    try:
        # client.save_image_article uses /api/workfolder/saveImage
        save_resp = client.save_image_article(save_payload) 
        print("Save Response:")
        print(json.dumps(save_resp, indent=2))
        
        if "msId" in save_resp: # User example output shows msId (camelCase)
             msid = save_resp["msId"]
             print(f"Image Entity Created! MSID: {msid}")
        elif "id" in save_resp:
             msid = save_resp["id"]
             print(f"Image Entity Created! ID: {msid}")

    except Exception as e:
        print(f"Save failed: {e}")


if __name__ == "__main__":
    test_save_image()
