"""
算命大师 — 生产服务器
同时提供：静态前端 + API 代理到后端
"""
import asyncio, urllib.request, urllib.error
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response
from pathlib import Path

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

BACKEND = "http://127.0.0.1:8001"

@app.api_route("/api/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_api(request: Request, path: str):
    body = await request.body()
    url = f"{BACKEND}/api/{path}"
    if request.query_params:
        url += f"?{request.query_params}"
    def _call():
        try:
            req = urllib.request.Request(url, data=body, method=request.method)
            req.add_header("Content-Type", "application/json")
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read(), resp.status, dict(resp.headers)
        except urllib.error.HTTPError as e:
            return e.read(), e.code, dict(e.headers)
        except Exception as e:
            return str(e).encode(), 502, {}
    content, status, headers = await asyncio.to_thread(_call)
    return Response(content=content, status_code=status, headers={k:v for k,v in headers.items() if k.lower() not in ("transfer-encoding","content-encoding")})

# 静态文件 — 加 no-cache
FRONTEND = Path(__file__).parent.parent / "frontend" / "dist"
from starlette.staticfiles import StaticFiles as SF
import starlette.responses as sr

class NoCacheStaticFiles(SF):
    async def get_response(self, path: str, scope):
        resp = await super().get_response(path, scope)
        resp.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        return resp

app.mount("/assets", NoCacheStaticFiles(directory=FRONTEND / "assets"), name="assets")

@app.get("/{full_path:path}")
async def serve_frontend(full_path: str = ""):
    file_path = FRONTEND / (full_path or "index.html")
    if file_path.is_file():
        return FileResponse(file_path)
    return FileResponse(FRONTEND / "index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("serve:app", host="0.0.0.0", port=8080)
