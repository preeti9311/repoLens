
from repolens.tools import mcp

app = mcp.http_app(
    path="/mcp",
    stateless_http=True
)
