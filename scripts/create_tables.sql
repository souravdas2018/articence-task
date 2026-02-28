-- Create schema if it does not already exist
CREATE SCHEMA IF NOT EXISTS articence;

-- Create sales_orders table
CREATE TABLE IF NOT EXISTS articence.sales_orders (
    sales_id     SERIAL          PRIMARY KEY,
    sales_number INTEGER         NOT NULL,
    date         DATE            NOT NULL,
    productid    INTEGER         NOT NULL,
    customer_id  INTEGER         NOT NULL,
    sales_amount NUMERIC(10, 2)  NOT NULL,
    origin       TEXT
);
