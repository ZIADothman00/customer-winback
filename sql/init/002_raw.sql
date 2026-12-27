CREATE TABLE raw.sales (
    invoice TEXT, stock_code TEXT, description TEXT, quantity TEXT,
    invoice_date TEXT, unit_price TEXT, customer_id TEXT, country TEXT,
    source_file TEXT NOT NULL, loaded_at TIMESTAMPTZ NOT NULL DEFAULT now());

-- The pipeline's memory: a file listed here is never loaded again.
CREATE TABLE audit.loaded_files (
    file_name TEXT PRIMARY KEY, row_count INT NOT NULL,
    loaded_at TIMESTAMPTZ NOT NULL DEFAULT now());
