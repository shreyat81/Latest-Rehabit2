import sqlite3
from pathlib import Path

def main():
    db_path = Path(__file__).resolve().parents[1] / 'instance' / 'rehabit.db'
    con = sqlite3.connect(str(db_path))
    cur = con.cursor()
    cur.execute("SELECT id, name, email FROM users WHERE role='patient' ORDER BY id")
    rows = cur.fetchall()
    for r in rows:
        print(f"{r[0]}\t{r[1]}\t{r[2]}")

if __name__ == '__main__':
    main()
