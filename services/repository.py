import sys
sys.path.append('C:\\Users\\arifi\\coding-project\\mle-take-home-submission')
from database import db


class CompanyInfoForUI:
    
    def __init__(self):
        self.reg_no : str
        self.name : str
        self.business_nature :str
        self.industry : str
        self.location_state : str


def get_all_companies_for_ui() -> list[dict]:
    """Get all companies from the database."""
    db_client = db.DBClient()
    conn = db_client.connect()

    result = conn.execute("""
    SELECT
        reg_no,
        name,
        business_nature,
        industry,
        location_state
    FROM 
        public.companies_info""")
    
    companies = []
    for company in result.fetchall():
        new_company = CompanyInfoForUI()
        new_company.reg_no = company[0]
        new_company.name = company[1]
        new_company.business_nature = company[2]
        new_company.industry = company[3]
        new_company.location_state = company[4]
        companies.append(new_company)

    db_client.disconnect()
    return companies

def get_company_by_reg_no(reg_no: str) -> dict:
    """Get a company by registration number from the database."""
    db_client = db.DBClient()
    conn = db_client.connect()

    result = conn.execute("""
    SELECT
        reg_no,
        name,
        business_nature,
        industry,
        location_state  
    FROM 
        public.companies_info
    WHERE
        reg_no = %s

        """, (reg_no,))
    
    temp_company = result.fetchone()

    db_client.disconnect()

    if temp_company is None:
        return None

    company =  CompanyInfoForUI()
    company.reg_no = temp_company[0]
    company.name = temp_company[1]
    company.business_nature = temp_company[2]
    company.industry = temp_company[3]
    company.location_state = temp_company[4]

    return company


def get_similar_company(reg_no : str) -> list[dict]:
    """Get similar companies based on business nature and name embeddings."""

    db_client = db.DBClient()
    conn = db_client.connect()

    # Find similar companies based on cosine similarity of embeddings
    result = conn.execute("""
			
    SELECT
        reg_no,
        name,
        business_nature,
        industry,
        location_state,
        (1 - (other_companies.business_nature_embedding <=> ref_business_nature_embedding)) AS business_nature_similarity,
        (1 - (other_companies.name_embedding <=> ref_name_embedding)) AS name_similarity,
		case when industry = ref_industry then 1 else 0 end as same_industry,
		case when location_state = ref_location_state then 1 else 0 end as same_state
    FROM 
        public.companies_info as other_companies 
	CROSS JOIN LATERAL (
		SELECT 
			industry as ref_industry,
			business_nature_embedding as ref_business_nature_embedding,
			name_embedding as ref_name_embedding,
			location_state as ref_location_state
		FROM
			public.companies_info as ref_company
		WHERE
			reg_no = %s
	)
    WHERE
        other_companies.reg_no != %s
    ORDER BY 
		same_industry DESC,
        business_nature_similarity DESC ,
		name_similarity DESC,
		same_state DESC
    LIMIT 10
    """, (reg_no, reg_no))
    
    similar_companies = []

    for company in result.fetchall():
        new_company = CompanyInfoForUI()
        new_company.reg_no = company[0]
        new_company.name = company[1]
        new_company.business_nature = company[2]
        new_company.industry = company[3]
        new_company.location_state = company[4]
        similar_companies.append(new_company)

    
    return similar_companies