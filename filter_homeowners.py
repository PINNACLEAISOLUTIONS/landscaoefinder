import csv
import re

# Input and Output files
INPUT_FILE = "gigs.csv"
OUTPUT_FILE = "homeowner_leads.csv"

# Keywords that strongly suggest a commercial job listing or spam
NEGATIVE_KEYWORDS = [
    r"hiring", r"employment", r"career", r"benefits", r"salary", r"hourly", 
    r"full time", r"full-time", r"part time", r"part-time", r"urgent hire",
    r"immediate hire", r"join our team", r"crew member", r"technician",
    r"laborer", r"installer", r"pay", r"paid", r"license", r"experience",
    r"warehouse", r"driver", r"cdl", r"recruiter", r"staff", r"manager",
    r"foreman", r"supervisor", r"associate", r"sales", r"commission",
    r"clinical", r"study", r"research", r"survey", r"plasma", r"donor",
    r"marketing", r"ambassador", r"customer service", r"receptionist",
    r"admin", r"assistant", r"office", r"secretary", r"clerk",
    r"admin", r"assistant", r"office", r"secretary", r"clerk",
    r"gatekeeper", r"flagger", r"sign walker", r"flyer", r"distribution",
    r"cleaner working", r"cleaning company", r"subcontractor",
    r"\$\d+/hr", r"\$\d+ hr", r"needed for project", r"crews wanted",
    r"contractors wanted", r"mechanic", r"plumber", r"electrician",
    r"hvac", r"roofer", r"carpenter", r"painter", r"handyman wanted", # Often companies hiring subs
    r"helper needed", # ambiguous, but often jobs. 'help needed' is better.
    r"movers", r"moving", r"mover", r"lumper", r"operator", r"cnc",
    r"cleaning", r"cleaner", "housekeeper", "maid",
    r"start today", r"start now", r"start asap",
    r"pest control", r"irrigation tech",
    r"hha", r"cna", r"qualifier", r"printer", r"federal agent", r"role",
    r"camera", r"audio", r"lighting", r"turnover", r"crews", r"film",
    r"production", r"actor", r"model", r"talent",
    r"need work", r"seeking work", r"looking for work",
    r"companion", r"caregiver", r"support", r"female", r"male",
    r"techs", r"it support", r"computer", r"auction",
    r"cleanup needed", # Usually post-hurricane cleanup jobs/crews
]

# Keywords that suggested a homeowner request
POSITIVE_KEYWORDS = [
    r"my yard", r"my lawn", r"my house", r"my property", r"my garden",
    r"backyard", r"front yard", r"residential", "home owner", "homeowner",
    r"small job", r"one time", r"cleanup", r"clean up", r"mow", r"cut grass",
    r"trimming", r"weeding", r"hedge", r"bushes", r"leaves", 
    r"yard work", r"landscaping help", r"gardening help"
]

def score_lead(title):
    title_lower = title.lower()
    score = 0
    
    # Check negatives first - if any strong negative match, discard immediately
    for pattern in NEGATIVE_KEYWORDS:
        if re.search(pattern, title_lower):
            return -100 # Strong reject
            
    # Check positives
    for pattern in POSITIVE_KEYWORDS:
        if re.search(pattern, title_lower):
            score += 10
            
    # Neutral/Context checks
    if "help" in title_lower or "need" in title_lower:
        # "Need help" is good if not negated
        score += 5
        
    return score

def main():
    try:
        with open(INPUT_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            gigs = list(reader)
    except FileNotFoundError:
        print(f"Error: {INPUT_FILE} not found.")
        return

    leads = []
    rejected_count = 0
    
    print(f"Processing {len(gigs)} gigs from {INPUT_FILE}...")

    for gig in gigs:
        title = gig.get('Title', '')
        # Basic source filter - if we have category info
        if gig.get('Category') == 'Jobs':
            # Jobs category is almost 100% companies hiring
            rejected_count += 1
            continue
            
        score = score_lead(title)
        
        if score > 0:
            gig['Score'] = score
            leads.append(gig)
        else:
            rejected_count += 1
            # Optional: Print rejected ones to debug
            # print(f"Rejected: {title}")

    # Sort by score descending
    leads.sort(key=lambda x: x['Score'], reverse=True)

    # Save to output
    if leads:
        fieldnames = list(leads[0].keys())
        # Ensure Score is in fieldnames if not already (it shouldn't be in source)
        if 'Score' not in fieldnames:
            fieldnames.append('Score')
            
        with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(leads)
        
        print(f"Found {len(leads)} potential homeowner leads.")
        print(f"Rejects: {rejected_count}")
        print(f"Saved to {OUTPUT_FILE}")
        
        # Print top 10 for immediate verification
        print("\nTop 10 Leads:")
        for lead in leads[:10]:
            print(f"[{lead['Score']}] {lead['Title']} - {lead['Link']}")
    else:
        print("No leads found matching criteria.")

if __name__ == "__main__":
    main()
