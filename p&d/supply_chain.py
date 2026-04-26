from database import get_connection

class SupplyChain:

    def produce(self, item, qty):
        if not item or qty <= 0:
            return False

        conn = get_connection()
        cur = conn.cursor()

        for _ in range(qty):
            cur.execute("INSERT INTO buffer (item) VALUES (?)", (item,))

        cur.execute("INSERT INTO logs (message) VALUES (?)",
                    (f"Produced {qty} {item} → Buffer",))

        conn.commit()
        conn.close()
        return True

    def move_to_warehouse(self, warehouse, item, qty):
        conn = get_connection()
        cur = conn.cursor()

        cur.execute("SELECT id FROM buffer WHERE item=? LIMIT ?", (item, qty))
        rows = cur.fetchall()

        if len(rows) < qty:
            cur.execute("INSERT INTO logs (message) VALUES (?)",
                        (f"Not enough {item} in buffer",))
            conn.commit()
            conn.close()
            return False

        ids = [r[0] for r in rows]

        for id_ in ids:
            cur.execute("DELETE FROM buffer WHERE id=?", (id_,))
            cur.execute("INSERT INTO warehouse (name,item) VALUES (?,?)",
                        (warehouse, item))

        cur.execute("INSERT INTO logs (message) VALUES (?)",
                    (f"Moved {qty} {item} → {warehouse}",))

        conn.commit()
        conn.close()
        return True

    def consume(self, branch, item, qty):
        warehouse = "W1" if branch == "B1" else "W2"

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
        SELECT id FROM warehouse
        WHERE name=? AND item=?
        LIMIT ?
        """, (warehouse, item, qty))

        rows = cur.fetchall()

        if len(rows) < qty:
            cur.execute("INSERT INTO logs (message) VALUES (?)",
                        (f"Not enough {item} in {warehouse}",))
            conn.commit()
            conn.close()
            return False

        ids = [r[0] for r in rows]

        for id_ in ids:
            cur.execute("DELETE FROM warehouse WHERE id=?", (id_,))

        cur.execute("INSERT INTO logs (message) VALUES (?)",
                    (f"{branch} consumed {qty} {item}",))

        conn.commit()
        conn.close()
        return True

    def get_status(self):
        conn = get_connection()
        cur = conn.cursor()

        def summarize(rows):
            d = {}
            for (item,) in rows:
                d[item] = d.get(item, 0) + 1
            return d

        # Buffer
        cur.execute("SELECT item FROM buffer")
        buffer = summarize(cur.fetchall())

        # Warehouses
        cur.execute("SELECT item FROM warehouse WHERE name='W1'")
        w1 = summarize(cur.fetchall())

        cur.execute("SELECT item FROM warehouse WHERE name='W2'")
        w2 = summarize(cur.fetchall())

        # Logs
        cur.execute("SELECT message FROM logs ORDER BY id DESC LIMIT 10")
        logs = [r[0] for r in cur.fetchall()]

        conn.close()

        return {
            "buffer": buffer,
            "warehouses": {
                "W1": w1,
                "W2": w2
            },
            "logs": logs
        }