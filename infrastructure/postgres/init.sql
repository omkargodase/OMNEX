CREATE ROLE omnex LOGIN PASSWORD 'omnex_dev';
CREATE ROLE omnex_migrator LOGIN PASSWORD 'omnex_migrator' CREATEDB;
GRANT CONNECT ON DATABASE omnex TO omnex;
GRANT CONNECT ON DATABASE omnex TO omnex_migrator;
ALTER DATABASE omnex OWNER TO omnex_migrator;
