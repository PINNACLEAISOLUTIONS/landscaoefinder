import requests
from bs4 import BeautifulSoup
import csv
import time
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
BASE_URL = "https://miami.craigslist.org/search"
CATEGORIES = {
    "Gigs": "ggg",
    "Jobs": "jjj"
}
KEYWORDS = ["landscaping", "lawn", "yard", "garden", "labor", "irrigation", "tree"]
MAX_PAGES = 3  # Scrape up to 3 pages per keyword/category

# Email Configuration
EMAIL_SENDER = os.environ.get("EMAIL_SENDER")
EMAIL_PASSWORD = os.environ.get("EMAIL_PASSWORD")
EMAIL_RECEIVER = "miamilovesgreenlandscaping@gmail.com"

# Filtering Logic
EXCLUDE_KEYWORDS = [
    "hiring", "openings", "$/hr", "driver", "benefits", "bonus", "career", 
    "employment", "salary", "wage", "full time", "part time", "urgent hire",
    "immediate hire", "join our team", "crew member", "technician needed",
    "laborer needed", "installer needed", "pay", "paid", "hourly"
]

INCLUDE_KEYWORDS = [
    "need", "looking for", "cleanup", "estimate", "quote", "service", 
    "help needed", "remove", "install", "repair", "maintenance", "cut", "trim"
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Referer": "https://www.google.com/"
}

def classify_gig(title):
    title_lower = title.lower()
    
    # Check for exclusion keywords (Job Offers)
    for word in EXCLUDE_KEYWORDS:
        if word in title_lower:
            return "Job Offer"
            
    # Check for inclusion keywords (Service Requests)
    for word in INCLUDE_KEYWORDS:
        if word in title_lower:
            return "Service Request"
            
    return "Unknown"

def send_email(service_requests):
    if not service_requests:
        print("No service requests to email.")
        return

    if not EMAIL_SENDER or not EMAIL_PASSWORD:
        print("[WARN] Email credentials not set. Skipping email.")
        return

    msg = MIMEMultipart()
    msg['From'] = EMAIL_SENDER
    msg['To'] = EMAIL_RECEIVER
    msg['Subject'] = f"New Landscaping Service Requests Found ({len(service_requests)})"

    body = "Here are the latest service requests found on Craigslist:\n\n"
    
    # Limit to top 50 in email body to avoid size limits, or just list them all if reasonable
    for req in service_requests[:50]:
        body += f"- {req['Title']} ({req['Location']})\n  Link: {req['Link']}\n\n"
    
    if len(service_requests) > 50:
        body += f"\n...and {len(service_requests) - 50} more. See attached CSV (if implemented) or run script locally."

    msg.attach(MIMEText(body, 'plain'))

    try:
        # Connect to Gmail's SMTP server
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(EMAIL_SENDER, EMAIL_PASSWORD)
        text = msg.as_string()
        server.sendmail(EMAIL_SENDER, EMAIL_RECEIVER, text)
        server.quit()
        print(f"Email sent successfully to {EMAIL_RECEIVER}")
    except Exception as e:
        print(f"[ERROR] Failed to send email: {e}")

def fetch_gigs():
    all_gigs = {} # Use dict to deduplicate by link

    for cat_name, cat_code in CATEGORIES.items():
        for keyword in KEYWORDS:
            print(f"--- Scraping {cat_name} for '{keyword}' ---")
            
            for page in range(MAX_PAGES):
                offset = page * 120
                url = f"{BASE_URL}/{cat_code}?query={keyword}&s={offset}"
                
                try:
                    print(f"Fetching page {page+1}...")
                    response = requests.get(url, headers=HEADERS)
                    response.raise_for_status()
                    
                    soup = BeautifulSoup(response.text, 'html.parser')
                    results = soup.find("ol", class_="cl-static-search-results")
                    
                    if not results:
                        print("No results container found (end of results?).")
                        break

                    items = results.find_all("li", class_="cl-static-search-result")
                    if not items:
                        print("No items found on this page.")
                        break
                        
                    print(f"Found {len(items)} items.")
                    
                    for item in items:
                        try:
                            # Link (Use as unique ID)
                            link_tag = item.find("a")
                            link = link_tag["href"] if link_tag else "N/A"
                            
                            if link in all_gigs:
                                continue # Skip duplicates

                            # Title
                            title_div = item.find("div", class_="title")
                            title = title_div.get_text(strip=True) if title_div else "N/A"
                            
                            # Location
                            loc_div = item.find("div", class_="location")
                            location = loc_div.get_text(strip=True) if loc_div else "N/A"
                            
                            # Classify
                            gig_type = classify_gig(title)
                            
                            gig = {
                                "Title": title,
                                "Location": location,
                                "Link": link,
                                "Source": "Craigslist",
                                "Category": cat_name,
                                "Keyword": keyword,
                                "Type": gig_type
                            }
                            all_gigs[link] = gig
                            
                        except Exception as e:
                            print(f"Error parsing item: {e}")
                    
                    # Be nice to the server
                    time.sleep(random.uniform(1, 3))
                    
                except Exception as e:
                    print(f"Error fetching {url}: {e}")
                    break

    # Save all gigs to gigs.csv
    if all_gigs:
        gigs_list = list(all_gigs.values())
        keys = gigs_list[0].keys()
        with open("gigs.csv", "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(gigs_list)
        print(f"\nSaved {len(gigs_list)} total gigs to gigs.csv")
        
        # Save only Service Requests to service_requests.csv
        service_requests = [g for g in gigs_list if g["Type"] == "Service Request"]
        if service_requests:
            with open("service_requests.csv", "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(service_requests)
            print(f"Saved {len(service_requests)} service requests to service_requests.csv")
            
            # Send Email
            send_email(service_requests)
            
        else:
            print("No service requests found.")
            
    else:
        print("\nNo gigs found.")

if __name__ == "__main__":
    fetch_gigs()
