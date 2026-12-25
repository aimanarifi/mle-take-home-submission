-- Table: public.companies_info

-- DROP TABLE IF EXISTS public.companies_info;

CREATE TABLE IF NOT EXISTS public.companies_info
(
    id INT GENERATED ALWAYS AS IDENTITY,
    reg_no text COLLATE pg_catalog."default" NOT NULL,
    name text COLLATE pg_catalog."default" NOT NULL,
    business_nature text COLLATE pg_catalog."default",
    industry text COLLATE pg_catalog."default",
    location_state text COLLATE pg_catalog."default",
    business_nature_embedding vector(384),
    name_embedding vector(384),
    last_updated timestamp(6) with time zone NOT NULL,
    CONSTRAINT pk_reg_no PRIMARY KEY (reg_no)
)

TABLESPACE pg_default;

ALTER TABLE IF EXISTS public.companies_info
    OWNER to postgres;

ALTER TABLE IF EXISTS public.companies_info
    ALTER COLUMN id
    SET (pg_attver=27728320);

ALTER TABLE IF EXISTS public.companies_info
    ALTER COLUMN reg_no
    SET (pg_attver=27728320);

ALTER TABLE IF EXISTS public.companies_info
    ALTER COLUMN name
    SET (pg_attver=27728320);

ALTER TABLE IF EXISTS public.companies_info
    ALTER COLUMN business_nature
    SET (pg_attver=27728320);

ALTER TABLE IF EXISTS public.companies_info
    ALTER COLUMN industry
    SET (pg_attver=27728320);

ALTER TABLE IF EXISTS public.companies_info
    ALTER COLUMN location_state
    SET (pg_attver=27728320);

ALTER TABLE IF EXISTS public.companies_info
    ALTER COLUMN business_nature_embedding
    SET (pg_attver=27728320);

ALTER TABLE IF EXISTS public.companies_info
    ALTER COLUMN name_embedding
    SET (pg_attver=27728320);

ALTER TABLE IF EXISTS public.companies_info
    ALTER COLUMN last_updated
    SET (pg_attver=27728320);