CREATE SCHEMA raw;      -- exactly as received
CREATE SCHEMA staging;  -- cleaned and typed
CREATE SCHEMA core;     -- star schema
CREATE SCHEMA mart;     -- the weekly list and reports
CREATE SCHEMA audit;    -- what was loaded and when
