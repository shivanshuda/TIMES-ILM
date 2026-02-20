from client import MigrationClient
import config
import time
import json
import re
import html


def create_article():
    client = MigrationClient()

    # --- CONFIGURATION ---
    TARGET_PARENT_ID = 128542051
    AUTHOR_ID = 479268808
    IMAGE_PATH = "img-1.jpg"
    IMG_CAPTION = "Article Image"
    # ---------------------

    from process_content import parse_article_content
    content_data = parse_article_content("article_input.txt")

    timestamp = int(time.time())

    # ---------------- CONTENT ----------------
    article_title = content_data.get("headline", "Article Title")
    if isinstance(article_title, list):
        article_title = article_title[0]

    article_summary = content_data.get("summary", "Article Summary")
    article_desc = content_data.get("meta_description", "Article Description")
    article_body = content_data.get("body", "<p>Default Body</p>")

    # ----------- SAFE SEO SLUG -------------
    seo_slug = re.sub(r'[^a-zA-Z0-9\s-]', '', article_title).strip().lower()
    seo_uri = re.sub(r'[-\s]+', '-', seo_slug)

    if not seo_uri:
        seo_uri = f"article-{timestamp}"

    # ----------- IMAGE VARIABLES INIT -------------
    dam_id = None
    datasource = None
    mimetype = None
    img_msid = None
    image_payload_data = {}

    # ----------- IMAGE UPLOAD PROCESS -------------
    try:
        print(f"Uploading {IMAGE_PATH}...")
        img_response = client.upload_image_article(IMAGE_PATH)

        if "UploadIds" in img_response and img_response["UploadIds"]:
            upload_data = img_response["UploadIds"][0]
            dam_id = upload_data.get("id")
            datasource = upload_data.get("datasource")
            mimetype = upload_data.get("mimetype")
            upload_id_val = upload_data.get("uploadId")

            print(f"Image Uploaded: DAM ID={dam_id}")

            save_payload = {
                "name": IMG_CAPTION,
                "originalContentInfo": {
                    "damType": {
                        "damid": dam_id,
                        "dataSource": datasource,
                        "dataSourceId": upload_id_val,
                        "mimetype": mimetype
                    }
                },
                "type": "3-0",
                "entityType": "IMAGES",
                "parents": [{
                    "parentId": TARGET_PARENT_ID,
                    "hostId": config.DEFAULT_HOST_ID,
                    "activationStatus": "ACTIVE"
                }],
                "activationStatus": "ACTIVE",
                "imageInput": {
                    "id": dam_id,
                    "dataSource": datasource,
                    "imageSource": "DAMTEMPMEDIA",
                    "type": "1",
                    "mimeType": mimetype
                }
            }

            print("Publishing Image Entity...")
            save_resp = client.publish_article(save_payload)

            img_msid = save_resp.get("msId") or save_resp.get("id")

            if img_msid:
                print(f"Image Entity Published! MSID: {img_msid}")

                encoded_caption = html.escape(f"<p>{IMG_CAPTION}</p>")
                safe_title = IMG_CAPTION.replace("'", "&#39;").replace('"', "&quot;")

                embed_tag = (
                    f"<cmsembed msid='{img_msid}' "
                    f"hostid='{config.DEFAULT_HOST_ID}' "
                    f"type='image' "
                    f"title='{safe_title}' "
                    f"caption='{encoded_caption}'></cmsembed>"
                )

                article_body += "<br/><br/>" + embed_tag

                image_payload_data = {
                    "synopsisURL": f"{config.BASE_URL_CMSLITE}/api/app/images.jpg?damid={dam_id}",
                    "looselyCoupledAtoms": [{
                        "type": "Image",
                        "atomType": "Image",
                        "groupElement": False,
                        "title": IMG_CAPTION,
                        "hostid": config.DEFAULT_HOST_ID,
                        "msid": int(img_msid),
                        "dataSource": "CMS",
                        "imageDetail": {
                            "type": "CMS",
                            "msid": int(img_msid),
                            "hostid": config.DEFAULT_HOST_ID
                        },
                        "caption": encoded_caption
                    }]
                }

    except Exception as e:
        print(f"Image processing failed: {e}")

    # ----------- KEYWORDS -------------
    keywords_raw = content_data.get("keywords", "")
    keyword_list = [k.strip() for k in keywords_raw.split(",") if k.strip()]

    cms_keywords = []
    for idx, key in enumerate(keyword_list):
        cms_keywords.append({
            "keyId": 46854 + idx,
            "keywordName": key,
            "source": "Orion",
            "relevance": 100 if idx == 0 else 20,
            "keyEnum": "General",
            "botKeyword": False
        })

    # ----------- METADATA -------------
    metadata = {
        "15": {"metatype": 15, "value": article_title, "dataType": "STRING", "dbname": "Alttitle"},
        "16": {"metatype": 16, "value": article_desc, "dataType": "STRING", "dbname": "Altdescription"},
        "568": {"metatype": 568, "value": "Authored by", "dataType": "STRING", "dbname": "BylineHeadPrimary"},
        "569": {"metatype": 569, "value": "Contributed by", "dataType": "STRING", "dbname": "BylineHeadSecondary"}
    }

    if dam_id and datasource and mimetype:
        metadata.update({
            "663": {"metatype": 663, "value": "CMS", "dataType": "STRING", "dbname": "SourceType"},
            "664": {"metatype": 664, "value": dam_id, "dataType": "STRING", "dbname": "SourceID"},
            "665": {"metatype": 665, "value": datasource, "dataType": "STRING", "dbname": "Source"},
            "666": {"metatype": 666, "value": mimetype, "dataType": "STRING", "dbname": "Mimetype"}
        })

    # ----------- FINAL PAYLOAD -------------
    payload = {
        "type": "2-0",
        "entityType": "ARTICLE",
        "persistableLiteMetadataMap": metadata,
        "parents": [{
            "parentId": TARGET_PARENT_ID,
            "hostId": config.DEFAULT_HOST_ID,
            "activationStatus": "ACTIVE"
        }],
        "name": article_title,
        "cmsKeywords": cms_keywords,
        "story": article_body,
        "activationStatus": "ACTIVE",
        "seoTitle": seo_uri,
        "subject": article_summary[:250],
        "summary": article_summary,
        "synopsis": article_summary[:250],
        "artSynopsisXml": article_summary,
        "sourceCMS": "CMSLITE",
        "mediaType": 21,
        "authorsForCMSLiteList": [{
            "auid": AUTHOR_ID,
            "auname": "Test Author"
        }],
        "publishDate": str(timestamp * 1000),
        "artDate": timestamp * 1000,
        "artInsDate": timestamp * 1000,
        "artUpdDate": timestamp * 1000
    }

    payload.update(image_payload_data)

    # ----------- PUBLISH -------------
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
