---
title: "A MongoDB-style query language in Python"
description: "How query operators like $eq, $gt, $in, $and and $or describe the documents you want, explained with a librarian search."
---

# Query Language

## The Librarian Search Analogy

Imagine telling a librarian what kind of book you want. You might say:

- "I want a book that costs EXACTLY $10" -- that's `$eq`
- "I want a book with MORE THAN 200 pages" -- that's `$gt`
- "I want a book that is NOT science fiction" -- that's `$ne`

PyDocDB's query language lets you express these kinds of searches using special operators.

## Comparison Operators

| Operator | Meaning | Example |
|----------|---------|---------|
| `$eq` | Equals | `{"age": {"$eq": 14}}` |
| `$ne` | Not equals | `{"name": {"$ne": "Bob"}}` |
| `$gt` | Greater than | `{"age": {"$gt": 13}}` |
| `$gte` | Greater than or equal | `{"age": {"$gte": 13}}` |
| `$lt` | Less than | `{"price": {"$lt": 100}}` |
| `$lte` | Less than or equal | `{"price": {"$lte": 100}}` |
| `$in` | In a list | `{"color": {"$in": ["red", "blue"]}}` |
| `$exists` | Field exists | `{"email": {"$exists": True}}` |

## Shorthand Equality

Writing `{"name": "Alice"}` is the same as `{"name": {"$eq": "Alice"}}`.

## Logical Operators

```python
# AND -- all conditions must be true
{"$and": [{"age": {"$gte": 13}}, {"age": {"$lte": 19}}]}

# OR -- at least one condition must be true
{"$or": [{"name": "Alice"}, {"name": "Bob"}]}

# NOT -- the condition must NOT be true
{"$not": {"name": "Charlie"}}
```

This top-level `$not` is PyDocDB's own shape. In MongoDB, `$not` goes inside a field's condition, like `{"age": {"$not": {"$gt": 13}}}`, and the top-level version is `$nor`, like `{"$nor": [{"name": "Charlie"}]}`.

## Combining Operators

You can combine multiple operators on the same field:

```python
# Age between 13 and 19
{"age": {"$gte": 13, "$lte": 19}}
```

## Try It

Here are some of these queries on a real collection. The projection
`{"name": 1, "_id": 0}` asks for just the names (see
[Projection](projection.md)).

```python
from pydocdb import Collection

students = Collection("students")
students.insert_many([
    {"name": "Alice", "age": 14},
    {"name": "Bob", "age": 13},
    {"name": "Charlie", "age": 15},
])

teens_13_to_14 = students.find({"age": {"$gte": 13, "$lte": 14}}, projection={"name": 1, "_id": 0})
print(teens_13_to_14)

alice_or_bob = students.find({"$or": [{"name": "Alice"}, {"name": "Bob"}]}, projection={"name": 1, "_id": 0})
print(alice_or_bob)

not_bob = students.find({"$not": {"name": "Bob"}}, projection={"name": 1, "_id": 0})
print(not_bob)
```

Output:

```
[{'name': 'Alice'}, {'name': 'Bob'}]
[{'name': 'Alice'}, {'name': 'Bob'}]
[{'name': 'Alice'}, {'name': 'Charlie'}]
```

## What's Next

Head to [Nested Field Access](nested.md) to search inside documents that
hold other documents.
