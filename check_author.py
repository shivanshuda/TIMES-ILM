
from client import MigrationClient
import config
import json

def check_author():
    client = MigrationClient()
    
    # Replace this with the email you want to check
    email_to_check = "shivanshu.agrawal@timesinternet.in" 
    
    print(f"Checking if author exists: {email_to_check}")
    
    try:
        response = client.search_byline(email_to_check)
        print(json.dumps(response, indent=2))
        
        # Check if the response contains author details
        # The structure depends on the API, usually it returns a list or an object
        if response:
             print("\n[INFO] Possible Author Found. Check the details above.")
        else:
             print("\n[INFO] No Author found with this email.")

    except Exception as e:
        print(f"Check failed: {e}")

if __name__ == "__main__":
    check_author()
