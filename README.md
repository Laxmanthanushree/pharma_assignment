# Company Web Scraper
A simple Python scraper I built to extract company information from websites automatically. This was created as part of my assignment for the DeepThought CultureTech Pharma Intelligence Fellowship.

# About
Author: Laxman Gangapuram
Email: laxmanlucky185@gmail.com
Date: December 2025

# What does it do?
This scraper visits a company's website and pulls out useful business information like:

Company name and tagline
What the company does (business description)
Contact details (emails, phone numbers)
Social media links
Key pages on their site (About, Products, Careers, etc.)
Everything gets saved as a clean JSON file that's easy to work with.

## Setup
# What you need
Python 3.7 or newer
# A few Python libraries
Installation
First, install the required libraries:
pip install requests beautifulsoup4 lxml urllib3
That's it. You're ready to go.

# How to use it
Quick start
Just run this command and it'll scrape two example companies:

python company_scraper.py

This will create two files:

output_cipla.json (Cipla Pharmaceuticals data)
output_uniquebiotech.json (Unique Biotech Limited data)

Scraping a different company
Open company_scraper.py and scroll to the bottom. Change the URLs to whatever companies you want to scrape:

# Python
if __name__ == "__main__":  
    url1 = "https://www.yourcompany.com"
    scraper1 = CompanyScraper(url1)
    data1 = scraper1.scrape()
    scraper1.save_to_json("output_yourcompany.json")
Using it in your own code
Python
from company_scraper import CompanyScraper

# Create a scraper for any website
scraper = CompanyScraper("https://example.com")

# Get the data
data = scraper.scrape()

# Save it
scraper.save_to_json("output. json")

# Or just work with the data directly
print(data["identity"]["company_name"])
What the output looks like
The scraper creates a JSON file with all the information organized like this:

JSON
{
  "identity": {
    "company_name": "Company Name Here",
    "website_url": "https://...",
    "tagline": "Their tagline or description"
  },
  "business_summary": {
    "what_they_do": "Description of the company.. .",
    "primary_offerings": [],
    "target_segments": "Their target market"
  },
  "evidence":  {
    "key_pages_detected": [
      {"type": "About", "url": "https://..."},
      {"type": "Products", "url": "https://..."}
    ],
    "social_links": {
      "linkedin": "https://linkedin.com/.. .",
      "twitter": "https://twitter.com/..."
    }
  },
  "contact_location": {
    "emails": ["contact@company.com"],
    "phones": ["+1-555-0123"],
    "contact_page_url": "https://..."
  },
  "team_hiring": {
    "careers_page_url": "https://...",
    "roles_mentioned": ["Engineer", "Designer"]
  },
  "metadata": {
    "scraped_at": "2025-12-23T10:30:00",
    "pages_visited": ["https://...", "https://..."],
    "total_pages": 10,
    "errors": "None"
  }
}
Settings you can change
By default, the scraper visits up to 15 pages per website. You can change this:

Python
scraper = CompanyScraper("https://example.com", max_pages=20)
The scraper automatically waits 0.5 seconds between page requests to be polite to the website servers.

# Error handling
The scraper is designed to handle errors gracefully:

If a page times out, it logs the error and moves on
If a link is broken (404 error), it skips it and continues
If it can't find something, it writes "Not found" instead of making stuff up
All errors get logged in the metadata section so you can see what went wrong
Handles SSL certificate issues automatically
About 404 errors: When the scraper runs, you'll see some 404 errors in the terminal. This is completely normal. The scraper tries common page paths like /about, /company, /solutions, etc. Not all websites have all these pages, so some return 404 (page not found). The scraper logs these and continues extracting data from pages that do exist.

Example: When scraping Unique Biotech:

/about exists → data extracted
/products exists → data extracted
/company returns 404 → logged and skipped
/solutions returns 404 → logged and skipped
/careers exists → data extracted
This is production-quality error handling.

For example, if a website is blocking requests, you'll see:

JSON
{
  "metadata": {
    "errors": [
      "Error fetching https://example.com/page: 403 Forbidden"
    ]
  }
}
Limitations
A few things to know:

JavaScript-heavy websites might not work well (the scraper only reads HTML, not JavaScript)
Some websites block scrapers - they'll return errors or timeouts
Login-protected pages won't be accessible
Works best on standard business websites with normal HTML structure
Most pharmaceutical and biotech company websites work fine though.

Sample outputs included
I've included two example outputs so you can see what the scraper produces:

output_cipla.json - Cipla Pharmaceuticals (15 pages scraped successfully)
output_uniquebiotech.json - Unique Biotech Limited (8 pages scraped, some 404s handled)
Note: Unique Biotech is the same company I analyzed in Task 2, showing consistency across the assignment. The scraper successfully handled various scenarios including successful page fetches (Status 200) and gracefully managed non-existent pages (404 errors) by logging them in the metadata.

# How it works
The scraper follows this process:

Visits the company homepage first
Extracts basic info like company name and description
Looks for important pages (/about, /products, /contact, etc.)
Visits each page and pulls out relevant information
Handles errors gracefully (404s, timeouts, SSL issues)
Combines everything into one structured dataset
Saves it as JSON with error logs in metadata
It prioritizes certain pages:

Homepage
About/Company pages
Products/Services
Contact
Careers
Solutions/Industries
Technical details
Built with standard Python libraries:

requests - for fetching web pages
beautifulsoup4 - for parsing HTML
lxml - faster HTML parsing
urllib3 - for handling SSL warnings
re - for finding emails and phone numbers
json - for saving data
Things I might add later
If I expand this project, here are some ideas:

Support for JavaScript-rendered pages (using Selenium)
Better text extraction with machine learning
Database storage instead of JSON files
Scraping multiple companies in parallel
A simple web interface
Why I built this
This was created for Task 1 of the DeepThought CultureTech Pharma Intelligence Fellowship assignment. The goal was to build a reliable scraper that can extract structured business information from company websites.

# The assignment wanted to see:

Clean, structured output
Reliable operation across different sites
Good error handling
Clear, readable code
Honest results (no made-up data)
I tried to keep the code simple and well-organized while making sure it actually works on real websites.

Example companies that work well
These websites work well with the scraper:

Cipla (https://www.cipla.com) - Successfully scraped 15 pages
Unique Biotech (https://www.uniquebiotech.com) - Successfully scraped 8 pages
Lupin (https://www.lupin.com)
Sun Pharma (https://www.sunpharma.com)
Some websites like Biocon and Dr. Reddy's have stronger anti-scraping measures or complex JavaScript, so they might return limited data or block requests.

# Troubleshooting
"python is not recognized"
Python isn't installed or not in your PATH. Reinstall Python and check "Add to PATH" during installation.

"ModuleNotFoundError"
You forgot to install the required libraries. Run:

pip install requests beautifulsoup4 lxml urllib3
Scraper times out
Some websites block automated scrapers. Try a different website or the scraper will log the timeout and continue.

Seeing 404 errors in terminal
This is normal! The scraper tries common page paths. If a page doesn't exist, it logs the 404 and continues to other pages.

No data extracted
The website might be JavaScript-heavy or blocking scrapers. The scraper works best on standard HTML sites. Check the metadata section for error details.

Questions?
If something's not working or you have questions, feel free to reach out.

Email: laxmanlucky185@gmail.com