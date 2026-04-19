from fastapi import FastAPI

app = FastAPI(title="小红书内容分析器")

@app.get("/health")
def health():
    return {"status": "ok"}
