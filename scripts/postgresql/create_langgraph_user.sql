-- Create the admin user (skip if already exists)
DO $$
DECLARE
    random_password TEXT;
    user_exists BOOLEAN;
BEGIN
    -- Check if user already exists
    SELECT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '{{project_name}}_agent_user') INTO user_exists;

    -- Generate a random password using md5 hash of random values
    -- This creates a 32-character hexadecimal password
    random_password := md5(random()::text || clock_timestamp()::text || random()::text);

    IF NOT user_exists THEN
        -- Create user with random password
        EXECUTE format('CREATE USER {{project_name}}_agent_user WITH PASSWORD %L', random_password);
        RAISE NOTICE '=================================================================';
        RAISE NOTICE 'NEW USER CREATED!';
        RAISE NOTICE 'Username: {{project_name}}_agent_user';
        RAISE NOTICE 'Password: %', random_password;
        RAISE NOTICE '';
        RAISE NOTICE 'Connection String:';
        RAISE NOTICE 'postgresql://{{project_name}}_agent_user:%@{{database_host}}:5432/{{database_name}}?sslmode=require', random_password;
        RAISE NOTICE '=================================================================';
        RAISE NOTICE 'IMPORTANT: Save this password securely - it will not be shown again!';
        RAISE NOTICE '=================================================================';
    ELSE
        RAISE NOTICE 'User "{{project_name}}_agent_user" already exists - keeping existing password';
    END IF;
END $$;

-- Create user role (skip if already exists)
DO $$
BEGIN
    IF NOT EXISTS (SELECT FROM pg_catalog.pg_roles WHERE rolname = '{{project_name}}_agent_db_user') THEN
        CREATE ROLE {{project_name}}_agent_db_user;
    END IF;
END $$;

-- Grant database-level privileges
GRANT CREATE ON DATABASE "{{database_name}}" TO {{project_name}}_agent_db_user;
GRANT CONNECT ON DATABASE "{{database_name}}" TO {{project_name}}_agent_db_user;

-- Grant schema-level privileges (this is the key missing piece)
GRANT CREATE ON SCHEMA public TO {{project_name}}_agent_db_user;
GRANT USAGE ON SCHEMA public TO {{project_name}}_agent_db_user;

-- Grant privileges on existing tables and sequences
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO {{project_name}}_agent_db_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO {{project_name}}_agent_db_user;

-- Grant privileges on future tables and sequences (important for new objects)
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON TABLES TO {{project_name}}_agent_db_user;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL PRIVILEGES ON SEQUENCES TO {{project_name}}_agent_db_user;

-- Add user to role
GRANT {{project_name}}_agent_db_user TO {{project_name}}_agent_user;
