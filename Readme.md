# SQLMap FastAPI Docker Wrapper

A FastAPI wrapper around SQLMap for SQL injection testing, containerized with Docker. This provides a REST API interface for SQLMap functionality.

## Prerequisites

- Docker and Docker Compose
- curl or Postman for testing API endpoints

## Quick Start

### Build and Run

```bash
# Build the Docker image
docker-compose build

# Run the container
docker-compose up -d

# Check health
curl http://localhost:8000/health

# View API documentation
open http://localhost:8000/docs
```

### Stop the Service

```bash
docker-compose down
```

## API Endpoints

### Health Check

```bash
GET /health
```

Returns SQLMap availability and version.

### Basic SQL Injection Test

```bash
POST /scan
```

**Example Request:**

```bash
curl -X POST "http://localhost:8000/scan" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://vulnerable-site.com/page.php?id=1",
    "level": 1,
    "risk": 1,
    "batch": true,
    "verbose": 1
  }'
```

**Example Response:**

```json
{
  "success": true,
  "command": "python -m sqlmap -u http://vulnerable-site.com/page.php?id=1 ...",
  "output": "[*] starting at ...",
  "error": null
}
```

### Advanced Scan with Database Enumeration

```bash
curl -X POST "http://localhost:8000/scan" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://vulnerable-site.com/page.php?id=1",
    "level": 2,
    "risk": 2,
    "technique": "BEUSTQ",
    "dbms": "MySQL",
    "enum_dbs": true,
    "enum_tables": true,
    "threads": 5,
    "batch": true,
    "verbose": 2
  }'
```

### POST Data Injection Test

```bash
curl -X POST "http://localhost:8000/scan" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://vulnerable-site.com/login.php",
    "data": "username=admin&password=test",
    "level": 2,
    "risk": 1,
    "batch": true
  }'
```

### Cookie-based Testing

```bash
curl -X POST "http://localhost:8000/scan" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://vulnerable-site.com/profile.php?id=1",
    "cookie": "PHPSESSID=abc123def456; user=admin",
    "level": 2,
    "batch": true
  }'
```

### Custom Headers and User-Agent

```bash
curl -X POST "http://localhost:8000/scan" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://vulnerable-site.com/api/users",
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "headers": {
      "Authorization": "Bearer token123",
      "X-API-Key": "secret-key"
    },
    "level": 1,
    "batch": true
  }'
```

### Dump Specific Table

```bash
curl -X POST "http://localhost:8000/scan" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://vulnerable-site.com/page.php?id=1",
    "dump_table": "database_name.users",
    "level": 1,
    "risk": 1,
    "batch": true,
    "verbose": 2
  }'
```

### Using Tamper Scripts

```bash
curl -X POST "http://localhost:8000/scan" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://vulnerable-site.com/page.php?id=1",
    "tamper": ["space2comment", "between"],
    "level": 2,
    "risk": 2,
    "batch": true
  }'
```

### With Proxy

```bash
curl -X POST "http://localhost:8000/scan" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "http://vulnerable-site.com/page.php?id=1",
    "proxy": "http://127.0.0.1:8080",
    "level": 1,
    "batch": true
  }'
```

## Request Parameters

### Core Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `url` | string | **Required**. Target URL |
| `technique` | string | SQL injection techniques: B=Boolean, E=Error, U=Union, S=Stacked, T=Time, Q=Inline (default: "BEUSTQ") |
| `level` | int | Test level 1-5 (default: 1) |
| `risk` | int | Risk level 1-3 (default: 1) |
| `batch` | bool | Never ask for user input (default: true) |
| `verbose` | int | Verbosity 0-6 (default: 1) |

### Request Customization

| Parameter | Type | Description |
|-----------|------|-------------|
| `data` | string | POST data for POST requests |
| `cookie` | string | HTTP Cookie header value |
| `user_agent` | string | Custom User-Agent header |
| `headers` | object | Additional HTTP headers |
| `parameter` | string | Specific parameter(s) to test |
| `proxy` | string | HTTP proxy URL |

### Injection Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `dbms` | string | Force DBMS type (MySQL, PostgreSQL, etc.) |
| `tamper` | array | Tamper scripts to use |

### Enumeration Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `banner` | bool | Retrieve DBMS banner |
| `current_user` | bool | Retrieve current user |
| `current_db` | bool | Retrieve current database |
| `enum_dbs` | bool | Enumerate databases |
| `enum_tables` | bool | Enumerate tables |
| `enum_columns` | bool | Enumerate columns |
| `dump_table` | string | Dump table (format: "db.table") |

### Performance Options

| Parameter | Type | Description |
|-----------|------|-------------|
| `threads` | int | Number of concurrent threads (1-10, default: 1) |
| `timeout` | int | HTTP timeout in seconds (default: 30) |
| `retries` | int | Retries on timeout (default: 3) |

## File Structure

```
.
├── Dockerfile              # Docker image definition
├── docker-compose.yml      # Docker Compose configuration
├── main.py                 # FastAPI application
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Environment Variables

None required by default. The container will:
- Listen on port 8000
- Mount `/app/output` for SQLMap results
- Set PYTHONPATH to include the SQLMap repository

## Logs and Output

View logs from the running container:

```bash
docker-compose logs -f sqlmap-api
```

SQLMap results are saved in the `./output` directory (mapped in docker-compose.yml).

## Security Considerations

⚠️ **Important**: This tool should only be used for authorized security testing on systems you own or have explicit permission to test.

1. Run on a secure network
2. Restrict API access using firewall rules or API keys
3. Only test against authorized targets
4. Be aware that scanning may affect target performance
5. Keep SQLMap updated regularly

## Customization

To add authentication to the API, modify `main.py`:

```python
from fastapi.security import HTTPBearer, HTTPAuthCredentials
from fastapi import Depends

security = HTTPBearer()

async def verify_token(credentials: HTTPAuthCredentials = Depends(security)):
    if credentials.credentials != "your-secret-token":
        raise HTTPException(status_code=403, detail="Invalid token")
    return credentials.credentials

@app.post("/scan")
async def scan_target(request: SQLMapRequest, token: str = Depends(verify_token)):
    # ... scan logic
```

## Troubleshooting

### Container won't start

```bash
docker-compose logs sqlmap-api
```

### SQLMap not found

Ensure the Dockerfile has properly cloned SQLMap:

```bash
docker exec sqlmap-api python -m sqlmap --version
```

### Port already in use

Change port in docker-compose.yml:

```yaml
ports:
  - "8080:8000"  # Maps container 8000 to host 8080
```

## License

This wrapper respects SQLMap's original license. Use responsibly.