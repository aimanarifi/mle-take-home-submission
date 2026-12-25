

--upsert
INSERT INTO 
	public.companies_info ( 
		reg_no,
		name,
		business_nature,
		industry,
		location_state,
		business_nature_embedding,
		name_embedding,
		last_updated
	)
VALUES (
		reg_no,
		name,
		business_nature,
		industry,
		location_state,
		business_nature_embedding,
		name_embedding,
		last_updated
)
ON CONFLICT (reg_no) 
DO UPDATE SET 
    name = EXCLUDED.name,
    business_nature = EXCLUDED.business_nature,
    industry = EXCLUDED.industry,
	location_state EXCLUDED.state,
	business_nature_embedding = EXCLUDE.business_nature_embedding,
	name_embedding = EXCLUDE.name_embedding,
	last_updated = now()
WHERE public.companies_info.last_updated < EXCLUDED.last_updated

--get company info for ui
    SELECT
        reg_no,
        name,
        business_nature,
        industry,
        location_state  
    FROM 
        public.companies_info
    WHERE
        reg_no = '%s'


--get similar company
		SELECT 
			business_nature_embedding as ref_business_nature_embedding,
			name_embedding as ref_name_embedding
		FROM
			public.companies_info as ref_company
		WHERE
			reg_no = 'SYN-000521';
			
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
			reg_no = 'SYN-000521'
	)
    WHERE
        other_companies.reg_no != 'SYN-000521'
    ORDER BY 
		same_industry DESC,
        business_nature_similarity DESC ,
		name_similarity DESC,
		same_state DESC
    LIMIT 10
