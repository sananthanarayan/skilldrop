CREATE TABLE analytics.dim_customer (
  customer_key      BIGINT       NOT NULL,  -- surrogate key
  crm_customer_id   VARCHAR(32)  NOT NULL,
  full_name         VARCHAR(200),
  date_of_birth     DATE,
  country_code      CHAR(2),
  segment           VARCHAR(20),            -- 'smb' | 'mid' | 'enterprise'
  lifetime_value    NUMERIC(12,2),          -- USD
  is_active         BOOLEAN      NOT NULL,
  valid_from        TIMESTAMP    NOT NULL,
  valid_to          TIMESTAMP,              -- NULL = current row (SCD2)
  PRIMARY KEY (customer_key)
);
