# SQLMap FastAPI - Complete Wrapper

A comprehensive FastAPI wrapper providing 100% access to all SQLMap features via REST API. This containerized solution exposes the full SQLMap command-line interface through a well-structured, documented REST API.

## Quick Start

```bash
# Setup
git clone/create project with Dockerfile, docker-compose.yml, main.py, requirements.txt

# Build & Run
docker-compose build
docker-compose up -d

# Verify
curl http://localhost:8000/health
open http://localhost:8000/docs
```

## Architecture

The API is organized into logical sections matching SQLMap's functionality:

```
├── Target Options (URL, direct DB, logs, requests)
├── Request Options (headers, auth, proxies, cookies)
├── Optimization (threading, keep-alive, predictions)
├── Injection (parameters, payloads, tampering)
├── Detection (levels, risk, page comparison)
├── Techniques (boolean, error, union, stacked, time, inline)
├── Fingerprinting (DBMS detection)
├── Enumeration (databases, tables, columns, dumps)
├── Brute Force (common tables/columns/files)
├── UDF Injection (user-defined functions)
├── File System (read/write files)
├── OS Access (command execution, shells)
├── Windows Registry (read/write/delete)
├── General Options (logging, formatting, output)
└── Miscellaneous (utilities, updates, wizard)
```

## Complete Request Structure

```json
{
  "target": {
    "url": "http://target.com/page.php?id=1",
    "direct": null,
    "logfile": null,
    "bulkfile": null,
    "requestfile": null,
    "googledork": null,
    "configfile": null
  },
  "request": {
    "method": "GET",
    "data": null,
    "cookie": null,
    "user_agent": null,
    "random_agent": false,
    "headers": {"X-Custom": "value"},
    "auth_type": "Basic",
    "auth_cred": "user:pass",
    "proxy": "http://127.0.0.1:8080",
    "tor": false,
    "delay": 0,
    "timeout": 30,
    "retries": 3
  },
  "optimization": {
    "optimize": false,
    "predict_output": false,
    "keep_alive": true,
    "null_connection": false,
    "threads": 1
  },
  "injection": {
    "testparameter": ["id"],
    "skip": ["csrf"],
    "dbms": "MySQL",
    "os": "Linux",
    "tamper": ["space2comment"],
    "prefix": null,
    "suffix": null
  },
  "detection": {
    "level": 1,
    "risk": 1,
    "string": null,
    "regexp": null,
    "code": null,
    "smart": false
  },
  "technique": {
    "technique": "BEUSTQ",
    "time_sec": 5,
    "union_cols": null,
    "union_char": null
  },
  "fingerprint": {
    "fingerprint": false
  },
  "enumeration": {
    "get_all": false,
    "banner": true,
    "current_user": true,
    "current_db": true,
    "dbs": false,
    "tables": false,
    "columns": false,
    "dump": false,
    "database": "mydb",
    "table": "users",
    "column": "id"
  },
  "brute_force": {
    "common_tables": false,
    "common_columns": false,
    "common_files": false
  },
  "udf": {
    "udf_inject": false,
    "shared_lib": null
  },
  "file_system": {
    "file_read": null,
    "file_write": null,
    "file_dest": null
  },
  "os_access": {
    "os_cmd": null,
    "os_shell": false,
    "priv_esc": false,
    "msf_path": null
  },
  "registry": {
    "reg_read": false,
    "reg_key": null,
    "reg_value": null
  },
  "general": {
    "session": null,
    "traffic": null,
    "batch": true,
    "crawl": null,
    "crawl_exclude": null,
    "charset": null,
    "dump_format": "CSV",
    "encoding": null,
    "eta": false,
    "flush_session": false,
    "forms": false,
    "output_dir": "/app/output",
    "parse_errors": false,
    "skip_heuristics": false,
    "skip_waf": false,
    "verbose": 1
  },
  "misc": {
    "alert": null,
    "beep": false,
    "dependencies": false,
    "list_tampers": false,
    "offline": false,
    "update": false,
    "wizard": false
  }
}
```

## API Endpoints

### Core Endpoints

#### `GET /health`
Health check and SQLMap availability
```bash
curl http://localhost:8000/health
```

#### `POST /scan`
Execute complete SQLMap scan
```bash
curl -X POST http://localhost:8000/scan \
  -H "Content-Type: application/json" \
  -d '{"target": {"url": "http://target.com/page?id=1"}, "general": {"batch": true}}'
```

#### `POST /upload-request`
Upload HTTP request file
```bash
curl -F "file=@request.txt" http://localhost:8000/upload-request
```

#### `GET /results/{result_id}`
Retrieve previous scan results

#### `POST /list-tampers`
List available tamper scripts
```bash
curl -X POST http://localhost:8000/list-tampers
```

#### `GET /check-dependencies`
Check SQLMap dependencies
```bash
curl http://localhost:8000/check-dependencies
```

### Interactive Documentation

**Swagger UI:** http://localhost:8000/docs
**ReDoc:** http://localhost:8000/redoc

## Usage Patterns

### 1. Basic Detection
```json
{
  "target": {"url": "http://target.com/page.php?id=1"},
  "detection": {"level": 1, "risk": 1},
  "general": {"batch": true}
}
```

### 2. Database Enumeration
```json
{
  "target": {"url": "http://target.com/page.php?id=1"},
  "enumeration": {
    "dbs": true,
    "tables": true,
    "columns": true
  },
  "general": {"batch": true}
}
```

### 3. Table Dump
```json
{
  "target": {"url": "http://target.com/page.php?id=1"},
  "enumeration": {
    "dump": true,
    "database": "myapp",
    "table": "users"
  },
  "general": {"batch": true}
}
```

### 4. Specific Technique
```json
{
  "target": {"url": "http://target.com/page.php?id=1"},
  "technique": {
    "technique": "U",
    "union_cols": "8-16"
  },
  "general": {"batch": true}
}
```

### 5. WAF Bypass
```json
{
  "target": {"url": "http://target.com/page.php?id=1"},
  "injection": {
    "tamper": ["space2comment", "between", "randomcase"]
  },
  "request": {
    "random_agent": true,
    "delay": 0.5
  },
  "general": {"batch": true}
}
```

### 6. Proxy & Anonymity
```json
{
  "target": {"url": "http://target.com/page.php?id=1"},
  "request": {
    "proxy": "http://127.0.0.1:8080",
    "tor": true,
    "check_tor": true
  },
  "general": {"batch": true}
}
```

### 7. Direct DB Connection
```json
{
  "target": {
    "direct": "mysql://user:pass@192.168.1.10:3306/database"
  },
  "enumeration": {"dbs": true},
  "general": {"batch": true}
}
```

### 8. File System Access
```json
{
  "target": {"url": "http://target.com/page.php?id=1"},
  "file_system": {
    "file_read": "/etc/passwd"
  },
  "general": {"batch": true}
}
```

### 9. OS Command Execution
```json
{
  "target": {"url": "http://target.com/page.php?id=1"},
  "os_access": {
    "os_cmd": "whoami"
  },
  "general": {"batch": true}
}
```

### 10. Complete Assessment
```json
{
  "target": {"url": "http://target.com/page.php?id=1"},
  "detection": {"level": 5, "risk": 3},
  "optimization": {"threads": 8, "keep_alive": true},
  "enumeration": {
    "dbs": true,
    "tables": true,
    "columns": true,
    "dump": true
  },
  "general": {"batch": true, "verbose": 2}
}
```

## Parameter Reference

### Target Options
- `url` - Target URL
- `direct` - Direct DB connection (mysql://user:pass@host/db)
- `logfile` - Burp/WebScarab proxy log
- `bulkfile` - File with multiple URLs
- `requestfile` - HTTP request file
- `googledork` - Google dork query
- `configfile` - Config INI file

### Request Options
- `method` - HTTP method (GET, POST, PUT, etc)
- `data` - POST/PUT data
- `cookie` - HTTP Cookie header
- `user_agent` - User-Agent header
- `random_agent` - Random User-Agent
- `headers` - Extra headers dict
- `auth_type` - Auth type (Basic, Digest, NTLM, PKI)
- `auth_cred` - Auth credentials (user:pass)
- `proxy` - HTTP proxy URL
- `tor` - Use Tor network
- `delay` - Delay between requests (seconds)
- `timeout` - HTTP timeout (seconds)
- `retries` - Retries on timeout

### Detection Options
- `level` - Test level (1-5, default 1)
- `risk` - Risk level (1-3, default 1)
- `string` - String for True response
- `not_string` - String for False response
- `regexp` - Regex for True response
- `code` - HTTP code for True response
- `smart` - Thorough tests on positive heuristics
- `text_only` - Compare text only
- `titles` - Compare titles only

### Technique Options
- `technique` - Techniques (B=Boolean, E=Error, U=Union, S=Stacked, T=Time, Q=Inline)
- `time_sec` - Delay for time-based blind (seconds)
- `union_cols` - Union column range (e.g. "8-16")
- `union_char` - Union character/number
- `union_from` - Table for UNION FROM
- `dns_domain` - DNS domain for exfiltration

### Enumeration Options
- `get_all` - Retrieve everything
- `banner` - DBMS banner
- `current_user` - Current user
- `current_db` - Current database
- `hostname` - Server hostname
- `is_dba` - Check if DBA
- `users` - Enumerate users
- `passwords` - Enumerate password hashes
- `privileges` - Enumerate privileges
- `dbs` - Enumerate databases
- `tables` - Enumerate tables
- `columns` - Enumerate columns
- `schema` - Enumerate schema
- `count` - Get row counts
- `dump` - Dump tables
- `dump_all` - Dump all tables
- `search` - Search for columns/tables
- `database` - Specific database
- `table` - Specific table
- `column` - Specific column
- `user` - Specific user
- `where` - WHERE condition
- `pivot_column` - Pivot column for dumps
- `start` - Start entry number
- `stop` - Stop entry number
- `first` - First character position
- `last` - Last character position

### Optimization Options
- `optimize` - All optimizations
- `predict_output` - Statistical prediction
- `keep_alive` - HTTP Keep-Alive
- `null_connection` - HEAD/Range requests
- `threads` - Concurrent threads (1-10)

### Injection Options
- `testparameter` - Parameters to test (list)
- `skip` - Parameters to skip (list)
- `skip_static` - Skip non-dynamic params
- `param_exclude` - Regex for exclusion
- `param_filter` - Filter by place
- `dbms` - Force DBMS (MySQL, PostgreSQL, etc)
- `os` - Force OS (Linux, Windows)
- `tamper` - Tamper scripts (list)
- `prefix` - Payload prefix
- `suffix` - Payload suffix
- `invalid_bignum` - Use big numbers for negation
- `invalid_logical` - Use logical ops for negation
- `invalid_string` - Use random strings

### File System Options
- `file_read` - File path to read
- `file_write` - Local file to write
- `file_dest` - Target destination path

### OS Access Options
- `os_cmd` - OS command to execute
- `os_shell` - Interactive shell
- `os_pwn` - OOB shell/Meterpreter/VNC
- `priv_esc` - Privilege escalation
- `msf_path` - Metasploit path
- `tmp_path` - Temp directory on target

### Registry Options (Windows)
- `reg_read` - Read registry
- `reg_add` - Add registry value
- `reg_del` - Delete registry value
- `reg_key` - Registry key path
- `reg_value` - Registry value name
- `reg_data` - Registry value data
- `reg_type` - Registry value type

### General Options
- `session` - Session file path
- `traffic` - Traffic log file
- `batch` - Never ask for input (default true)
- `crawl` - Crawl depth
- `charset` - Blind SQL charset
- `dump_format` - Output format (CSV, HTML, SQLITE)
- `encoding` - Data encoding (GBK, etc)
- `eta` - Show estimated time
- `flush_session` - Flush session files
- `forms` - Parse and test forms
- `output_dir` - Output directory
- `parse_errors` - Parse DBMS errors
- `verbose` - Verbosity (0-6)

## Response Format

All `/scan` responses follow this format:

```json
{
  "success": true,
  "command": "python -m sqlmap -u http://...",
  "output": "[*] starting at ...\n[*] testing...",
  "error": null,
  "exit_code": 0
}
```

## Docker Setup

### docker-compose.yml
Already included - just run:
```bash
docker-compose up -d
```

### Environment Variables
- `PYTHONUNBUFFERED=1` - Real-time output
- `PYTHONPATH=/sqlmap:$PYTHONPATH` - SQLMap in path

### Volumes
- `/app/output` - SQLMap output directory

## Security Considerations

⚠️ **Use Only for Authorized Testing**

1. **Network Security**
   - Run on isolated/secure networks
   - Use firewalls to restrict access
   - Implement authentication/API keys

2. **Responsible Usage**
   - Only test systems you own or have permission for
   - Be aware of load impact on target
   - Follow responsible disclosure practices

3. **Data Protection**
   - Securely handle sensitive data
   - Restrict output directory access
   - Clean up results after testing

4. **Monitoring**
   - Log all API calls
   - Monitor for abuse
   - Rate limit if necessary

## Advanced Features

### Custom Tamper Scripts
List available tampers:
```bash
curl -X POST http://localhost:8000/list-tampers
```

Common tampers:
- `space2comment` - Replace spaces with comments
- `between` - Replace comparison with BETWEEN
- `randomcase` - Randomize SQL case
- `charencode` - Character encoding
- `appendnullbyte` - Append null bytes

### Blind SQL Injection with Safety
```json
{
  "request": {
    "safe_url": "http://target.com/safe.php",
    "safe_freq": 5
  }
}
```

### Custom Detection
```json
{
  "detection": {
    "string": "Welcome",
    "regexp": "user.*admin",
    "code": 200
  }
}
```

### Brute Force Attacks
```json
{
  "brute_force": {
    "common_tables": true,
    "common_columns": true,
    "common_files": true
  }
}
```

## Troubleshooting

### SQLMap Not Found
```bash
docker exec sqlmap-api python -m sqlmap --version
```

### Permission Issues
```bash
docker-compose exec sqlmap-api bash
cd /app && chmod -R 755 output
```

### Port Already in Use
Edit docker-compose.yml:
```yaml
ports:
  - "8080:8000"
```

### View Logs
```bash
docker-compose logs -f sqlmap-api
```

## Performance Tips

1. **Use Threading**
   ```json
   {"optimization": {"threads": 5}}
   ```

2. **Enable Predictions**
   ```json
   {"optimization": {"predict_output": true}}
   ```

3. **Keep-Alive**
   ```json
   {"optimization": {"keep_alive": true}}
   ```

4. **Adjust Test Level**
   - Start with level 1, increase if needed
   - Higher levels = more requests

5. **Focus Testing**
   - Use specific parameters: `{"injection": {"testparameter": ["id"]}}`
   - Skip known safe params: `{"injection": {"skip": ["token"]}}`

## License & Attribution

Respects SQLMap's original license and terms.
Use this tool responsibly and legally.