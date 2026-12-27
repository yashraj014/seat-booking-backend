import requests
from concurrent.futures import ThreadPoolExecutor

URL = "http://127.0.0.1:8000/seats/1/book?user_id=1"

def try_booking(n):
    # Send one POST request and return its status code (200 or 409)
    response = requests.post(URL)
    return response.status_code

# Launch 20 parallel requests
with ThreadPoolExecutor(max_workers=20) as pool:
    results = list(pool.map(try_booking, range(20)))

print(results)