---
title: "Build your own document database in Python"
description: "A document database built from scratch in Python, like a tiny MongoDB: collections, a query language, projection, indexes, saving to disk and aggregation."
---

# PyDocDB: Build your own document database in Python

Picture a filing cabinet full of index cards, where every card can hold
different facts. PyDocDB is a small document database, like a tiny MongoDB,
that stores data the same way: each record is a free-form card (a document)
filed in a folder (a collection), and you find cards by describing what's on
them.

## What You'll Learn

- How a document database stores records that don't all have the same fields
- How to add, find, change and remove documents in a collection
- How a query language describes the documents you want, including fields
  inside other fields
- How projection picks which fields you get back, and how an index makes
  searches faster
- How to save a collection to a file safely, and group and summarise
  documents with an aggregation pipeline

## Where to Start

1. Build one yourself first: the [step-by-step tutorial](tutorial.md) has
   you write a tiny document database, with query documents, dotted paths,
   updates and saving to a file, in about 70 lines of plain Python.
2. Then read [Documents](concepts/documents.md), the first concept page, to
   see how PyDocDB does it.
3. Follow the menu in order. Each page ends with a "What's Next" link to
   the next one.

## Install

You need Python 3.14 or newer. Install PyDocDB with pip, Python's package
installer:

```bash
pip install fromscratch-pydocdb
```

Then try it in Python:

```python
from pydocdb import Collection

# Create a collection (like labelling a new folder)
students = Collection("students")

# Add some documents (like filing index cards)
students.insert_one({"name": "Alice", "age": 14, "grade": "9th"})
students.insert_one({"name": "Bob", "age": 13, "hobby": "chess"})

# Find documents (like searching through the folder)
teenagers = students.find({"age": {"$gte": 13}})
print([student["name"] for student in teenagers])
```

Output:

```
['Alice', 'Bob']
```

Or get the whole series at once with `pip install fromscratch-pystack`. To
read the code or run the tests, clone it from
[GitHub](https://github.com/robcox2910/pydoc-db) and install
[uv](https://docs.astral.sh/uv/getting-started/installation/), a tool that
installs and runs Python projects.

## The Filing Cabinet Analogy

Imagine a **filing cabinet** in a school office. It has folders labelled "Students," "Teachers," and "Classes." Each folder holds index cards with information about people or things.

Here's the key difference from a regular spreadsheet: **every index card can be different!**

- Alice's card might have: name, age, favorite_color
- Bob's card might have: name, age, hobby, pet_name
- Charlie's card might have: name, grade, allergies

In a spreadsheet (like a SQL database), every row MUST have the same columns. But in a document store, each "row" (document) can have whatever fields it wants. This flexibility is what makes document stores so powerful!

## What Is PyDocDB?

PyDocDB is an **educational document store** -- a database that stores JSON-like documents without requiring a fixed schema. It's inspired by real-world databases like MongoDB.

A few words you'll meet along the way:

- **JSON** (JavaScript Object Notation) is a common way to write data as text, with names and values in curly brackets, like `{"name": "Alice", "age": 14}`. A Python dictionary looks almost the same.
- A **schema** is a fixed list of the fields every record must have. A document store doesn't need one.

## Our Building Blocks

| Concept | Real-World Analogy | What It Does |
|------|---------------|----------------|
| [Documents](concepts/documents.md) | An index card | One record, with its own unique `_id` |
| [Collections](concepts/collections.md) | A folder of cards | Adding, finding, changing and removing documents |
| [Query Language](concepts/queries.md) | Asking a librarian | Operators like `$gt`, `$in` and `$or` |
| [Nested Field Access](concepts/nested.md) | The address on an envelope | Reaching inside documents with dot notation |
| [Projection](concepts/projection.md) | Reading only the headline | Choosing which fields come back |
| [Indexing](concepts/indexing.md) | The index at the back of a book | Jumping straight to matching documents |
| [Persistence](concepts/persistence.md) | Packing your cards in a box | Saving to a JSON file safely, and loading it back |
| [Aggregation](concepts/aggregation.md) | Sorting and counting your cards | Pipelines that filter, group, sort and count |

This project is part of the [From scratch in Python](https://robcox2910.github.io/) series.
