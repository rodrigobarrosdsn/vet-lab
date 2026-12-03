"""Fire N concurrent bookings for the same vet and time slot, then count the results.

Usage (inside the api container): python scripts/concurrent_bookings.py [N]
"""

import asyncio
import os
import sys
from collections import Counter

import httpx

API = os.environ.get("API_URL", "http://localhost:8000")
SLOT = {
    "vet_id": 1,
    "pet_id": 1,
    "starts_at": "2027-01-04T10:00:00-03:00",
    "ends_at": "2027-01-04T10:30:00-03:00",
}


async def book(client: httpx.AsyncClient) -> int:
    response = await client.post(f"{API}/appointments", json=SLOT)
    return response.status_code


async def main(n: int) -> None:
    async with httpx.AsyncClient(timeout=30) as client:
        codes = await asyncio.gather(*(book(client) for _ in range(n)))
    print(f"{n} requests -> {dict(sorted(Counter(codes).items()))}")


if __name__ == "__main__":
    asyncio.run(main(int(sys.argv[1]) if len(sys.argv) > 1 else 50))
