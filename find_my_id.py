
from client import MigrationClient
import config
import json
import requests

def find_my_author_id():
    client = MigrationClient()
    email = "shivanshu.agrawal@timesinternet.in"
    
    print(f"Searching for author with email: {email}")

    # Try 1: The 'get' endpoint with 'email' param
    url1 = f"{config.BASE_URL_ADMIN}//coral/author/get"
    try:
        print(f"Trying GET {url1}...")
        response = requests.get(url1, headers=client._get_headers(), params={"email": email})
        if response.status_code == 200:
            print("Found via GET!")
            print(json.dumps(response.json(), indent=2))
            return
        else:
            print(f"GET failed with {response.status_code}: {response.text}")
    except Exception as e:
        print(f"Error on GET: {e}")

    # Try 2: Maybe it needs to be a POST search?
    url2 = f"{config.BASE_URL_ADMIN}/coral/author/search" # Guessing endpoint
    try:
        print(f"\nTrying POST {url2} (Guess)...")
        response = requests.post(url2, headers=client._get_headers(), json={"email": email})
        if response.status_code == 200:
            print("Found via POST search!")
            print(json.dumps(response.json(), indent=2))
            return
    except:
        pass
        
    # Try 3: List all authors and filter (Fallback)
    # This might be heavy, so only fetching a few if possible
    url3 = f"{config.BASE_URL_ADMIN}/coral/author/list" # Guessing endpoint
    try:
         print(f"\nTrying LIST {url3} (Guess)...")
         response = requests.get(url3, headers=client._get_headers(), params={"page": 0, "size": 20})
         if response.status_code == 200:
             authors = response.json()
             # Logic to filter would go here
             print("List endpoint exists, response length:", len(str(authors)))
    except:
        pass

if __name__ == "__main__":
    find_my_author_id()
