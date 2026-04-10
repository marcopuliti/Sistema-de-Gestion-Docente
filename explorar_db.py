"""Ejecutar: python explorar_db.py"""
import psycopg2

conn = psycopg2.connect(
    "postgresql://sacademicafmn:I2Ix5VDIO9PVj8bqEQiw3rblORruJ8ES"
    "@dpg-d77e33k50q8c738uheag-a.oregon-postgres.render.com/horarios_db_ts8y",
    sslmode='require'
)
cur = conn.cursor()

# Tablas
cur.execute("""
    SELECT table_name FROM information_schema.tables
    WHERE table_schema='public' ORDER BY table_name
""")
tablas = [r[0] for r in cur.fetchall()]
print("TABLAS:", tablas)

# Columnas y primeras filas de cada tabla
for tabla in tablas:
    cur.execute(f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name='{tabla}' ORDER BY ordinal_position")
    cols = cur.fetchall()
    print(f"\n=== {tabla} ===")
    print("Columnas:", [(c[0], c[1]) for c in cols])
    cur.execute(f'SELECT * FROM "{tabla}" LIMIT 5')
    rows = cur.fetchall()
    for r in rows:
        print(" ", r)

conn.close()
