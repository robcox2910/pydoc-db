---
title: "Projection: choosing which fields come back"
description: "How a projection includes or excludes fields from query results, and why one projection can't mix the two."
---

# Projection

## The "Reading Only the Headline" Analogy

When you open a newspaper, you don't always read every word of every article. Sometimes you just scan the **headlines** to find what interests you. Projection works the same way -- it lets you choose which fields to see and which to skip.

## Include Mode and Exclude Mode

A projection is a dictionary of field names. A `1` means "include this
field" and a `0` means "leave it out".

- **Include mode** lists exactly the fields you want.
- **Exclude mode** lists the fields to hide, and you get everything else.

## The _id Field

The `_id` field is special -- it comes along in include mode unless you
switch it off with `"_id": 0`.

## Try It

```python
from pydocdb import Collection

students = Collection("students")
students.insert_many([
    {"name": "Alice", "age": 14, "password": "pikachu"},
    {"name": "Bob", "age": 13, "password": "eevee"},
])

# Include mode: only name and age (plus _id, which comes along by default)
print(students.find({"age": {"$gt": 13}}, projection={"name": 1, "age": 1}))

# Exclude mode: everything EXCEPT the password (and here, the _id too)
print(students.find({}, projection={"password": 0, "_id": 0}))

# Include mode with _id switched off
print(students.find({}, projection={"name": 1, "_id": 0}))
```

Output (your `_id` will be a different random code):

```
[{'_id': '3f008705-5d5b-41ab-9cda-43df93d350fd', 'name': 'Alice', 'age': 14}]
[{'name': 'Alice', 'age': 14}, {'name': 'Bob', 'age': 13}]
[{'name': 'Alice'}, {'name': 'Bob'}]
```

## One Mode at a Time

A projection is either a list of fields to show or a list of fields to
hide. Asking for both at once makes no sense ("show me only the name, and
hide the password" leaves PyDocDB guessing about every other field), so
PyDocDB stops with an `InvalidProjectionError`, the same way MongoDB
does. `_id` is the one field you may switch off (or on) in either mode.

```python
from pydocdb import Collection, InvalidProjectionError

students = Collection("students")
students.insert_one({"name": "Alice", "age": 14, "password": "pikachu"})

try:
    students.find({}, projection={"name": 1, "password": 0})
except InvalidProjectionError as err:
    print(err)

# _id: 0 alongside 1s is fine
print(students.find({}, projection={"name": 1, "_id": 0}))
```

Output:

```
Cannot mix include (1) and exclude (0) in one projection: 'password' is 0 but 'name' is 1 (only '_id' may differ)
[{'name': 'Alice'}]
```

`InvalidProjectionError` is a kind of `InvalidQueryError`, so code that
already catches bad queries catches this too.

## Rules

1. Use either 1s (include) or 0s (exclude) in one projection, not both.
   `_id` is the exception. Mixing them raises `InvalidProjectionError`,
   even if no documents match.
2. An empty projection `{}` returns all fields
3. `_id` is included by default in include mode

## What's Next

Head to [Indexing](indexing.md) to make searches faster.
