import os
import json

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
DATA_DIR = os.path.join(ROOT_DIR, "data_storage")

def _dump_json(filename, file):
    with open(f"{DATA_DIR}/{filename}", "w") as s:
        json.dump(file, s)

def _load_json(filename):
    with open(f"{DATA_DIR}/{filename}", "r") as l:
        file = json.load(l)

    return file