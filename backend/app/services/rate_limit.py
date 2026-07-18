import time
import os
from fastapi import HTTPException

RATE_LIMIT_FILE = "logs/rate_limit.txt"
COOLDOWN_SECONDS = 60

def check_rate_limit(client_ip: str):
    """
    
    """

    current_time = time.time()
    ip_records = {}

    if os.path.exists(RATE_LIMIT_FILE):
        with open(RATE_LIMIT_FILE, "r") as f:
            for line in f:
                parts = line.strip().split(",")
                if len(parts) == 2:
                    ip, timestamp = parts[0], float(parts[1])
                    ip_records[ip] = timestamp
    
    if client_ip in ip_records:
        time_passed = current_time - ip_records[client_ip]
        if time_passed < COOLDOWN_SECONDS:
            raise HTTPException(
                status_code=429,
                detail="Too many requests. Please wait"
            )
        

    ip_records[client_ip] = current_time

    with open(RATE_LIMIT_FILE, "w") as f:
        for ip, timestamp in ip_records.items():
            if current_time - timestamp < 3600:
                f.write(f"{ip},{timestamp}\n")