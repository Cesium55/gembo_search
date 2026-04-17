from fastapi import APIRouter, Query, Request

from app.books.manager import BooksManager
from app.books.schemas import (
    BookCreateResponseSchema,
    BookCreateSchema,
    BookSearchResponseSchema,
)

router = APIRouter(prefix="/books", tags=["books"])


@router.post("/", response_model=BookCreateResponseSchema)
async def add_book(
    book: BookCreateSchema, request: Request
) -> BookCreateResponseSchema:
    manager = BooksManager(es=request.app.state.es)
    return await manager.add_book(book=book)


@router.get("/search", response_model=BookSearchResponseSchema)
async def search_books(
    request: Request,
    query: str = Query(..., min_length=1),
    fragment_size: int = Query(default=150, ge=1),
    number_of_fragments: int = Query(default=3, ge=1),
    size: int = Query(default=10, ge=1, le=100),
) -> BookSearchResponseSchema:
    manager = BooksManager(es=request.app.state.es)
    return await manager.search_by_query(
        query=query,
        fragment_size=fragment_size,
        number_of_fragments=number_of_fragments,
        size=size,
    )


@router.get("/search-by-author-title", response_model=BookSearchResponseSchema)
async def search_books_by_author_title(
    request: Request,
    author: str = Query(..., min_length=1),
    title: str = Query(..., min_length=1),
    size: int = Query(default=10, ge=1, le=100),
) -> BookSearchResponseSchema:
    manager = BooksManager(es=request.app.state.es)
    return await manager.search_by_author_and_title(
        author=author,
        title=title,
        size=size,
    )
