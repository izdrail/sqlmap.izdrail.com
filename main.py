from fastapi import FastAPI, HTTPException, File, UploadFile
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import subprocess
import json
import tempfile
import os
from enum import Enum
import shutil
from pathlib import Path

app = FastAPI(
    title="SQLMap API - Complete",
    description="Full-featured FastAPI wrapper for SQLMap SQL injection testing",
    version="2.0.0"
)

# Enums
class TechniqueEnum(str, Enum):
    BOOLEAN = "B"
    ERROR = "E"
    UNION = "U"
    STACKED = "S"
    TIME = "T"
    INLINE = "Q"

class LevelEnum(int, Enum):
    ONE = 1
    TWO = 2
    THREE = 3
    FOUR = 4
    FIVE = 5

class RiskEnum(int, Enum):
    ONE = 1
    TWO = 2
    THREE = 3

class AuthTypeEnum(str, Enum):
    BASIC = "Basic"
    DIGEST = "Digest"
    NTLM = "NTLM"
    PKI = "PKI"

class TorTypeEnum(str, Enum):
    HTTP = "HTTP"
    SOCKS4 = "SOCKS4"
    SOCKS5 = "SOCKS5"

class DumpFormatEnum(str, Enum):
    CSV = "CSV"
    HTML = "HTML"
    SQLITE = "SQLITE"

class OSEnum(str, Enum):
    LINUX = "Linux"
    WINDOWS = "Windows"

# Models
class TargetOptions(BaseModel):
    """Target specification options"""
    url: Optional[str] = Field(None, description="Target URL")
    direct: Optional[str] = Field(None, description="Direct database connection string")
    logfile: Optional[str] = Field(None, description="Burp/WebScarab proxy log file")
    bulkfile: Optional[str] = Field(None, description="File with multiple target URLs")
    requestfile: Optional[str] = Field(None, description="HTTP request file")
    googledork: Optional[str] = Field(None, description="Google dork query")
    configfile: Optional[str] = Field(None, description="Configuration INI file")

class RequestOptions(BaseModel):
    """HTTP request customization"""
    method: Optional[str] = Field(None, description="HTTP method (GET, POST, PUT, etc)")
    data: Optional[str] = Field(None, description="POST/PUT data")
    cookie: Optional[str] = Field(None, description="HTTP Cookie header")
    load_cookies: Optional[str] = Field(None, description="Netscape/wget cookies file")
    live_cookies: Optional[str] = Field(None, description="Live cookies file for updates")
    drop_set_cookie: bool = Field(False, description="Ignore Set-Cookie headers")
    user_agent: Optional[str] = Field(None, description="HTTP User-Agent")
    random_agent: bool = Field(False, description="Use random User-Agent")
    mobile: bool = Field(False, description="Imitate smartphone")
    host: Optional[str] = Field(None, description="HTTP Host header")
    referer: Optional[str] = Field(None, description="HTTP Referer header")
    headers: Optional[Dict[str, str]] = Field(None, description="Extra headers")
    auth_type: Optional[AuthTypeEnum] = Field(None, description="HTTP auth type")
    auth_cred: Optional[str] = Field(None, description="Auth credentials (user:pass)")
    auth_file: Optional[str] = Field(None, description="PEM auth file")
    ignore_code: Optional[int] = Field(None, description="Ignore HTTP error code")
    ignore_proxy: bool = Field(False, description="Ignore system proxy")
    ignore_redirects: bool = Field(False, description="Ignore redirects")
    ignore_timeouts: bool = Field(False, description="Ignore timeouts")
    proxy: Optional[str] = Field(None, description="HTTP proxy URL")
    proxy_cred: Optional[str] = Field(None, description="Proxy credentials")
    proxy_file: Optional[str] = Field(None, description="Proxy list file")
    proxy_freq: Optional[int] = Field(None, description="Change proxy frequency")
    tor: bool = Field(False, description="Use Tor network")
    tor_port: Optional[int] = Field(None, description="Tor port")
    tor_type: Optional[TorTypeEnum] = Field(None, description="Tor type")
    check_tor: bool = Field(False, description="Check Tor connection")
    delay: Optional[float] = Field(None, description="Delay between requests")
    timeout: int = Field(30, description="HTTP timeout (seconds)")
    retries: int = Field(3, description="Retries on timeout")
    randomize: Optional[List[str]] = Field(None, description="Parameters to randomize")
    safe_url: Optional[str] = Field(None, description="Safe URL to visit")
    safe_post: Optional[str] = Field(None, description="Safe POST data")
    safe_req: Optional[str] = Field(None, description="Safe request file")
    safe_freq: Optional[int] = Field(None, description="Safe URL frequency")
    skip_urlencode: bool = Field(False, description="Skip URL encoding")
    csrf_token: Optional[str] = Field(None, description="CSRF token parameter")
    csrf_url: Optional[str] = Field(None, description="CSRF token URL")
    csrf_method: Optional[str] = Field(None, description="CSRF token HTTP method")
    csrf_retries: int = Field(0, description="CSRF token retries")
    force_ssl: bool = Field(False, description="Force SSL/HTTPS")
    chunked: bool = Field(False, description="Use HTTP chunked encoding")
    hpp: bool = Field(False, description="Use HTTP parameter pollution")
    eval_code: Optional[str] = Field(None, description="Python code to evaluate")
    param_del: Optional[str] = Field(None, description="Parameter delimiter")
    cookie_del: Optional[str] = Field(None, description="Cookie delimiter")

class OptimizationOptions(BaseModel):
    """Performance optimization"""
    optimize: bool = Field(False, description="Turn on all optimizations")
    predict_output: bool = Field(False, description="Predict common queries")
    keep_alive: bool = Field(False, description="Use HTTP Keep-Alive")
    null_connection: bool = Field(False, description="Retrieve page length only")
    threads: int = Field(1, description="Concurrent threads (1-10)")

class InjectionOptions(BaseModel):
    """Injection testing parameters"""
    testparameter: Optional[List[str]] = Field(None, description="Parameters to test")
    skip: Optional[List[str]] = Field(None, description="Parameters to skip")
    skip_static: bool = Field(False, description="Skip non-dynamic parameters")
    param_exclude: Optional[str] = Field(None, description="Exclude params by regex")
    param_filter: Optional[str] = Field(None, description="Filter params by place")
    dbms: Optional[str] = Field(None, description="Force DBMS type")
    dbms_cred: Optional[str] = Field(None, description="DBMS credentials")
    os: Optional[OSEnum] = Field(None, description="Force OS type")
    invalid_bignum: bool = Field(False, description="Use big numbers for negation")
    invalid_logical: bool = Field(False, description="Use logical ops for negation")
    invalid_string: bool = Field(False, description="Use random strings for negation")
    no_cast: bool = Field(False, description="Turn off casting mechanism")
    no_escape: bool = Field(False, description="Turn off escaping mechanism")
    prefix: Optional[str] = Field(None, description="Payload prefix")
    suffix: Optional[str] = Field(None, description="Payload suffix")
    tamper: Optional[List[str]] = Field(None, description="Tamper scripts")

class DetectionOptions(BaseModel):
    """Detection customization"""
    level: LevelEnum = Field(1, description="Test level (1-5)")
    risk: RiskEnum = Field(1, description="Risk level (1-3)")
    string: Optional[str] = Field(None, description="String for True response")
    not_string: Optional[str] = Field(None, description="String for False response")
    regexp: Optional[str] = Field(None, description="Regex for True response")
    code: Optional[int] = Field(None, description="HTTP code for True response")
    smart: bool = Field(False, description="Perform thorough tests if positive")
    text_only: bool = Field(False, description="Compare text only")
    titles: bool = Field(False, description="Compare titles only")

class TechniqueOptions(BaseModel):
    """Technique-specific options"""
    technique: str = Field("BEUSTQ", description="Techniques: B/E/U/S/T/Q")
    time_sec: int = Field(5, description="Delay for time-based blind")
    union_cols: Optional[str] = Field(None, description="Union columns range")
    union_char: Optional[str] = Field(None, description="Union char/number")
    union_from: Optional[str] = Field(None, description="Table for UNION FROM")
    dns_domain: Optional[str] = Field(None, description="DNS domain for exfil")
    second_url: Optional[str] = Field(None, description="Second-order response URL")
    second_req: Optional[str] = Field(None, description="Second-order request file")

class FingerprintOptions(BaseModel):
    """DBMS fingerprinting"""
    fingerprint: bool = Field(False, description="Extensive fingerprint")

class EnumerationOptions(BaseModel):
    """Database enumeration"""
    get_all: bool = Field(False, description="Retrieve everything")
    banner: bool = Field(False, description="Get DBMS banner")
    current_user: bool = Field(False, description="Get current user")
    current_db: bool = Field(False, description="Get current database")
    hostname: bool = Field(False, description="Get server hostname")
    is_dba: bool = Field(False, description="Check if DBA")
    users: bool = Field(False, description="Enumerate users")
    passwords: bool = Field(False, description="Enumerate password hashes")
    privileges: bool = Field(False, description="Enumerate privileges")
    roles: bool = Field(False, description="Enumerate roles")
    dbs: bool = Field(False, description="Enumerate databases")
    tables: bool = Field(False, description="Enumerate tables")
    columns: bool = Field(False, description="Enumerate columns")
    schema: bool = Field(False, description="Enumerate schema")
    count: bool = Field(False, description="Get row counts")
    dump: bool = Field(False, description="Dump tables")
    dump_all: bool = Field(False, description="Dump all tables")
    search: bool = Field(False, description="Search for columns/tables")
    comments: bool = Field(False, description="Check for comments")
    statements: bool = Field(False, description="Retrieve SQL statements")
    database: Optional[str] = Field(None, description="Database name")
    table: Optional[str] = Field(None, description="Table name(s)")
    column: Optional[str] = Field(None, description="Column name(s)")
    exclude: Optional[str] = Field(None, description="Exclude identifiers")
    user: Optional[str] = Field(None, description="User to enumerate")
    exclude_sysdbs: bool = Field(False, description="Exclude system databases")
    pivot_column: Optional[str] = Field(None, description="Pivot column name")
    where: Optional[str] = Field(None, description="WHERE condition")
    start: Optional[int] = Field(None, description="Start entry")
    stop: Optional[int] = Field(None, description="Stop entry")
    first: Optional[int] = Field(None, description="First character")
    last: Optional[int] = Field(None, description="Last character")
    sql_query: Optional[str] = Field(None, description="Custom SQL query")
    sql_shell: bool = Field(False, description="Interactive SQL shell")
    sql_file: Optional[str] = Field(None, description="SQL file to execute")

class BruteForceOptions(BaseModel):
    """Brute force checks"""
    common_tables: bool = Field(False, description="Brute force common tables")
    common_columns: bool = Field(False, description="Brute force common columns")
    common_files: bool = Field(False, description="Brute force common files")

class UDFOptions(BaseModel):
    """User-defined functions"""
    udf_inject: bool = Field(False, description="Inject UDF")
    shared_lib: Optional[str] = Field(None, description="Shared library path")

class FileSystemOptions(BaseModel):
    """File system access"""
    file_read: Optional[str] = Field(None, description="File to read")
    file_write: Optional[str] = Field(None, description="File to write")
    file_dest: Optional[str] = Field(None, description="Destination on target")

class OSAccessOptions(BaseModel):
    """OS access"""
    os_cmd: Optional[str] = Field(None, description="OS command to execute")
    os_shell: bool = Field(False, description="Interactive OS shell")
    os_pwn: bool = Field(False, description="OOB shell/Meterpreter/VNC")
    os_smbrelay: bool = Field(False, description="SMB relay prompt")
    os_bof: bool = Field(False, description="Buffer overflow")
    priv_esc: bool = Field(False, description="Privilege escalation")
    msf_path: Optional[str] = Field(None, description="Metasploit path")
    tmp_path: Optional[str] = Field(None, description="Temp directory on target")

class RegistryOptions(BaseModel):
    """Windows registry access"""
    reg_read: bool = Field(False, description="Read registry")
    reg_add: bool = Field(False, description="Add registry value")
    reg_del: bool = Field(False, description="Delete registry value")
    reg_key: Optional[str] = Field(None, description="Registry key")
    reg_value: Optional[str] = Field(None, description="Registry value")
    reg_data: Optional[str] = Field(None, description="Registry data")
    reg_type: Optional[str] = Field(None, description="Registry type")

class GeneralOptions(BaseModel):
    """General options"""
    session: Optional[str] = Field(None, description="Session file")
    traffic: Optional[str] = Field(None, description="Traffic log file")
    answers: Optional[str] = Field(None, description="Predefined answers")
    base64_params: Optional[List[str]] = Field(None, description="Base64 parameters")
    base64_safe: bool = Field(False, description="URL-safe Base64")
    batch: bool = Field(True, description="Never ask for input")
    binary_fields: Optional[List[str]] = Field(None, description="Binary fields")
    check_internet: bool = Field(False, description="Check internet connection")
    cleanup: bool = Field(False, description="Cleanup DBMS")
    crawl: Optional[int] = Field(None, description="Crawl depth")
    crawl_exclude: Optional[str] = Field(None, description="Exclude from crawl")
    csv_del: str = Field(",", description="CSV delimiter")
    charset: Optional[str] = Field(None, description="Blind SQL charset")
    dump_format: DumpFormatEnum = Field(DumpFormatEnum.CSV, description="Dump format")
    encoding: Optional[str] = Field(None, description="Data encoding")
    eta: bool = Field(False, description="Display ETA")
    flush_session: bool = Field(False, description="Flush session files")
    forms: bool = Field(False, description="Parse and test forms")
    fresh_queries: bool = Field(False, description="Ignore cached queries")
    gpage: Optional[int] = Field(None, description="Google page number")
    har: Optional[str] = Field(None, description="HAR log file")
    hex: bool = Field(False, description="Use hex conversion")
    output_dir: Optional[str] = Field(None, description="Output directory")
    parse_errors: bool = Field(False, description="Parse DBMS errors")
    preprocess: Optional[List[str]] = Field(None, description="Preprocess scripts")
    postprocess: Optional[List[str]] = Field(None, description="Postprocess scripts")
    repair: bool = Field(False, description="Repair dump entries")
    save_config: Optional[str] = Field(None, description="Save to config file")
    scope: Optional[str] = Field(None, description="Scope regex")
    skip_heuristics: bool = Field(False, description="Skip heuristics")
    skip_waf: bool = Field(False, description="Skip WAF detection")
    table_prefix: str = Field("sqlmap", description="Temp table prefix")
    test_filter: Optional[str] = Field(None, description="Filter tests")
    test_skip: Optional[str] = Field(None, description="Skip tests")
    web_root: Optional[str] = Field(None, description="Web root directory")
    verbose: int = Field(1, description="Verbosity (0-6)")

class MiscOptions(BaseModel):
    """Miscellaneous options"""
    mnemonics: Optional[str] = Field(None, description="Short mnemonics")
    alert: Optional[str] = Field(None, description="Alert command")
    beep: bool = Field(False, description="Beep on findings")
    dependencies: bool = Field(False, description="Check dependencies")
    disable_coloring: bool = Field(False, description="Disable colors")
    list_tampers: bool = Field(False, description="List tamper scripts")
    offline: bool = Field(False, description="Offline mode")
    purge: bool = Field(False, description="Purge data")
    results_file: Optional[str] = Field(None, description="Results file")
    shell: bool = Field(False, description="Interactive shell")
    tmp_dir: Optional[str] = Field(None, description="Temp directory")
    unstable: bool = Field(False, description="Unstable mode")
    update: bool = Field(False, description="Update sqlmap")
    wizard: bool = Field(False, description="Wizard mode")

class CompleteSQLMapRequest(BaseModel):
    """Complete SQLMap request with all options"""
    target: TargetOptions = Field(default_factory=TargetOptions)
    request: RequestOptions = Field(default_factory=RequestOptions)
    optimization: OptimizationOptions = Field(default_factory=OptimizationOptions)
    injection: InjectionOptions = Field(default_factory=InjectionOptions)
    detection: DetectionOptions = Field(default_factory=DetectionOptions)
    technique: TechniqueOptions = Field(default_factory=TechniqueOptions)
    fingerprint: FingerprintOptions = Field(default_factory=FingerprintOptions)
    enumeration: EnumerationOptions = Field(default_factory=EnumerationOptions)
    brute_force: BruteForceOptions = Field(default_factory=BruteForceOptions)
    udf: UDFOptions = Field(default_factory=UDFOptions)
    file_system: FileSystemOptions = Field(default_factory=FileSystemOptions)
    os_access: OSAccessOptions = Field(default_factory=OSAccessOptions)
    registry: RegistryOptions = Field(default_factory=RegistryOptions)
    general: GeneralOptions = Field(default_factory=GeneralOptions)
    misc: MiscOptions = Field(default_factory=MiscOptions)

class SQLMapResponse(BaseModel):
    """SQLMap response"""
    success: bool
    command: str
    output: str
    error: Optional[str] = None
    exit_code: int = 0

def add_param(cmd: List[str], flag: str, value: Any, is_bool: bool = False) -> None:
    """Add parameter to command if not None/False"""
    if is_bool and value:
        cmd.append(flag)
    elif not is_bool and value is not None:
        cmd.extend([flag, str(value)])

def add_list_param(cmd: List[str], flag: str, values: List[str]) -> None:
    """Add comma-separated list parameter"""
    if values:
        cmd.extend([flag, ",".join(values)])

def add_dict_headers(cmd: List[str], headers: Dict[str, str]) -> None:
    """Add headers dict as newline-separated string"""
    if headers:
        header_str = "\\n".join([f"{k}: {v}" for k, v in headers.items()])
        cmd.extend(["--headers", header_str])

def build_sqlmap_command(request: CompleteSQLMapRequest) -> List[str]:
    """Build complete SQLMap command from request"""
    cmd = ["python", "-m", "sqlmap"]
    
    # Target options
    target = request.target
    if target.url:
        cmd.extend(["-u", target.url])
    add_param(cmd, "-d", target.direct)
    add_param(cmd, "-l", target.logfile)
    add_param(cmd, "-m", target.bulkfile)
    add_param(cmd, "-r", target.requestfile)
    add_param(cmd, "-g", target.googledork)
    add_param(cmd, "-c", target.configfile)
    
    # Request options
    req = request.request
    add_param(cmd, "--method", req.method)
    add_param(cmd, "--data", req.data)
    add_param(cmd, "--cookie", req.cookie)
    add_param(cmd, "--load-cookies", req.load_cookies)
    add_param(cmd, "--live-cookies", req.live_cookies)
    add_param(cmd, "--drop-set-cookie", req.drop_set_cookie, True)
    add_param(cmd, "-A", req.user_agent)
    add_param(cmd, "--random-agent", req.random_agent, True)
    add_param(cmd, "--mobile", req.mobile, True)
    add_param(cmd, "--host", req.host)
    add_param(cmd, "--referer", req.referer)
    add_dict_headers(cmd, req.headers) if req.headers else None
    add_param(cmd, "--auth-type", req.auth_type.value if req.auth_type else None)
    add_param(cmd, "--auth-cred", req.auth_cred)
    add_param(cmd, "--auth-file", req.auth_file)
    add_param(cmd, "--ignore-code", req.ignore_code)
    add_param(cmd, "--ignore-proxy", req.ignore_proxy, True)
    add_param(cmd, "--ignore-redirects", req.ignore_redirects, True)
    add_param(cmd, "--ignore-timeouts", req.ignore_timeouts, True)
    add_param(cmd, "--proxy", req.proxy)
    add_param(cmd, "--proxy-cred", req.proxy_cred)
    add_param(cmd, "--proxy-file", req.proxy_file)
    add_param(cmd, "--proxy-freq", req.proxy_freq)
    add_param(cmd, "--tor", req.tor, True)
    add_param(cmd, "--tor-port", req.tor_port)
    add_param(cmd, "--tor-type", req.tor_type.value if req.tor_type else None)
    add_param(cmd, "--check-tor", req.check_tor, True)
    add_param(cmd, "--delay", req.delay)
    add_param(cmd, "--timeout", req.timeout)
    add_param(cmd, "--retries", req.retries)
    add_list_param(cmd, "--randomize", req.randomize) if req.randomize else None
    add_param(cmd, "--safe-url", req.safe_url)
    add_param(cmd, "--safe-post", req.safe_post)
    add_param(cmd, "--safe-req", req.safe_req)
    add_param(cmd, "--safe-freq", req.safe_freq)
    add_param(cmd, "--skip-urlencode", req.skip_urlencode, True)
    add_param(cmd, "--csrf-token", req.csrf_token)
    add_param(cmd, "--csrf-url", req.csrf_url)
    add_param(cmd, "--csrf-method", req.csrf_method)
    add_param(cmd, "--csrf-retries", req.csrf_retries)
    add_param(cmd, "--force-ssl", req.force_ssl, True)
    add_param(cmd, "--chunked", req.chunked, True)
    add_param(cmd, "--hpp", req.hpp, True)
    add_param(cmd, "--eval", req.eval_code)
    add_param(cmd, "--param-del", req.param_del)
    add_param(cmd, "--cookie-del", req.cookie_del)
    
    # Optimization options
    opt = request.optimization
    add_param(cmd, "-o", opt.optimize, True)
    add_param(cmd, "--predict-output", opt.predict_output, True)
    add_param(cmd, "--keep-alive", opt.keep_alive, True)
    add_param(cmd, "--null-connection", opt.null_connection, True)
    add_param(cmd, "--threads", opt.threads)
    
    # Injection options
    inj = request.injection
    add_list_param(cmd, "-p", inj.testparameter) if inj.testparameter else None
    add_list_param(cmd, "--skip", inj.skip) if inj.skip else None
    add_param(cmd, "--skip-static", inj.skip_static, True)
    add_param(cmd, "--param-exclude", inj.param_exclude)
    add_param(cmd, "--param-filter", inj.param_filter)
    add_param(cmd, "--dbms", inj.dbms)
    add_param(cmd, "--dbms-cred", inj.dbms_cred)
    add_param(cmd, "--os", inj.os.value if inj.os else None)
    add_param(cmd, "--invalid-bignum", inj.invalid_bignum, True)
    add_param(cmd, "--invalid-logical", inj.invalid_logical, True)
    add_param(cmd, "--invalid-string", inj.invalid_string, True)
    add_param(cmd, "--no-cast", inj.no_cast, True)
    add_param(cmd, "--no-escape", inj.no_escape, True)
    add_param(cmd, "--prefix", inj.prefix)
    add_param(cmd, "--suffix", inj.suffix)
    add_list_param(cmd, "--tamper", inj.tamper) if inj.tamper else None
    
    # Detection options
    det = request.detection
    add_param(cmd, "--level", det.level.value)
    add_param(cmd, "--risk", det.risk.value)
    add_param(cmd, "--string", det.string)
    add_param(cmd, "--not-string", det.not_string)
    add_param(cmd, "--regexp", det.regexp)
    add_param(cmd, "--code", det.code)
    add_param(cmd, "--smart", det.smart, True)
    add_param(cmd, "--text-only", det.text_only, True)
    add_param(cmd, "--titles", det.titles, True)
    
    # Technique options
    tech = request.technique
    add_param(cmd, "--technique", tech.technique)
    add_param(cmd, "--time-sec", tech.time_sec)
    add_param(cmd, "--union-cols", tech.union_cols)
    add_param(cmd, "--union-char", tech.union_char)
    add_param(cmd, "--union-from", tech.union_from)
    add_param(cmd, "--dns-domain", tech.dns_domain)
    add_param(cmd, "--second-url", tech.second_url)
    add_param(cmd, "--second-req", tech.second_req)
    
    # Fingerprint options
    add_param(cmd, "--fingerprint", request.fingerprint.fingerprint, True)
    
    # Enumeration options
    enum = request.enumeration
    add_param(cmd, "--all", enum.get_all, True)
    add_param(cmd, "--banner", enum.banner, True)
    add_param(cmd, "--current-user", enum.current_user, True)
    add_param(cmd, "--current-db", enum.current_db, True)
    add_param(cmd, "--hostname", enum.hostname, True)
    add_param(cmd, "--is-dba", enum.is_dba, True)
    add_param(cmd, "--users", enum.users, True)
    add_param(cmd, "--passwords", enum.passwords, True)
    add_param(cmd, "--privileges", enum.privileges, True)
    add_param(cmd, "--roles", enum.roles, True)
    add_param(cmd, "--dbs", enum.dbs, True)
    add_param(cmd, "--tables", enum.tables, True)
    add_param(cmd, "--columns", enum.columns, True)
    add_param(cmd, "--schema", enum.schema, True)
    add_param(cmd, "--count", enum.count, True)
    add_param(cmd, "--dump", enum.dump, True)
    add_param(cmd, "--dump-all", enum.dump_all, True)
    add_param(cmd, "--search", enum.search, True)
    add_param(cmd, "--comments", enum.comments, True)
    add_param(cmd, "--statements", enum.statements, True)
    add_param(cmd, "-D", enum.database)
    add_param(cmd, "-T", enum.table)
    add_param(cmd, "-C", enum.column)
    add_param(cmd, "-X", enum.exclude)
    add_param(cmd, "-U", enum.user)
    add_param(cmd, "--exclude-sysdbs", enum.exclude_sysdbs, True)
    add_param(cmd, "--pivot-column", enum.pivot_column)
    add_param(cmd, "--where", enum.where)
    add_param(cmd, "--start", enum.start)
    add_param(cmd, "--stop", enum.stop)
    add_param(cmd, "--first", enum.first)
    add_param(cmd, "--last", enum.last)
    add_param(cmd, "--sql-query", enum.sql_query)
    add_param(cmd, "--sql-shell", enum.sql_shell, True)
    add_param(cmd, "--sql-file", enum.sql_file)
    
    # Brute force options
    bf = request.brute_force
    add_param(cmd, "--common-tables", bf.common_tables, True)
    add_param(cmd, "--common-columns", bf.common_columns, True)
    add_param(cmd, "--common-files", bf.common_files, True)
    
    # UDF options
    udf = request.udf
    add_param(cmd, "--udf-inject", udf.udf_inject, True)
    add_param(cmd, "--shared-lib", udf.shared_lib)
    
    # File system options
    fs = request.file_system
    add_param(cmd, "--file-read", fs.file_read)
    add_param(cmd, "--file-write", fs.file_write)
    add_param(cmd, "--file-dest", fs.file_dest)
    
    # OS access options
    osa = request.os_access
    add_param(cmd, "--os-cmd", osa.os_cmd)
    add_param(cmd, "--os-shell", osa.os_shell, True)
    add_param(cmd, "--os-pwn", osa.os_pwn, True)
    add_param(cmd, "--os-smbrelay", osa.os_smbrelay, True)
    add_param(cmd, "--os-bof", osa.os_bof, True)
    add_param(cmd, "--priv-esc", osa.priv_esc, True)
    add_param(cmd, "--msf-path", osa.msf_path)
    add_param(cmd, "--tmp-path", osa.tmp_path)
    
    # Registry options
    reg = request.registry
    add_param(cmd, "--reg-read", reg.reg_read, True)
    add_param(cmd, "--reg-add", reg.reg_add, True)
    add_param(cmd, "--reg-del", reg.reg_del, True)
    add_param(cmd, "--reg-key", reg.reg_key)
    add_param(cmd, "--reg-value", reg.reg_value)
    add_param(cmd, "--reg-data", reg.reg_data)
    add_param(cmd, "--reg-type", reg.reg_type)
    
    # General options
    gen = request.general
    add_param(cmd, "-s", gen.session)
    add_param(cmd, "-t", gen.traffic)
    add_param(cmd, "--answers", gen.answers)
    add_list_param(cmd, "--base64", gen.base64_params) if gen.base64_params else None
    add_param(cmd, "--base64-safe", gen.base64_safe, True)
    add_param(cmd, "--batch", gen.batch, True)
    add_list_param(cmd, "--binary-fields", gen.binary_fields) if gen.binary_fields else None
    add_param(cmd, "--check-internet", gen.check_internet, True)
    add_param(cmd, "--cleanup", gen.cleanup, True)
    add_param(cmd, "--crawl", gen.crawl)
    add_param(cmd, "--crawl-exclude", gen.crawl_exclude)
    add_param(cmd, "--csv-del", gen.csv_del)
    add_param(cmd, "--charset", gen.charset)
    add_param(cmd, "--dump-format", gen.dump_format.value)
    add_param(cmd, "--encoding", gen.encoding)
    add_param(cmd, "--eta", gen.eta, True)
    add_param(cmd, "--flush-session", gen.flush_session, True)
    add_param(cmd, "--forms", gen.forms, True)
    add_param(cmd, "--fresh-queries", gen.fresh_queries, True)
    add_param(cmd, "--gpage", gen.gpage)
    add_param(cmd, "--har", gen.har)
    add_param(cmd, "--hex", gen.hex, True)
    add_param(cmd, "--output-dir", gen.output_dir)
    add_param(cmd, "--parse-errors", gen.parse_errors, True)
    add_list_param(cmd, "--preprocess", gen.preprocess) if gen.preprocess else None
    add_list_param(cmd, "--postprocess", gen.postprocess) if gen.postprocess else None
    add_param(cmd, "--repair", gen.repair, True)
    add_param(cmd, "--save", gen.save_config)
    add_param(cmd, "--scope", gen.scope)
    add_param(cmd, "--skip-heuristics", gen.skip_heuristics, True)
    add_param(cmd, "--skip-waf", gen.skip_waf, True)
    add_param(cmd, "--table-prefix", gen.table_prefix)
    add_param(cmd, "--test-filter", gen.test_filter)
    add_param(cmd, "--test-skip", gen.test_skip)
    add_param(cmd, "--web-root", gen.web_root)
    add_param(cmd, "-v", gen.verbose)
    
    # Misc options
    misc = request.misc
    add_param(cmd, "-z", misc.mnemonics)
    add_param(cmd, "--alert", misc.alert)
    add_param(cmd, "--beep", misc.beep, True)
    add_param(cmd, "--dependencies", misc.dependencies, True)
    add_param(cmd, "--disable-coloring", misc.disable_coloring, True)
    add_param(cmd, "--list-tampers", misc.list_tampers, True)
    add_param(cmd, "--offline", misc.offline, True)
    add_param(cmd, "--purge", misc.purge, True)
    add_param(cmd, "--results-file", misc.results_file)
    add_param(cmd, "--shell", misc.shell, True)
    add_param(cmd, "--tmp-dir", misc.tmp_dir)
    add_param(cmd, "--unstable", misc.unstable, True)
    add_param(cmd, "--update", misc.update, True)
    add_param(cmd, "--wizard", misc.wizard, True)
    
    return cmd

@app.get("/")
async def root():
    """Root endpoint with info"""
    return {
        "name": "SQLMap Complete API",
        "version": "2.0.0",
        "description": "Full-featured FastAPI wrapper for SQLMap",
        "endpoints": {
            "health": "/health",
            "scan": "/scan",
            "request_upload": "/upload-request",
            "results": "/results",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health():
    """Health check"""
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
        raise HTTPException(status_code=503, detail=str(e))

@app.post("/scan", response_model=SQLMapResponse)
async def scan(request: CompleteSQLMapRequest):
    """Execute complete SQLMap scan with all options"""
    try:
        if not request.target.url and not request.target.direct and not request.target.requestfile:
            raise HTTPException(status_code=400, detail="Must provide url, direct connection, or request file")
        
        cmd = build_sqlmap_command(request)
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=600  # 10 minute timeout
        )
        
        output = result.stdout or ""
        if result.stderr:
            output += "\n[STDERR]\n" + result.stderr
        
        return SQLMapResponse(
            success=result.returncode == 0,
            command=" ".join(cmd),
            output=output,
            exit_code=result.returncode,
            error=None if result.returncode == 0 else f"Exit code: {result.returncode}"
        )
    
    except subprocess.TimeoutExpired:
        raise HTTPException(status_code=408, detail="Scan timed out after 10 minutes")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload-request")
async def upload_request(file: UploadFile = File(...)):
    """Upload HTTP request file"""
    try:
        contents = await file.read()
        temp_dir = Path("/tmp/sqlmap_requests")
        temp_dir.mkdir(exist_ok=True)
        
        file_path = temp_dir / file.filename
        with open(file_path, "wb") as f:
            f.write(contents)
        
        return {
            "filename": file.filename,
            "path": str(file_path),
            "size": len(contents)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/results/{result_id}")
async def get_results(result_id: str):
    """Retrieve previous scan results"""
    try:
        result_path = Path(f"/tmp/sqlmap_results/{result_id}")
        if result_path.exists():
            return FileResponse(result_path)
        else:
            raise HTTPException(status_code=404, detail="Result not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/list-tampers")
async def list_tampers():
    """List available tamper scripts"""
    try:
        result = subprocess.run(
            ["python", "-m", "sqlmap", "--list-tampers"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        lines = result.stdout.strip().split("\n")
        tampers = [line.strip() for line in lines if line.strip() and not line.startswith("[")]
        
        return {"tampers": tampers}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/check-dependencies")
async def check_dependencies():
    """Check SQLMap dependencies"""
    try:
        result = subprocess.run(
            ["python", "-m", "sqlmap", "--dependencies"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        return {
            "status": "complete",
            "output": result.stdout
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)