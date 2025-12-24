import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import json
from datetime import datetime
import re
import time

# Disable SSL warnings
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class CompanyScraper:
    def __init__(self, base_url, max_pages=15):
        self.base_url = base_url
        self. max_pages = max_pages
        self.visited_pages = []
        self.errors = []
        self.company_data = {
            "identity": {},
            "business_summary": {},
            "evidence": {},
            "contact_location": {},
            "team_hiring": {},
            "metadata": {}
        }
        
        # Priority pages to visit
        self.priority_paths = [
            '/', '/about', '/about-us', '/company', '/who-we-are',
            '/products', '/services', '/solutions', '/offerings',
            '/contact', '/contact-us', '/get-in-touch',
            '/careers', '/jobs', '/join-us',
            '/industries', '/pricing', '/clients', '/case-studies'
        ]
        
    def scrape(self):
        """Main scraping function"""
        print(f"🔍 Starting scrape of:  {self.base_url}")
        start_time = datetime.now()
        
        try:
            # Get homepage first
            homepage_soup = self._fetch_page(self.base_url)
            if not homepage_soup:
                error_data = {
                    "error":  "Could not fetch homepage",
                    "url": self.base_url,
                    "errors": self.errors,
                    "metadata": {
                        "scraped_at": start_time.isoformat(),
                        "pages_visited": [],
                        "total_pages": 0,
                        "errors":  self.errors
                    }
                }
                print(f"❌ ERROR: Could not fetch homepage")
                if self.errors:
                    print(f"   Errors: {self.errors}")
                return error_data
            
            print(f"✅ Homepage fetched successfully")
            
            # Extract from homepage
            self._extract_identity(homepage_soup)
            self._extract_business_info(homepage_soup)
            self._extract_contact_info(homepage_soup)
            self._extract_social_links(homepage_soup)
            
            # Visit priority pages
            self._visit_priority_pages()
            
            # Add metadata
            self.company_data["metadata"] = {
                "scraped_at": start_time.isoformat(),
                "pages_visited": self.visited_pages,
                "total_pages": len(self. visited_pages),
                "errors": self.errors if self.errors else "None",
                "scrape_duration_seconds": (datetime.now() - start_time).seconds
            }
            
            print(f"✅ Scraping completed!  Visited {len(self.visited_pages)} pages")
            return self.company_data
            
        except Exception as e:
            print(f"❌ CRITICAL ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            return {
                "error": f"Critical error: {str(e)}",
                "url": self.base_url,
                "errors":  self.errors,
                "metadata": {
                    "scraped_at": start_time.isoformat(),
                    "pages_visited": self.visited_pages,
                    "total_pages": len(self.visited_pages),
                    "errors": self.errors
                }
            }
    
    def _fetch_page(self, url, timeout=10):
        """Fetch and parse a webpage"""
        try:  
            # Normalize URL
            if not url.startswith('http'):
                url = urljoin(self.base_url, url)
            
            # Skip if already visited or max pages reached
            if url in self.visited_pages or len(self.visited_pages) >= self.max_pages:
                return None
            
            print(f"  📄 Fetching: {url}")
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            
            response = requests. get(url, headers=headers, timeout=timeout, allow_redirects=True, verify=False)
            print(f"     Status: {response.status_code}")
            response.raise_for_status()
            
            self.visited_pages.append(url)
            return BeautifulSoup(response.content, 'lxml')
            
        except requests.exceptions. Timeout:
            self.errors.append(f"Timeout: {url}")
            print(f"     ⚠️  Timeout")
            return None
        except requests.exceptions.RequestException as e:
            self. errors.append(f"Error fetching {url}: {str(e)}")
            print(f"     ⚠️  Error:  {str(e)}")
            return None
    
    def _extract_identity(self, soup):
        """Extract company name and tagline"""
        # Company name - try multiple sources
        name = None
        
        # Try meta tags
        og_title = soup.find('meta', property='og:site_name')
        if og_title:
            name = og_title.get('content')
        
        # Try header/logo
        if not name:
            logo = soup.find('img', class_=re.compile('logo', re.I))
            if logo:
                name = logo.get('alt')
        
        # Try title tag
        if not name and soup.title:
            name = soup.title.string.split('|')[0].split('-')[0].strip()
        
        self.company_data["identity"]["company_name"] = name or "Not found"
        self.company_data["identity"]["website_url"] = self.base_url
        
        # Tagline
        tagline = None
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if meta_desc:  
            tagline = meta_desc.get('content', '').strip()[:200]
        
        self.company_data["identity"]["tagline"] = tagline or "Not found"
    
    def _extract_business_info(self, soup):
        """Extract what the company does"""
        # Get main content text
        main_content = soup. find('main') or soup.find('div', class_=re.compile('content|main', re.I)) or soup.body
        
        if main_content:
            # Get first few paragraphs
            paragraphs = main_content.find_all('p', limit=5)
            description = ' '.join([p.get_text().strip() for p in paragraphs if len(p.get_text().strip()) > 50])
            self.company_data["business_summary"]["what_they_do"] = description[: 500] if description else "Not found"
        else:
            self.company_data["business_summary"]["what_they_do"] = "Not found"
        
        self.company_data["business_summary"]["primary_offerings"] = []
        self.company_data["business_summary"]["target_segments"] = "Not found"
    
    def _extract_contact_info(self, soup):
        """Extract contact details"""
        text = soup.get_text()
        
        # Email regex
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        emails = list(set([e for e in emails if not any(x in e for x in ['example', 'domain', 'email', 'sentry'])]))
        
        # Phone regex (simple pattern)
        phones = re.findall(r'[\+\(]?[0-9][0-9 .\-\(\)]{8,}[0-9]', text)
        phones = list(set(phones[: 3]))  # Limit to 3
        
        self.company_data["contact_location"]["emails"] = emails[: 5] if emails else ["Not found"]
        self.company_data["contact_location"]["phones"] = phones if phones else ["Not found"]
        self.company_data["contact_location"]["address"] = "Not found"
        self.company_data["contact_location"]["contact_page_url"] = "Not found"
    
    def _extract_social_links(self, soup):
        """Extract social media links"""
        social_links = {}
        social_patterns = {
            'linkedin': r'linkedin\.com',
            'twitter': r'twitter\.com|x\.com',
            'facebook': r'facebook\.com',
            'instagram': r'instagram\. com',
            'youtube': r'youtube\.com'
        }
        
        links = soup.find_all('a', href=True)
        for link in links:
            href = link['href']
            for platform, pattern in social_patterns.items():
                if re.search(pattern, href, re.I):
                    social_links[platform] = href
        
        self.company_data["evidence"]["social_links"] = social_links if social_links else "Not found"
        self.company_data["evidence"]["key_pages_detected"] = []
        self.company_data["evidence"]["signals_found"] = []
    
    def _visit_priority_pages(self):
        """Visit priority pages to gather more data"""
        for path in self.priority_paths:
            if len(self.visited_pages) >= self.max_pages:
                break
            
            url = urljoin(self.base_url, path)
            soup = self._fetch_page(url)
            
            if soup:  
                # Detect page type
                page_type = self._detect_page_type(path, soup)
                if page_type:
                    self.company_data["evidence"]["key_pages_detected"].append({
                        "type": page_type,
                        "url": url
                    })
                
                # Extract specific info based on page type
                if 'contact' in path. lower():
                    self._extract_contact_info(soup)
                    self.company_data["contact_location"]["contact_page_url"] = url
                
                if 'career' in path. lower() or 'job' in path.lower():
                    self.company_data["team_hiring"]["careers_page_url"] = url
                    self._extract_job_info(soup)
            
            time.sleep(0.5)  # Be polite, don't hammer the server
    
    def _detect_page_type(self, path, soup):
        """Detect what type of page this is"""
        path_lower = path.lower()
        title = soup.title.string.lower() if soup.title and soup.title.string else ""
        
        if any(x in path_lower or x in title for x in ['about', 'company', 'who-we-are']):
            return "About"
        elif any(x in path_lower or x in title for x in ['product', 'service', 'solution', 'offering']):
            return "Products/Services"
        elif any(x in path_lower or x in title for x in ['contact', 'get-in-touch']):
            return "Contact"
        elif any(x in path_lower or x in title for x in ['career', 'job', 'join']):
            return "Careers"
        elif any(x in path_lower or x in title for x in ['pricing', 'plans']):
            return "Pricing"
        elif any(x in path_lower or x in title for x in ['industry', 'industries']):
            return "Industries"
        
        return None
    
    def _extract_job_info(self, soup):
        """Extract job openings info"""
        jobs = soup.find_all(string=re.compile(r'developer|engineer|analyst|manager|designer', re.I))
        roles = list(set([j.strip() for j in jobs[: 5]]))
        self.company_data["team_hiring"]["roles_mentioned"] = roles if roles else "Not found"
    
    def save_to_json(self, filename):
        """Save scraped data to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.company_data, f, indent=2, ensure_ascii=False)
        print(f"💾 Data saved to:  {filename}")


def scrape_company(url):
    """Main function to scrape a company website"""
    scraper = CompanyScraper(url)
    data = scraper.scrape()
    return data


# Example usage
if __name__ == "__main__":
    # Example 1 - Cipla Pharmaceuticals
    print("="*60)
    url1 = "https://www.cipla.com"
    scraper1 = CompanyScraper(url1)
    data1 = scraper1.scrape()
    scraper1.save_to_json("output_cipla.json")
    
    print("\n" + "="*60)
    
    # Example 2 - Unique Biotech (Probiotics company from Task 2)
    url2 = "https://www.uniquebiotech.com"
    scraper2 = CompanyScraper(url2)
    data2 = scraper2.scrape()
    scraper2.save_to_json("output_uniquebiotech.json")