import sqlite3
import threading


def wrong(db):
    used, = db.execute("SELECT used FROM vouchers").fetchone()
    if used:
        return False
    db.execute("UPDATE vouchers SET used = 1")
    return True


def right(db):
    return db.execute("UPDATE vouchers SET used = 1 WHERE used = 0").rowcount == 1


def two_clicks(redeem):
    db = sqlite3.connect("shop.db", isolation_level=None)
    db.execute("DROP TABLE IF EXISTS vouchers")
    db.execute("CREATE TABLE vouchers (used INTEGER)")
    db.execute("INSERT INTO vouchers VALUES (0)")
    db.close()
    accepted, start = [], threading.Barrier(2)

    def click():
        db = sqlite3.connect("shop.db", isolation_level=None)
        start.wait()
        if redeem(db):
            accepted.append("yes")
        db.close()

    clicks = [threading.Thread(target=click) for _ in range(2)]
    for thread in clicks:
        thread.start()
    for thread in clicks:
        thread.join()
    return len(accepted)


for redeem in (wrong, right):
    twice = sum(two_clicks(redeem) == 2 for _ in range(200))
    print(f"{redeem.__name__}: redeemed twice in {twice} of 200 runs")
