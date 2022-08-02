from pathlib import Path
import sqlite3
import memology.main as main


def init():
    Path("instance_data/").mkdir(exist_ok=True)
    Path("instance_data/memology.db").touch(exist_ok=True)
    sqlite3.connect("instance_data/memology.db")


if __name__ == "__main__":
    # TODO: init()
    main.main()
