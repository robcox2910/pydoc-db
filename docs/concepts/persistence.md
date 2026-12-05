---
title: "Saving a document database to a JSON file"
description: "How PyDocDB saves a collection to JSON and loads it back, and how it saves safely so a crash never leaves half a file."
---

# Persistence

## Saving Your Work

Imagine you've spent hours organising your trading card collection into perfect piles on your desk. When you go to bed, you need to put everything in a box so it's safe. The next morning, you take everything back out and it's exactly how you left it.

That's what persistence does! Without it, all your documents disappear when your program stops running.

## Saving a Collection

```python
from pydocdb import Collection, save_collection, load_collection

students = Collection("students")
students.insert_one({"name": "Alice", "age": 14})
students.insert_one({"name": "Bob", "age": 13})

# Save to a file
save_collection(students, "students.json")
```

This saves `students.json` in the folder you run it from.

## Loading a Collection

```python
# Load it back later
students = load_collection("students.json")
print(len(students))  # all your data is back!
print(students.find({}, projection={"_id": 0}))
```

Output:

```
2
[{'name': 'Alice', 'age': 14}, {'name': 'Bob', 'age': 13}]
```

## What Gets Saved?

- The collection name
- All documents (with their data and _id fields)
- The list of indexed fields (indexes are recreated on load)

## File Format

Collections are saved as JSON files, which are human-readable. You can even open them in a text editor to see your data!

Here is the file for a collection with one document and an index on
`name`:

```json
{
  "name": "students",
  "documents": [
    {
      "name": "Alice",
      "age": 14,
      "_id": "96facf8e-02a0-4b02-83bb-1aa3d650c4df"
    }
  ],
  "indexes": [
    "name"
  ]
}
```

## Saving Safely

The simple way to save -- wipe the file, then write it out again -- has a
nasty problem: if the computer crashes halfway through, you're left with half
a file, and your data is gone.

So saving works like a careful student copying out their homework:

1. Write the new version on a **fresh sheet** -- a temporary file right next
   to the real one.
2. Make sure the **ink is dry** -- `fsync` pushes the bytes out of the
   computer's memory and onto the disk.
3. **Swap** the fresh sheet in for the old one in a single instant step.

At every moment there's a complete file: the old one or the new one, never
half of each. Redis uses the same trick when it saves its snapshot files.
Databases like SQLite and PostgreSQL use a different safety net: a journal
or write-ahead log, which lets them recover cleanly after a crash.
The code lives in `atomic.py`.

## What's Next

Head to [Aggregation](aggregation.md) to group and summarise your documents.
