from fastapi import FastAPI
from app.routers import documents, weighting, criteria, test_criteria, test_documents, tasks, tags


def create_app():
    app = FastAPI()

    app.include_router(documents.router)
    app.include_router(tags.router)
    app.include_router(weighting.router)
    app.include_router(criteria.router)
    app.include_router(test_criteria.router)
    app.include_router(test_documents.router)
    app.include_router(tasks.router)


    @app.get("/")
    def read_root():
        return {"message": "Welcome to Acta Backend"}

    return app


app = create_app()
