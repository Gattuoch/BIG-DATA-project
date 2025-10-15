-- ================================================
-- ORGANIZATIONS TABLE
-- ================================================
CREATE TABLE organizations (
    organization_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    website VARCHAR(255),
    country VARCHAR(100),
    description TEXT,
    founded INT,
    industry VARCHAR(150),
    number_of_employees INT
);

-- ================================================
-- PRODUCTS TABLE
-- ================================================
CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    brand VARCHAR(100),
    category VARCHAR(100),
    price DECIMAL(10, 2),
    currency VARCHAR(10),
    stock INT,
    ean VARCHAR(50) UNIQUE,
    color VARCHAR(50),
    size VARCHAR(50),
    availability BOOLEAN DEFAULT TRUE,
    internal_id VARCHAR(100) UNIQUE
);

-- ================================================
-- CUSTOMERS TABLE
-- ================================================
CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    company VARCHAR(255),
    city VARCHAR(100),
    country VARCHAR(100),
    phone1 VARCHAR(50),
    phone2 VARCHAR(50),
    email VARCHAR(255) UNIQUE,
    subscription_date DATE,
    website VARCHAR(255)
);
