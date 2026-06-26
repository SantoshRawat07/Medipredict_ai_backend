import sys
import os

print("cwd:", os.getcwd())
print("sys.path[0]:", sys.path[0])
print()

import api
print("api resolved to:", getattr(api, "__file__", None) or getattr(api, "__path__", None))

for p in getattr(api, "__path__", []):
    print(f"\nContents of {p}:")
    print(os.listdir(p))