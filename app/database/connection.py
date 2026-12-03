import psycopg

def get_connection():
    connection = psycopg.connect(
        host = "localhost",
        port = 5432,
        dbname = "nexaops_db",
        user = "postgres",
        password = "9381145629"
    )

    return connection