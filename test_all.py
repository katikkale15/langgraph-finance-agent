# #!/usr/bin/env python3

# import os
# import sys
# import sqlite3
# from pathlib import Path

# ROOT = Path(__file__).resolve().parent
# sys.path.insert(0, str(ROOT))

# passed = 0
# failed = 0

# def show(name, ok, detail):
#     global passed, failed
#     if ok:
#         passed += 1
#         status = "PASS"
#     else:
#         failed += 1
#         status = "FAIL"
#     print(f"[{status}] {name}: {detail}")

# print("=" * 60)
# print("FINANCE APP SMOKE TEST")
# print("=" * 60)

# # 1. Config
# try:
#     from app_config.settings import settings
#     settings.validate()
#     show("ENV", True, f"Keys found | tickers={settings.TICKERS}")
# except Exception as e:
#     show("ENV", False, repr(e))

# # 2. Imports
# modules = [
#     ("requests", "requests"),
#     ("breeze_connect", "breeze-connect"),
#     ("langgraph.graph", "langgraph"),
#     ("langchain_ollama", "langchain-ollama"),
#     ("mem0", "mem0"),
#     ("streamlit", "streamlit"),
#     ("plotly", "plotly"),
#     ("pandas", "pandas"),
#     ("pydantic", "pydantic"),
# ]

# for module_name, label in modules:
#     try:
#         __import__(module_name)
#         show(f"IMPORT {label}", True, "Imported successfully")
#     except Exception as e:
#         show(f"IMPORT {label}", False, repr(e))

# # 3. Breeze
# try:
#     from app_config.settings import settings
#     from breeze_connect import BreezeConnect

#     breeze = BreezeConnect(api_key=settings.BREEZE_API_KEY)
#     breeze.generate_session(
#         api_secret=settings.BREEZE_SECRET_KEY,
#         session_token=settings.BREEZE_SESSION_TOKEN,
#     )

#     response = breeze.get_demat_holdings()

#     if isinstance(response, dict):
#         show("BREEZE", True, f"Authenticated | keys={list(response.keys())}")
#     else:
#         show("BREEZE", True, f"Authenticated | type={type(response).__name__}")
# except Exception as e:
#     show("BREEZE", False, repr(e))

# # 4. NewsData
# try:
#     import requests
#     from app_config.settings import settings

#     response = requests.get(
#         "https://newsdata.io/api/1/news",
#         params={
#             "apikey": settings.NEWS_DATA_API_KEY,
#             "q": "RELIANCE",
#             "language": "en",
#         },
#         timeout=20,
#     )

#     data = response.json()

#     if response.status_code == 200:
#         count = len(data.get("results", []) or [])
#         show("NEWSDATA", True, f"HTTP 200 | articles={count}")
#     else:
#         show("NEWSDATA", False, f"HTTP {response.status_code} | body={data}")
# except Exception as e:
#     show("NEWSDATA", False, repr(e))

# # 5. Ollama server
# try:
#     import requests
#     from app_config.settings import settings

#     base = settings.OLLAMA_BASE_URL.rstrip("/")
#     response = requests.get(f"{base}/api/tags", timeout=10)
#     data = response.json()
#     models = [m.get("name") for m in data.get("models", [])]

#     if response.status_code == 200:
#         show("OLLAMA SERVER", True, f"Reachable | models={models}")
#     else:
#         show("OLLAMA SERVER", False, f"HTTP {response.status_code}")
# except Exception as e:
#     show("OLLAMA SERVER", False, repr(e))

# # 6. Ollama library
# try:
#     from langchain_ollama import OllamaLLM
#     show("OLLAMA LIB", True, "OllamaLLM import works")
# except Exception as e:
#     show("OLLAMA LIB", False, repr(e))

# # 7. Mem0
# try:
#     from mem0 import Memory
#     show("MEM0", True, "Memory import works")
# except Exception as e:
#     show("MEM0", False, repr(e))

# # 8. SQLite
# try:
#     from app_config.settings import settings

#     settings.DATA_DIR.mkdir(exist_ok=True)
#     conn = sqlite3.connect(settings.STATE_DB)
#     conn.execute("CREATE TABLE IF NOT EXISTS smoke_test (id INTEGER PRIMARY KEY, note TEXT)")
#     conn.execute("INSERT INTO smoke_test(note) VALUES (?)", ("ok",))
#     conn.commit()
#     conn.close()

#     show("SQLITE", True, f"Write OK | db={settings.STATE_DB}")
# except Exception as e:
#     show("SQLITE", False, repr(e))

# print("=" * 60)
# print(f"SUMMARY: {passed} passed, {failed} failed")
# print("=" * 60)


# scratch_memory_test.py
from app.services.memory_service import (
    store_user_preference,
    retrieve_relevant_context,
    get_memory_summary,
)

print("=" * 50)
print("MEMORY SERVICE TEST")
print("=" * 50)

# Test 1: Store preferences
print("\n1. STORING PREFERENCES...")
ok1 = store_user_preference("test-user", "I prefer dividend paying stocks")
ok2 = store_user_preference("test-user", "I am interested in M&A news")
ok3 = store_user_preference("test-user", "I track RELIANCE, TCS, INFY")
print(f"   Stored pref 1: {ok1}")
print(f"   Stored pref 2: {ok2}")
print(f"   Stored pref 3: {ok3}")

# Test 2: Retrieve relevant
print("\n2. RETRIEVING RELEVANT CONTEXT...")
results = retrieve_relevant_context("test-user", "What dividend stocks should I buy?", limit=3)
print(f"   Found {len(results)} memories:")
for r in results:
    print(f"   - [{r.get('score', 0):.2f}] {r.get('memory', 'N/A')}")

# Test 3: Summary
print("\n3. MEMORY SUMMARY...")
summary = get_memory_summary("test-user")
print(f"   Summary: {summary}")

print("\n" + "=" * 50)
print("DONE")
print("=" * 50)
