import sys

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
sys.path.append('C:\\Users\\arifi\\coding-project\\mle-take-home-submission')
from services import repository

app = FastAPI()

@app.get("/", response_class=HTMLResponse)
async def company_list():
    companies = repository.get_all_companies_for_ui()


    companies_card_html = [f"<a href='/companys/{company.reg_no}'><li><div><div>{company.name} | {company.reg_no}</div><div>{company.industry or 'N/A'} . {company.location_state or 'N/A'}</div></div></li></a>" for company in companies]
    return f"""
    <html>
        <head>
            <title>Companies</title>
        </head>
        <body>
            <h1>OneCredit Portal</h1>
            <ul>
            {''.join(companies_card_html)}   
            </ul>
        </body>
    </html>
    """


@app.get("/companys/{reg_no}", response_class=HTMLResponse)
async def company_detail(reg_no: str):

    print(f"reg no = {reg_no}")
    company = repository.get_company_by_reg_no(reg_no)
    similar_companies = repository.get_similar_company(reg_no)

    similar_companies_card_html = [f"<a href='/companys/{company.reg_no}'><li><div><div>{company.name} | {company.reg_no}</div><div>{company.industry or 'N/A'} . {company.location_state or 'N/A'}</div></div></li></a>" for company in similar_companies]

    return f"""
    <html>
        <head>
            <title>Companies</title>
        </head>
        <body>
            <div>
                <h1>OneCredit Portal</h1>
                <a href="/"> back </a>
            </div>
            <div>
                <div>
                    {company.name} | {company.reg_no}
                </div>
                <div>
                    {company.industry or 'N/A'} . {company.location_state or 'N/A'}
                </div>
                <div>
                    {company.business_nature}
                </div>
            </div>

            <h3>Similar Companies</h3>
            <ul>
                {''.join(similar_companies_card_html)}   
            </ul>
        </body>
    </html>
    """
