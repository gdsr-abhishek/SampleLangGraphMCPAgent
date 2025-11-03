from mcp.server.fastmcp import FastMCP

# --- 1. Initialize the MCP Server ---
mcp = FastMCP(
    name="Basic Calculator Tools",
    instructions="A set of fundamental tools for performing basic arithmetic operations."
)

# --- 2. Define the MCP Tools ---

@mcp.tool()
def add(a: float, b: float) -> float:
    """
    Adds two numbers and returns the sum.
    
    :param a: The first number.
    :param b: The second number.
    :return: The sum of a and b.
    """
    print(f"Executing tool: add({a}, {b})")
    return a + b

@mcp.tool()
def subtract(a: float, b: float) -> float:
    """
    Subtracts the second number from the first.
    
    :param a: The number to subtract from (minuend).
    :param b: The number to subtract (subtrahend).
    :return: The difference (a - b).
    """
    print(f"Executing tool: subtract({a}, {b})")
    return a - b

@mcp.tool()
def multiply(a: float, b: float) -> float:
    """
    Multiplies two numbers and returns the product.
    
    :param a: The first factor.
    :param b: The second factor.
    :return: The product of a and b.
    """
    print(f"Executing tool: multiply({a}, {b})")
    return a * b

@mcp.tool()
def divide(a: float, b: float) -> float:
    """
    Divides the first number by the second. Handles division by zero gracefully.
    
    :param a: The numerator (dividend).
    :param b: The denominator (divisor).
    :return: The quotient (a / b).
    :raises ValueError: If division by zero is attempted.
    """
    print(f"Executing tool: divide({a}, {b})")
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    return a / b

# --- 3. Run the Server with Streamable HTTP Transport ---
if __name__ == "__main__":
    print("Starting Basic Math MCP Server with Streamable HTTP transport...")
    # This command uses the streamable-http transport, typically on port 8000.
    mcp.run(transport="streamable-http")