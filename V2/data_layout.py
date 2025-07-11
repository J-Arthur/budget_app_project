import sqlite3



# On start up check if database exists. If not create it. If it does pull main transaction list for home screen window. 
# Also pull the 'combination' list for category mapping.

def on_startup():
    conn = sqlite3.connect('main.db')
    c = conn.cursor()
    # Create table if it doesn't exist
    c.execute('''CREATE TABLE IF NOT EXISTS main (
                    id INTEGER PRIMARY KEY,
                    date TEXT,
                    amount REAL,
                    description TEXT,
                    balance REAL,
                    account INTEGER,
                    processed_description TEXT,
                    date_processed TEXT,
                    sub_category INTEGER,
                    last_edited TEXT,
                    owner INTEGER,
                    FOREIGN KEY (account) REFERENCES accounts(id),
                    FOREIGN KEY (owner) REFERENCES users(id),
                    FOREIGN KEY (sub_category) REFERENCES sub_category(id)
                    )''')
    # Create a table for users if it doesnt exist
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY,
                    name TEXT
                    date_created TEXT         
              )''')
    # Create a table for sub_category if it doesnt exist
    c.execute('''CREATE TABLE IF NOT EXISTS sub_category (
                    id INTEGER PRIMARY KEY,
                    name TEXT,
                    description TEXT,
                    date_created TEXT,
                    owner INTEGER,
                    category INTEGER,
                    FOREIGN KEY (owner) REFERENCES users(id),
                    FOREIGN KEY (category) REFERENCES category(id)
              )''')
    # Create a table for category if it doesnt exist
    c.execute('''CREATE TABLE IF NOT EXISTS category (
                    id INTEGER PRIMARY KEY,
                    name TEXT,
                    description TEXT,
                    date_created TEXT,
                    is_essential BOOLEAN,
                    sector INTEGER,
                    owner INTEGER,
                    FOREIGN KEY (sector) REFERENCES sector(id),
                    FOREIGN KEY (owner) REFERENCES users(id)
              )''')
    # Create a table for sector if it doesnt exist
    c.execute('''CREATE TABLE IF NOT EXISTS sector (
                    id INTEGER PRIMARY KEY,
                    name TEXT,
                    description TEXT,
                    date_created TEXT,
                    owner INTEGER,
                    is_income BOOLEAN,
                    FOREIGN KEY (owner) REFERENCES users(id)
              )''')
    c.execute('''CREATE TABLE IF NOT EXISTS accounts (
                        id INTEGER PRIMARY KEY,
                        name TEXT UNIQUE,
                        description TEXT,
                        date_created TEXT,
                        owner INTEGER,
                        FOREIGN KEY (owner) REFERENCES users(id)
                  )''')
    c.execute("""
            CREATE VIEW IF NOT EXISTS description_summary AS
            SELECT 
                  processed_description,
                  sub_category,
                  COUNT(*) AS occurrence_count
            FROM 
                  main
            GROUP BY 
                  processed_description, sub_category
            """)
    conn.commit()
    conn.close()
