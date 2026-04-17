from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from basic_utils.logger import get_logger
from contextlib import asynccontextmanager
from basic_utils.config import settings
from prometheus_fastapi_instrumentator import Instrumentator
from middleware.timing import TimingMiddleware
from elasticsearch import AsyncElasticsearch
from app.books.router import router as books_router
from app.books.manager import BooksManager
import asyncio


logger = get_logger("main")


es: AsyncElasticsearch | None = None

async def es_conn(time_gap=5):
    global es

    es = AsyncElasticsearch(
        settings.elastic_url,
        request_timeout=time_gap,
        retry_on_timeout=True,
    )
    


    while not await es.ping():
        logger.warning("Elasticsearch startup connection error")
        await asyncio.sleep(time_gap)

    logger.info("Elasticsearch connected")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    global es
    try:
        await es_conn()
        app.state.es = es
        books_manager = BooksManager(es=es)
        await books_manager.ensure_index()
    except Exception as e:
        logger.error(e)
    yield

    await es.close()

app = FastAPI(title=settings.app_name,
    description=settings.app_name,
    version=settings.app_version,
    debug=settings.debug,
    lifespan=lifespan,
    root_path=settings.root_path
)

app.add_middleware(TimingMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=settings.cors_allow_credentials,
    allow_methods=settings.allowed_methods,
    allow_headers=settings.allowed_headers,
)

app.include_router(books_router)

Instrumentator().instrument(app).expose(app)

@app.get("/")
async def index():
    logger.info("index called")

    return {
        "status": "ok",
        "elasticsearch": await es.ping()
    }
