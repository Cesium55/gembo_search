from elasticsearch import AsyncElasticsearch

from app.books.schemas import (
    BookCreateResponseSchema,
    BookCreateSchema,
    BookSearchResponseSchema,
)


class BooksManager:
    def __init__(self, es: AsyncElasticsearch, index_name: str = "books"):
        self.es = es
        self.index_name = index_name

    async def ensure_index(self) -> None:
        if await self.es.indices.exists(index=self.index_name):
            return

        await self.es.indices.create(
            index=self.index_name,
            mappings={
                "properties": {
                    "author": {"type": "text"},
                    "title": {"type": "text"},
                    "text": {"type": "text"},
                    "language": {"type": "keyword"},
                }
            },
        )

    async def add_book(self, book: BookCreateSchema) -> BookCreateResponseSchema:
        response = await self.es.index(
            index=self.index_name,
            document=book.model_dump(),
            refresh=True,
        )
        return BookCreateResponseSchema.model_validate(self._response_to_dict(response))

    async def search_by_query(
        self,
        query: str,
        fragment_size: int,
        number_of_fragments: int,
        size: int = 10,
    ) -> BookSearchResponseSchema:
        response = await self.es.search(
            index=self.index_name,
            size=size,
            source_excludes=["text"],
            query={
                "multi_match": {
                    "query": query,
                    "fields": ["author", "title", "text"],
                }
            },
            highlight={
                "fields": {
                    "author": {
                        "fragment_size": fragment_size,
                        "number_of_fragments": number_of_fragments,
                    },
                    "title": {
                        "fragment_size": fragment_size,
                        "number_of_fragments": number_of_fragments,
                    },
                    "text": {
                        "fragment_size": fragment_size,
                        "number_of_fragments": number_of_fragments,
                    },
                }
            },
        )
        return BookSearchResponseSchema.model_validate(self._response_to_dict(response))

    async def search_by_author_and_title(
        self,
        author: str,
        title: str,
        size: int = 10,
    ) -> BookSearchResponseSchema:
        response = await self.es.search(
            index=self.index_name,
            size=size,
            source_excludes=["text"],
            query={
                "bool": {
                    "must": [
                        {"match": {"author": author}},
                        {"match": {"title": title}},
                    ]
                }
            },
        )
        return BookSearchResponseSchema.model_validate(self._response_to_dict(response))

    def _response_to_dict(self, response: object) -> dict:
        body = getattr(response, "body", response)
        if isinstance(body, dict):
            return body
        return dict(body)
