---
title: "Documents: the records in a document database"
description: "What a document is in a document database like MongoDB: a free-form record with its own unique _id, explained with index cards."
---

# Documents

## The Index Card Analogy

Think of a document like an **index card** in a library. Each card can have whatever information you want -- a person's name, their age, their favourite colour, or even a list of their pets. Unlike a spreadsheet where every row must have the same columns, each index card can be totally different!

Every card gets a **unique barcode** stamped on it (the `_id` field), so you can always find that exact card again.

## Creating Documents

```python
from pydocdb import Document

# Create a document -- it automatically gets a unique _id
alice = Document({"name": "Alice", "age": 14})
print(alice.id)

# You can also provide your own _id
bob = Document({"_id": "bob-001", "name": "Bob", "age": 13})
print(bob.id)
```

Output (your first `_id` will be a different random code):

```
66336816-48e8-4b88-b2a3-3ba8aaca3d45
bob-001
```

## Accessing Fields

```python
from pydocdb import Document

doc = Document({"_id": "alice-01", "name": "Alice", "age": 14, "address": {"city": "Paris"}})

# Get a field
print(doc.get("name"))
print(doc.get("missing"))
print(doc.get("missing", 0))  # 0 is a default of your choosing

# Get nested fields with dot notation
print(doc.get_nested("address.city"))

# Get all data as a dictionary
print(doc.to_dict())
```

Output:

```
Alice
None
0
Paris
{'_id': 'alice-01', 'name': 'Alice', 'age': 14, 'address': {'city': 'Paris'}}
```

## Key Points

- Every document gets a unique `_id` automatically (unless you provide one)
- Documents can have any fields -- no fixed schema required
- Nested fields can be accessed using dot notation
- `to_dict()` returns a copy, so modifying it won't change the original

## What's Next

One card on its own isn't much of a collection. Head to
[Collections](collections.md) to put documents in a folder and add, find,
change and remove them.
