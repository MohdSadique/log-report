An Apache-style access log is at `/app/access.log`. Parse it and write a JSON
summary report to `/app/report.json` with exactly these fields:

1. `total_requests` — integer count of log lines (non-empty lines only)
2. `unique_ips` — integer count of distinct client IP addresses
3. `top_path` — string path with the highest request count (ties: pick any one)

The report must be valid JSON. Do not modify `/app/access.log`.
