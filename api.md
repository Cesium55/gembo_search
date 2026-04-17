# API


## `GET /`
Проверка состояния сервиса и подключения к Elasticsearch.

Схема успешного ответа (`200`):
```json
{
  "status": "string",
  "elasticsearch": "boolean"
}
```

Пример:
```json
{
  "status": "ok",
  "elasticsearch": true
}
```

## `POST /books/`
Добавить книгу в индекс.

Тело запроса:
```json
{
  "author": "string",
  "title": "string",
  "text": "string",
  "language": "en"
}
```

Схема успешного ответа (`200`):
```json
{
  "_index": "string",
  "_id": "string",
  "_version": 1,
  "result": "created",
  "_shards": {
    "total": 1,
    "successful": 1,
    "failed": 0
  },
  "_seq_no": 0,
  "_primary_term": 1,
  "forced_refresh": true
}
```

Пояснение по полям:
- `_index`: имя индекса (по умолчанию `books`).
- `_id`: ID созданного документа.
- `_version`: версия документа в Elasticsearch.
- `result`: результат операции индексации (обычно `created`).
- `_shards`: статистика записи по шардам.
- `_seq_no`, `_primary_term`: служебные поля контроля версий Elasticsearch.
- `forced_refresh`: может отсутствовать/быть `null`, зависит от ответа Elasticsearch.

## `GET /books/search`
Полнотекстовый поиск по `author`, `title`, `text` с подсветкой фрагментов.

Query-параметры:
- `query` (обязательный)
- `fragment_size` (по умолчанию `150`)
- `number_of_fragments` (по умолчанию `3`)
- `size` (по умолчанию `10`, максимум `100`)

Схема успешного ответа (`200`):
```json
{
  "took": 3,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 1.23,
    "hits": [
      {
        "_index": "books",
        "_id": "string",
        "_score": 1.23,
        "_source": {
          "author": "string",
          "title": "string",
          "language": "en",
          "text": null
        },
        "highlight": {
          "author": ["<em>John</em> Doe"],
          "title": ["<em>War</em> and Peace"],
          "text": ["...fragment..."]
        }
      }
    ]
  }
}
```

Пояснение:
- `_source.text` в выдаче обычно `null`, потому что сервис исключает поле `text` из `_source` (`source_excludes=["text"]`).
- `highlight` может отсутствовать или содержать только часть полей (`author`, `title`, `text`), где найдены совпадения.
- `hits.total.relation` обычно `eq` или `gte`.

## `GET /books/search-by-author-title`
Поиск по сочетанию автора и названия.

Query-параметры:
- `author` (обязательный)
- `title` (обязательный)
- `size` (по умолчанию `10`, максимум `100`)

Схема ответа такая же, как у `GET /books/search`:
- `took`, `timed_out`, `_shards`, `hits.total`, `hits.max_score`, `hits.hits[]`.
- `hits.hits[].highlight` обычно отсутствует (в этом методе не запрашивается подсветка).

Минимальный пример:
```json
{
  "took": 2,
  "timed_out": false,
  "_shards": {
    "total": 1,
    "successful": 1,
    "skipped": 0,
    "failed": 0
  },
  "hits": {
    "total": {
      "value": 1,
      "relation": "eq"
    },
    "max_score": 0.91,
    "hits": [
      {
        "_index": "books",
        "_id": "string",
        "_score": 0.91,
        "_source": {
          "author": "string",
          "title": "string",
          "language": "en",
          "text": null
        }
      }
    ]
  }
}
```

## Ошибки валидации (`422`)
Для эндпоинтов с обязательными параметрами/полями FastAPI возвращает стандартную схему:
```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": ["query", "query"],
      "msg": "String should have at least 1 character",
      "input": ""
    }
  ]
}
```

