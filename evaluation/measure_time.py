"""Measure the response time of POST /moderate/text, over real HTTP on this computer.

    python evaluation/measure_time.py
"""
import subprocess
import sys
import time

import httpx
import pandas as pd

ADDRESS = "http://127.0.0.1:8020"


def main():
    texts = pd.read_csv("data/dataset.csv", dtype=str)["text"]
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--port", "8020", "--log-level", "error"])
    try:
        with httpx.Client(base_url=ADDRESS) as client:
            begin = time.perf_counter()
            while True:
                try:
                    client.get("/docs")
                    break
                except httpx.ConnectError:
                    if server.poll() is not None or time.perf_counter() - begin > 60:
                        raise SystemExit("The API did not start")
                    time.sleep(0.1)
            print(f"Start of the API, with the training: {time.perf_counter() - begin:.1f} s")

            times = []
            for number in range(1000):
                begin = time.perf_counter()
                client.post("/moderate/text", json={"text": texts[number % len(texts)]}).raise_for_status()
                times.append((time.perf_counter() - begin) * 1000)
    finally:
        server.terminate()
        server.wait()
    times = pd.Series(times)
    print(f"1000 requests, one after the other: median {times.median():.1f} ms, "
          f"95 % under {times.quantile(0.95):.1f} ms, 99 % under {times.quantile(0.99):.1f} ms, max {times.max():.1f} ms")


if __name__ == "__main__":
    main()
