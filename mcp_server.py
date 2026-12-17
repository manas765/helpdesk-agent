import os, psycopg
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("hr-db")

def one(sql, args):
    with psycopg.connect(os.environ["DATABASE_URL"]) as c:
        return c.execute(sql, args).fetchone()

@mcp.tool()
def get_leave_balance(employee_id: str) -> str:
    """Remaining leave days for an employee, e.g. E102."""
    r = one("SELECT name, leave_total-leave_used FROM employees WHERE id=%s", (employee_id.upper(),))
    return f"{r[0]} has {r[1]} leave days left." if r else "Employee not found."

@mcp.tool()
def create_ticket(employee_id: str, issue: str) -> str:
    """Create a mock IT/HR ticket. Only use when the user asks for one."""
    r = one("INSERT INTO tickets(employee_id,issue) VALUES(%s,%s) RETURNING id", (employee_id.upper(), issue))
    return f"Created ticket #{r[0]}."

if __name__ == "__main__":
    mcp.run()