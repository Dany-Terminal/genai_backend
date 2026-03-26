from fastapi import FastAPI
from api.routes import router

from database.db import engine, Base

import models.job
import models.resume

app = FastAPI(title="Multi-Agent Recruitment Backend")

# Create SQL tables
Base.metadata.create_all(bind=engine)

# Register API routes
app.include_router(router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
