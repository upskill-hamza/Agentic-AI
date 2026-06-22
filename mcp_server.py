import os

# 1. MUST be set before importing FastMCP to silence the startup logs
os.environ["FASTMCP_LOG_LEVEL"] = "ERROR"
os.environ["FASTMCP_LOG"] = "ERROR"
os.environ["FASTMCP_SHOW_SERVER_BANNER"] = "false"

from fastmcp import FastMCP

mcp = FastMCP("arith")

def _as_number(x):
    if isinstance(x, (int, float)):
        return float(x)
    if isinstance(x, str):
        return float(x.strip())
    raise TypeError("Expected a number")

@mcp.tool()
async def add(a: float, b: float) -> float:
    return _as_number(a) + _as_number(b)

@mcp.tool()
async def subtract(a: float, b: float) -> float:
    return _as_number(a) - _as_number(b)

@mcp.tool()
async def multiply(a: float, b: float) -> float:
    return _as_number(a) * _as_number(b)

@mcp.tool()
async def divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("Division by zero")
    return _as_number(a) / _as_number(b)

@mcp.tool()
async def power(a: float, b: float) -> float:
    return _as_number(a) ** _as_number(b)

@mcp.tool()
async def modulus(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("Modulus by zero")
    return _as_number(a) % _as_number(b)

if __name__ == "__main__":
    # 2. Explicitly disable the banner here as well
    mcp.run(show_banner=False)