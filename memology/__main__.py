from pathlib import Path
import sqlite3
import uvicorn


def init():
    Path("instance_data/").mkdir(exist_ok=True)
    Path("instance_data/packs").mkdir(exist_ok=True)
    Path("instance_data/memology.db").touch(exist_ok=True)
    con = sqlite3.connect("instance_data/memology.db")
    con.execute(
        "CREATE TABLE IF NOT EXISTS users(uuid, username, nickname, pwdhash, role)"
    )
    con.execute(
        "CREATE VIRTUAL TABLE IF NOT EXISTS packs USING fts5(name, tags, author UNINDEXED, desc, games UNINDEXED, \
tokenize='porter unicode61')"
    )
    con.commit()
    con.close()


if __name__ == "__main__":
    init()
    uvicorn.run("memology.main:app", host="0.0.0.0", port=8000, reload=True)
