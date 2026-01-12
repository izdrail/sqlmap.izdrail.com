from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Optional, List
import subprocess
import json
import tempfile
import os
from enum import Enum

app = FastAPI(
    title="SQLMap API",
    description="FastAPI wrapper for SQLMap SQL injection testing tool",
    version="1.0.0"
)

class TechniqueEnum(str, Enum):
    """SQL injection techniques"""
    BOOLEAN = "B"
    ERROR = "E"
    UNION = "U"
    STACKED = "S"
    TIME = "T"
    INLINE = "Q"

class LevelEnum(int, Enum):
    """Test levels (1-5)"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    VERY_HIGH = 4
    INSANE = 5

class RiskEnum(int, Enum):
    """Risk levels (1-3)"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3

class SQLMapRequest(BaseModel):
    """SQLMap scan request"""
    url: str = Field(..., description="Target URL")
    technique: Optional[str] = Field(default="BEUSTQ", description="SQL injection techniques (B/E/U/S/T/Q)")
    level: Optional[LevelEnum] = Field(default=1, description="Level of tests (1-5)")
    risk: Optional[RiskEnum] = Field(default=1, description="Risk of tests (1-3)")
    data: Optional[str] = Field(default=None, description="POST data")
    cookie: Optional[str] = Field(default=None, description="HTTP Cookie header")
    user_agent: Optional[str] = Field(default=None, description="HTTP User-Agent")
    headers: Optional[dict] = Field(default=None, description="Extra HTTP headers")
    dbms: Optional[str] = Field(default=None, description="Force DBMS type")
    tamper: Optional[List[str]] = Field(default=None, description="Tamper scripts")
    batch: bool = Field(default=True, description="Never ask for user input")
    verbose: int = Field(default=1, description="Verbosity level (0-6)")
    threads: int = Field(default=1, description="Number of threads (1-10)")
    timeout: int = Field(default=30, description="HTTP timeout in seconds")
    retries: int = Field(default=3, description="Retries on timeout")
    parameter: Optional[str] = Field(default=None, description="Testable parameter(s)")
    proxy: Optional[str] = Field(default=None, description="HTTP proxy URL")
    enum_dbs: bool = Field(default=False, description="Enumerate databases")
    enum_tables: bool = Field(default=False, description="Enumerate tables")
    enum_columns: bool = Field(default=False, description="Enumerate columns")
    dump_table: Optional[str] = Field(default=None, description="Table to dump (format: db.table)")
    current_user: bool = Field(default=False, description="Retrieve current user")
    current_db: bool = Field(default=False, description="Retrieve current database")
    banner: bool = Field(default=False, description="Retrieve DBMS banner")

class SQLMapResponse(BaseModel):
    """SQLMap scan response"""
    success: bool
    command: str
    output: str
    error: Optional[str] = None

def build_sqlmap_command(request: SQLMapRequest) -> List[str]:
    """Build SQLMap command from request parameters"""
    cmd = ["python", "-m", "sqlmap", "-u", request.url]
    
    # Basic options
    cmd.extend(["-v", str(request.verbose)])
    cmd.extend(["--level", str(request.level)])
    cmd.extend(["--risk", str(request.risk)])
    cmd.extend(["--threads", str(request.threads)])
    cmd.extend(["--timeout", str(request.timeout)])
    cmd.extend(["--retries", str(request.retries)])
    cmd.extend(["--technique", request.technique])
    
    if request.batch:
        cmd.append("--batch")
    
    # Request options
    if request.data:
        cmd.extend(["--data", request.data])
    
    if request.cookie:
        cmd.extend(["--cookie", request.cookie])
    
    if request.user_agent:
        cmd.extend(["-A", request.user_agent])
    
    if request.headers:
        header_str = "\\n".join([f"{k}: {v}" for k, v in request.headers.items()])
        cmd.extend(["--headers", header_str])
    
    if request.parameter:
        cmd.extend(["-p", request.parameter])
    
    if request.proxy:
        cmd.extend(["--proxy", request.proxy])
    
    # Injection options
    if request.dbms:
        cmd.extend(["--dbms", request.dbms])
    
    if request.tamper:
        cmd.extend(["--tamper", ",".join(request.tamper)])
    
    # Enumeration options
    if request.banner:
        cmd.append("--banner")
    
    if request.current_user:
        cmd.append("--current-user")
    
    if request.current_db:
        cmd.append("--current-db")
    
    if request.enum_dbs:
        cmd.append("--dbs")
    
    if request.enum_tables:
        cmd.append("--tables")
    
    if request.enum_columns:
        cmd.append("--columns")
    
    if request.dump_table:
        cmd.append("--dump")
        if "." in request.dump_table:
            db, table = request.dump_table.split(".", 1)
            cmd.extend(["-D", db, "-T", table])
        else:
            cmd.extend(["-T", request.dump_table])
    
    return cmd

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "SQLMap FastAPI Wrapper",
        "version": "1.0.0",
        "endpoints": {
            "scan": "/scan",
            "health": "/health",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        result = subprocess.run(
            ["python", "-m", "sqlmap", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return {
            "status": "healthy",
            "sqlmap_available": result.returncode == 0,
            "version": result.stdout.strip() if result.returncode == 0 else "unknown"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }

@app.post("/scan", response_model=SQLMapResponse)
async def scan_target(request: SQLMapRequest):
    """Run SQLMap scan against target URL"""
    try:
        cmd = build_sqlmap_command(request)
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        output = result.stdout
        if result.stderr:
            output += "\n[STDERR]\n" + result.stderr
        
        return SQLMapResponse(
            success=result.returncode == 0,
            command=" ".join(cmd),
            output=output,
            error=None if result.returncode == 0 else f"Exit code: {result.returncode}"
        )
    
    except subprocess.TimeoutExpired:
        raise HTTPException(
            status_code=408,
            detail="SQLMap scan timed out after 5 minutes"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error executing SQLMap: {str(e)}"
        )

@app.post("/scan-file")
async def scan_from_file(request_file: str = None):
    """Run SQLMap with HTTP request from file"""
    if not request_file or not os.path.exists(request_file):
        raise HTTPException(status_code=400, detail="Invalid request file path")
    
    try:
        cmd = ["python", "-m", "sqlmap", "-r", request_file, "-v", "1", "--batch"]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300
        )
        
        output = result.stdout
        if result.stderr:
            output += "\n[STDERR]\n" + result.stderr
        
        return {
            "success": result.returncode == 0,
            "command": " ".join(cmd),
            "output": output
        }
    
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=408, detail="Scan timed out")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)