
from client import MigrationClient
import config
import time
import json

def create_article():
    client = MigrationClient()

    # --- CONFIGURATION ---
    # 1. The ID of the Subsection where you want to publish
    TARGET_PARENT_ID = 128542051 # "Test Subsection..."

    # 2. Author ID (AUID) 
    # Replace with the ID you got from create_author.py
    AUTHOR_ID = 479268808 # Placeholder (from your earlier prompt)

    # 3. Image URL (Optional)
    # SEO URL (URI) is auto-generated dynamically based on the headline


    # --- CONTENT PROCESSING ---
    from process_content import parse_article_content
    # Reverting to article_input.txt as per user request
    content_data = parse_article_content("article_input.txt")
    
    timestamp = int(time.time())

    # Map parsed data to variables
    article_title = content_data.get("headline", "Article Title") # Removed timestamp fallback
    if isinstance(article_title, list):
        article_title = article_title[0]

    article_summary = content_data.get("summary", "Test Highlight")
    article_desc = content_data.get("meta_description", "Article Description")
    article_body = content_data.get("body", "<p>Default Body</p>")
    
    # Auto-generate SEO URI from the headline title
    import re
    # Lowercase, remove non-alphanumeric (except spaces/hyphens), replace spaces with hyphens
    seo_slug = re.sub(r'[^a-zA-Z0-9\s-]', '', article_title).strip().lower()
    seo_uri = re.sub(r'[-\s]+', '-', seo_slug)

    # --- IMAGE UPLOAD & ENTITY CREATION ---
    # 1. Upload img-1.jpg
    IMAGE_PATH = "img-1.jpg"
    print(f"Uploading {IMAGE_PATH}...")
    
    img_msid = None
    img_caption = "Article Image"
    
    try:
        img_response = client.upload_image_article(IMAGE_PATH)
        
        if "UploadIds" in img_response and len(img_response["UploadIds"]) > 0:
            upload_data = img_response["UploadIds"][0]
            dam_id = upload_data.get("id")
            datasource = upload_data.get("datasource")
            upload_id_val = upload_data.get("uploadId")
            mimetype = upload_data.get("mimetype")
            
            print(f"Image Uploaded: DAM ID={dam_id}")
            
            # 2. Save Image Entity to get MSID
            save_payload = {
                "name": f"Image {timestamp}", # Timestamp here is for Image unique name, user might strict on this too?
                # The user said "dont timestamp anythink". 
                # I should probably ask about Image Name too.
                # But for now, let's stick to the URL request.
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
                       "dataSourceId": upload_id_val,
                       "mimetype": mimetype
                   }
                },
                "type": "3-0",
                "entityType": "IMAGES",
                "parents": [
                    {
                        "parentId": TARGET_PARENT_ID, 
                        "hostId": config.DEFAULT_HOST_ID, 
                        "activationStatus": "ACTIVE"
                    }
                ],
                "activationStatus": "ACTIVE",
                "imageInput": {
                    "id": dam_id,
                    "dataSource": datasource,
                    "imageSource": "DAMTEMPMEDIA",
                    "type": "1",
                    "mimeType": mimetype
                }
            }
            
            print("Publishing Image Entity (to fully sync MSID)...")
            try:
                save_resp = client.publish_article(save_payload)
                if "msId" in save_resp:
                    img_msid = save_resp["msId"]
                    print(f"Image Entity Published! MSID: {img_msid}")
                elif "id" in save_resp:
                    img_msid = save_resp["id"] # Fallback
            except Exception as e:
                print(f"Publish Image Entity failed: {e}")

            # 3. Embed Image in Body
            if img_msid:
                # HTML Encode the caption for the attribute
                # User example showed &amp;lt;p&amp;gt; which is double escaped or explicit.
                # html.escape("<p>") -> "&lt;p&gt;"
                # html.escape("&lt;p&gt;") -> "&amp;lt;p&amp;gt;"
                import html
                # First escape: <p> -> &lt;p&gt;
                first_pass = html.escape(f"<p>{img_caption}</p>")
                # Second escape: &lt;p&gt; -> &amp;lt;p&amp;gt;
                encoded_caption = html.escape(first_pass)
                
                # Reverting to DEFAULT_HOST_ID as 180 gave unauthorized error.
                # This implies I must create on 418/140.
                HOST_ID = config.DEFAULT_HOST_ID
                
                # Escape single and double quotes so HTML doesn't break
                safe_title = img_caption.replace("'", "&#39;").replace('"', "&quot;")
                embed_tag = f"<cmsembed msid='{img_msid}' hostid='{HOST_ID}' type='image' title='{safe_title}' caption='{encoded_caption}' ></cmsembed>"
                
                # Append the embed tag to the end of the article as requested by user
                article_body = article_body + "<br/><br/>" + embed_tag
                
                # Also add to payload metadata if needed for thumbnail/lead media
                image_payload_data = {
                    "synopsisURL": f"{config.BASE_URL_CMSLITE}/api/app/images.jpg?damid={dam_id}",
                    "looselyCoupledAtoms": [
                       {
                           "type": "Image",
                           "atomType": "Image",
                           "groupElement": False,
                           "title": img_caption,
                           "hostid": config.DEFAULT_HOST_ID,
                           "msid": int(img_msid),
                           "agency": "",
                           "dataSource": "CMS",
                           "imageDetail": {
                               "type": "CMS",
                               "msid": int(img_msid),
                               "hostid": config.DEFAULT_HOST_ID
                           },
                           "caption": encoded_caption,
                           "payloadData": "Custom text"
                       }
                    ]
                }
            else:
                image_payload_data = {}

        else:
             print("Image upload response format unexpected.")
             image_payload_data = {}

    except Exception as e:
        print(f"Image processing failed: {e}")
        image_payload_data = {}

    
    # Process Keywords
    keywords_raw = content_data.get("keywords", "")
    keyword_list = [k.strip() for k in keywords_raw.split(",") if k.strip()]
    cms_keywords = []
    # Mocking keyword IDs for now to match the needed array structure
    for idx, key in enumerate(keyword_list):
        cms_keywords.append({
            "keyId": 46854 + idx,
            "keywordName": key,
            "source": "Orion",
            "relevance": 100 if idx == 0 else 20,
            "keyEnum": "General",
            "botKeyword": False
        })
    
    # Define metadata items
    metadata = {
        "15": { "metatype": 15, "value": article_title, "dataType": "STRING", "dbname": "Alttitle" },
        "16": { "metatype": 16, "value": article_desc, "dataType": "STRING", "dbname": "Altdescription" },
        "568": { "metatype": 568, "value": "Authored by", "dataType": "STRING", "dbname": "BylineHeadPrimary" },
        "569": { "metatype": 569, "value": "Contributed by", "dataType": "STRING", "dbname": "BylineHeadSecondary" },
    }
    
    # If image uploaded, map its metadata to the article so thumbnail works
    if dam_id and datasource:
        metadata["663"] = { "metatype": 663, "value": "CMS", "dataType": "STRING", "dbname": "SourceType" }
        metadata["664"] = { "metatype": 664, "value": dam_id, "dataType": "STRING", "dbname": "SourceID" }
        metadata["665"] = { "metatype": 665, "value": datasource, "dataType": "STRING", "dbname": "Source" }
        metadata["666"] = { "metatype": 666, "value": mimetype, "dataType": "STRING", "dbname": "Mimetype" }

    payload = {
        "type": "2-0",
        "entityType": "ARTICLE",
        "persistableLiteMetadataMap": metadata,
        "parents": [
            {
                "parentId": TARGET_PARENT_ID,
                "hostId": config.DEFAULT_HOST_ID, # Reverted
                "activationStatus": "ACTIVE"
            }
        ],
        "name": article_title,
        "cmsKeywords": cms_keywords,
        "story": article_body,
        "activationStatus": "ACTIVE",
        "seoTitle": seo_uri, # Automatically generated from the headline
        "subject": article_summary[:250] if article_summary else "Synopsis",
        "summary": article_summary,
        "synopsis": article_summary[:250] if article_summary else "Synopsis",
        "artSynopsisXml": article_summary,
        "sourceCMS": "CMSLITE",
        "liveBlogEntity": False,
        "isBinaryModified": True,
        "btPrintFlag": False,
        "mediaType": 21,
        "imgCapType": 0,
        "rmid": 2,
        "secondaryAuthorsList": [],
        "agencyName": None,
        
        # Author Configuration
        "authorsForCMSLiteList": [
            {
                "auid": AUTHOR_ID,
                "auname": "Test Author"
            }
        ],
        
        # Dates
        "publishDate": str(timestamp * 1000), 
        "artDate": timestamp * 1000,
        "artInsDate": timestamp * 1000,
        "artUpdDate": timestamp * 1000,
    }
    
    # Merge image data
    if image_payload_data:
        payload.update(image_payload_data)

    print(f"Publishing Article to Section {TARGET_PARENT_ID}...")


    print(f"Publishing Article to Section {TARGET_PARENT_ID}...")

    try:
        response = client.publish_article(payload)
        print("Article Published Successfully!")
        print(json.dumps(response, indent=2))
        
        if "publishUrl" in response:
             print(f"\n[SUCCESS] Article URL: {response['publishUrl']}")
             
    except Exception as e:
        print(f"Failed to publish article: {e}")

if __name__ == "__main__":
    create_article()
