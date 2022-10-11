from pathlib import Path
import sqlite3
import memology.main as main


def init():
    Path("instance_data/").mkdir(exist_ok=True)
    Path("instance_data/packs").mkdir(exist_ok=True)
    Path("instance_data/memology.db").touch(exist_ok=True)
    con = sqlite3.connect("instance_data/memology.db")
    con.execute(
        "CREATE TABLE IF NOT EXISTS users(uuid, username, nickname, role, pwdhash)"
    )
    con.execute("CREATE TABLE IF NOT EXISTS packs(name, tags, author, desc)")
    con.commit()
    con.close()


if __name__ == "__main__":
    init()
    main.main()
