import sqlite3

DB_NAME = 'movieinfo.db'
# ========================================
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    query = ''' CREATE TABLE IF NOT EXISTS MOVIES (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        imdb_rate REAL CHECK(imdb_rate >= 0 AND imdb_rate <= 10)
    ) '''
    
    cursor.execute(query)
    conn.commit()
    conn.close()

# ========================================
def insert_record(title, imdb_rate):
    try:
        query = 'INSERT INTO MOVIES(title, imdb_rate) VALUES(?, ?)'
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(query, (title, imdb_rate))
        conn.commit()
        last_id = cursor.lastrowid
        conn.close()
        return f"Movie '{title}' added successfully with ID: {last_id}"
    except Exception as e:
        return f"ERROR: {str(e)}"

# ========================================
def select_all_records():
    query = 'SELECT * FROM MOVIES'
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    rows = cursor.execute(query).fetchall()
    conn.close()
    return rows

# ========================================
def select_record_by_id(record_id):
    query = 'SELECT * FROM MOVIES WHERE id = ?'
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    row = cursor.execute(query, (record_id,)).fetchone()
    conn.close()
    return row

# ========================================
def delete_record_by_id(record_id):
    query = 'DELETE FROM MOVIES WHERE id = ?'
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(query, (record_id,))
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0

# ========================================
def update_record(id, imdb_rate):
    query = 'UPDATE MOVIES SET imdb_rate=? WHERE id= ?'
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(query, (imdb_rate, id))
    conn.commit()
    affected = cursor.rowcount
    conn.close()
    return affected > 0