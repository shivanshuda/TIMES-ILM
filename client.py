
import requests
import json
import os
import config

class MigrationClient:
    def __init__(self, auth_token=None):
        self.auth_token = auth_token or config.AUTH_TOKEN
        self.headers = {
            "auth-token": self.auth_token,
             "Content-Type": "application/json" # Default content type
        }

    def _get_headers(self, content_type="application/json"):
        headers = self.headers.copy()
        if content_type:
            headers["Content-Type"] = content_type
        else:
             # For multipart/form-data, requests lib handles content-type
             if "Content-Type" in headers:
                del headers["Content-Type"]
        return headers

    def get_subsection(self, parent_id, host_id, list_activation_status=None, start_index=0, records_per_page=500, parents_parent_id=0):
        """
        Get Subsection of Section/ Host
        URL: https://denmark.timesinternet.in//cmslite/api/listing/containers
        """
        url = f"{config.BASE_URL_CMSLITE}/api/listing/containers"
        payload = {
            "parentId": parent_id,
            "parentsParentId": parents_parent_id,
            "hostId": host_id,
            "startIndex": start_index,
            "recordsPerPage": records_per_page,
            "listActivationStatus": list_activation_status or [0, 1, 2, 3, 4, 5, 6, 7, 9]
        }
        response = requests.post(url, headers=self._get_headers(), json=payload)
        response.raise_for_status()
        return response.json()

    def search_section(self, search_terms, host_id, type_id=None, page_num=0, status=None, per_page=50, allow_multipublish=False, search_intent="autocomplete"):
        """
        Search Section
        URL: https://denmark.timesinternet.in//api/ext/search/denmarksearch
        """
        url = f"{config.BASE_URL_API}/ext/search/denmarksearch"
        payload = {
            "searchTerms": search_terms if isinstance(search_terms, list) else [search_terms],
            "hostid": host_id if isinstance(host_id, list) else [host_id],
            "typeid": type_id or [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28],
            "pageNum": page_num,
            "status": status or ["2", "0", "1"],
            "perPage": per_page,
            "allowMultipublish": allow_multipublish,
            "searchIntent": search_intent
        }
        response = requests.post(url, headers=self._get_headers(), json=payload)
        response.raise_for_status()
        return response.json()

    def search_byline(self, email):
        """
        Search Byline
        URL: https://denmark.timesinternet.in/admin//coral/author/get?email=...
        """
        url = f"{config.BASE_URL_ADMIN}/coral/author/get"
        params = {"email": email}
        response = requests.get(url, headers=self._get_headers(), params=params)
        response.raise_for_status()
        return response.json() # Assuming it returns JSON

    def upload_byline_image(self, file_path):
        """
        Upload Byline Image API
        URL: https://denmark.timesinternet.in/admin//coral/author/upload
        """
        url = f"{config.BASE_URL_ADMIN}/coral/author/upload"
        files = {'multiPartFile': open(file_path, 'rb')}
        # headers=self._get_headers(None) ensures Content-Type is not set to application/json
        response = requests.post(url, headers=self._get_headers(None), files=files) 
        response.raise_for_status()
        return response.text # Response seems to be a string path: "/coral/author/getTempImage?..."

    def create_byline(self, payload):
        """
        Byline Creation
        URL: https://denmark.timesinternet.in/admin//coral/author/create
        """
        url = f"{config.BASE_URL_ADMIN}/coral/author/create"
        response = requests.post(url, headers=self._get_headers(), json=payload)
        response.raise_for_status()
        return response.json()

    def upload_image_section(self, file_path, user_id=config.DEFAULT_USER_ID, type_media="Image"):
        """
        Section Creation: Image Upload
        URL: https://denmark.timesinternet.in/cmslite/api/upload/file
        """
        url = f"{config.BASE_URL_CMSLITE}/api/upload/file"
        files = {'file': open(file_path, 'rb')}
        data = {'userId': user_id, 'typeMedia': type_media}
        response = requests.post(url, headers=self._get_headers(None), files=files, data=data)
        response.raise_for_status()
        return response.json()

    def create_section(self, payload, client_content_id=None):
        """
        Section Creation API
        URL: https://denmark.timesinternet.in/cmslite/api/entity/create?clientContentId=...
        """
        url = f"{config.BASE_URL_CMSLITE}/api/entity/create"
        params = {}
        if client_content_id:
            params['clientContentId'] = client_content_id
        
        response = requests.post(url, headers=self._get_headers(), json=payload, params=params)
        response.raise_for_status()
        return response.json()


    def upload_image_article(self, file_path):
        """
        Article: Upload Image
        URL: https://denmark.timesinternet.in//api/ext/chronicle/apis/image/upload
        """
        url = f"{config.BASE_URL_API}/ext/chronicle/apis/image/upload"
        files = {'files': open(file_path, 'rb')}
        response = requests.post(url, headers=self._get_headers(None), files=files)
        response.raise_for_status()
        return response.json()

    def save_image_article(self, payload):
        """
        Article: Save Image
        URL: https://denmark.timesinternet.in/cmslite/api/workfolder/saveImage
        """
        url = f"{config.BASE_URL_CMSLITE}/api/workfolder/saveImage"
        response = requests.post(url, headers=self._get_headers(), json=payload)
        response.raise_for_status()
        return response.json()
    
    def publish_article(self, payload):
        """
        Publish Article
        URL:   https://denmark.timesinternet.in/cmslite/api/workfolder/publish
        """
        url = f"{config.BASE_URL_CMSLITE}/api/workfolder/publish"
        response = requests.post(url, headers=self._get_headers(), json=payload)
        response.raise_for_status()
        return response.json()

    def create_universal_container(self, payload):
        """
        Create Universal COntailer
        URL:  https://preproddenmark.timesinternet.in/cmslite/api/entity/create
        Note: User request URL for this one is 'preproddenmark', might be a different environment.
        For now using the base URL from config which might need adjustment or a separate config for this.
        If strict adherence to the provided URL is needed, we should override base url.
        """
        # The prompt specifically says "preproddenmark" for this one specific call.
        # I will use the provided URL domain for this method specificially to be safe.
        url = "https://preproddenmark.timesinternet.in/cmslite/api/entity/create"
        response = requests.post(url, headers=self._get_headers(), json=payload)
        response.raise_for_status()
        return response.json()
