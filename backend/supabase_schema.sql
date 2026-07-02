CREATE TABLE leads (
    id uuid primary key default gen_random_uuid(),
    name text,
    phone text,
    email text,
    interest text,
    created_at timestamptz default now()
);

CREATE TABLE conversations (
    id uuid primary key default gen_random_uuid(),
    lead_email text,
    user_message text,
    agent_response text,
    timestamp timestamptz default now()
);

CREATE TABLE products (
    id uuid primary key default gen_random_uuid(),
    name text,
    description text,
    price text,
    features text
);
