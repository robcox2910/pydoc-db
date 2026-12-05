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

## Rules

1. Use either 1s (include) or 0s (exclude) in one projection, not both
   (`_id` is the exception). If you do mix them, PyDocDB uses include mode
   and ignores the 0s.
2. An empty projection `{}` returns all fields
3. `_id` is included by default in include mode

## Next Up

Head to [Indexing](indexing.md) to make searches faster.
