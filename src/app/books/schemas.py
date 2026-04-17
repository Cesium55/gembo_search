from pydantic import BaseModel, ConfigDict, Field


class BookCreateSchema(BaseModel):
    author: str = Field(min_length=1)
    title: str = Field(min_length=1)
    text: str = Field(min_length=1)
    language: str = Field(default="en", min_length=1)


class ElasticSchemaBase(BaseModel):
    model_config = ConfigDict(populate_by_name=True)


class BookSearchSourceSchema(BaseModel):
    author: str
    title: str
    language: str
    text: str | None = None


class ElasticShardsSchema(ElasticSchemaBase):
    total: int
    successful: int
    skipped: int = 0
    failed: int


class ElasticIndexShardsSchema(ElasticSchemaBase):
    total: int
    successful: int
    failed: int


class ElasticSearchTotalSchema(BaseModel):
    value: int
    relation: str


class ElasticSearchHitSchema(ElasticSchemaBase):
    index: str = Field(alias="_index")
    id: str = Field(alias="_id")
    score: float | None = Field(default=None, alias="_score")
    source: BookSearchSourceSchema = Field(alias="_source")
    highlight: dict[str, list[str]] | None = None


class ElasticSearchHitsSchema(BaseModel):
    total: ElasticSearchTotalSchema
    max_score: float | None = None
    hits: list[ElasticSearchHitSchema]


class BookSearchResponseSchema(ElasticSchemaBase):
    took: int
    timed_out: bool
    shards: ElasticShardsSchema = Field(alias="_shards")
    hits: ElasticSearchHitsSchema


class BookCreateResponseSchema(ElasticSchemaBase):
    index: str = Field(alias="_index")
    id: str = Field(alias="_id")
    version: int = Field(alias="_version")
    result: str
    shards: ElasticIndexShardsSchema = Field(alias="_shards")
    seq_no: int = Field(alias="_seq_no")
    primary_term: int = Field(alias="_primary_term")
    forced_refresh: bool | None = None
