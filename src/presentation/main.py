from fastapi import FastAPI
from contextlib import asynccontextmanager
import asyncio

from presentation.dependencies import init_dependencies

from presentation.auth.router import router as auth_router
from presentation.projects.router import router as project_router

from presentation.exception_handlers import setup_exception_handlers

from infrastructure.broker.local_broker import QueueMessageBroker

broker = QueueMessageBroker()

@asynccontextmanager
async def lifespan(app: FastAPI):
    worker_task = asyncio.create_task(broker.start_worker())

    yield
    container = getattr(app.state, "dishka_container", None)
    if container is not None:
        await container.close()

    worker_task.cancel()

app = FastAPI(title="TeamUp endpoint",
              prefix="/api/v1",
              lifespan=lifespan)

init_dependencies(app)

setup_exception_handlers(app)
app.include_router(auth_router)
app.include_router(project_router)

@app.get("/")
def health_check():
    return {"message": "I am alive. Welcome to the app!"}