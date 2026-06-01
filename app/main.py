from fastapi import FastAPI

from app.api.departments import router

app = FastAPI(
    title="Organization Structure API"
)

app.include_router(router)


@app.get("/")
def root():
    return {
        "status": "ok"
    }