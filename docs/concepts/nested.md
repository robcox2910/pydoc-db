---
title: "Nested fields and dot notation in a document database"
description: "How dot notation like address.city reaches inside documents that hold other documents, in queries and lookups."
---

# Nested Field Access (Dot Notation)

## The Address Inside an Envelope Analogy

Imagine you receive a letter. The envelope has an address on it, but the address itself has parts: street, city, and country. To tell someone the city, you'd say: "Look at the address, then find the city part."

In PyDocDB, dot notation works the same way. If a document has nested data like:

```python
{
    "name": "Alice",
    "address": {
        "street": "123 Main St",
        "city": "Paris",
        "country": "France"
    }
}
```

You can access the city with `"address.city"` -- "look inside address, then get city."

## Using Dot Notation

### In Queries

```python
from pydocdb import Collection

students = Collection("students")
students.insert_many([
    {"name": "Alice", "age": 14, "address": {"city": "Paris", "country": "France"}},
    {"name": "Bob", "age": 13, "address": {"city": "Lyon", "country": "France"}},
    {"name": "Chen", "age": 15, "address": {"city": "London", "country": "UK"}},
])

# Find everyone who lives in Paris
print(students.find({"address.city": "Paris"}, projection={"name": 1, "_id": 0}))

# Find everyone in France with age > 13
print(students.find(
    {"address.country": "France", "age": {"$gt": 13}},
    projection={"name": 1, "_id": 0},
))
```

Output:

```
[{'name': 'Alice'}]
[{'name': 'Alice'}]
```

Bob lives in France too, but he is 13, so the second search leaves him out.

### Deeply Nested Access

Dot notation works at any depth:

```python
from pydocdb import Document

doc = Document({
    "school": {
        "address": {
            "city": "London"
        }
    }
})

print(doc.get_nested("school.address.city"))
```

Output:

```
London
```

### Missing Fields

If any part of the path doesn't exist, you get `None` back (no errors!):

```python
# Carrying on from above
doc = Document({"name": "Alice"})
print(doc.get_nested("address.city"))  # address doesn't exist
```

Output:

```
None
```

## What's Next

Head to [Projection](projection.md) to choose which fields you get back.
