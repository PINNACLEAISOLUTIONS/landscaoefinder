import requests
from bs4 import BeautifulSoup
import csv
import time
import random

# Target URL
URL = "https://www.expertise.com/fl/miami/property-management"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Referer": "https://www.google.com/"
}

def fetch_leads():
    try:
        print(f"Fetching {URL}...")
        response = requests.get(URL, headers=HEADERS)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        providers = soup.find_all("article", id=True)
        
        leads = []
        print(f"Found {len(providers)} providers.")
        
        for p in providers:
            try:
                # Name
                name_tag = p.find("h2")
                name = name_tag.get_text(strip=True) if name_tag else "N/A"
                # Clean up name if it contains "Expertise.com" (sometimes hidden text)
                
                # Phone
                phone_btn = p.find("button", attrs={"data-phone_untracked": True})
                phone = phone_btn["data-phone_untracked"] if phone_btn else "N/A"
                
                # Website
                website_tag = p.find("a", attrs={"data-track": "provider_website"})
                website = website_tag["href"] if website_tag else "N/A"
                
                # Address
                address_tag = p.find("address")
                address = address_tag.get_text(strip=True) if address_tag else "N/A"
                
                lead = {
                    "Company Name": name,
                    "Phone": phone,
                    "Website": website,
                    "Address": address,
                    "Source": "Expertise.com"
                }
                leads.append(lead)
                print(f"Extracted: {name}")
            except Exception as e:
                print(f"Error parsing provider: {e}")
                
        # Save to CSV
        if leads:
            keys = leads[0].keys()
            with open("leads.csv", "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(leads)
            print(f"Saved {len(leads)} leads to leads.csv")
        else:
            print("No leads found.")

    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == "__main__":
    fetch_leads()
