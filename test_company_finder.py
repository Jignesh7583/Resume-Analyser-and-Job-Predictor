from modules.company_finder import search_companies

# Test the company finder
if __name__ == "__main__":
    print("Testing company finder...")
    companies = search_companies("Junior Data Analyst", location="", num_results=5)
    print(f"Found {len(companies)} companies:")
    for company in companies:
        print(f"- {company['company_name']}: {company['job_title']}")
