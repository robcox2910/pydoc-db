---
title: "Build your own document database in Python, step by step"
description: "A hands-on tutorial: build a tiny document database in about 70 lines of plain Python, with collections, generated ids, MongoDB-style query documents, dotted paths into nested fields, updates and saving to a file."
---

# Build your own document database, step by step

In this tutorial you'll write a tiny document database from nothing, in
about 70 lines of plain Python. No libraries, nothing to install: just
Python 3.10 or newer and a text editor.

Think of the filing cabinet from the [home page](index.md). A collection
is a labelled folder, and each document is an index card in it. Every card
can have different things written on it, and every card gets its own
barcode, the `_id`, so you can always tell two cards apart. Your folder
will hold trading cards, and you'll ask it questions the way MongoDB does,
by handing it a little document that describes what you want:
`{"type": "Fire"}`, or `{"power": {"$gt": 50}}` for "power greater than
50". PyDocDB, the full project these docs describe, is the grown-up
version of what you're about to write.

Make a new file called `tiny_docdb.py` and build it up as you go.

## Step 1: A Folder of Index Cards

A document is just a Python dictionary, and it can hold other dictionaries
inside it, like a card with a little box for the trainer's details. A
collection keeps its documents in a list, in the order they were filed.

Every new document gets an `_id` made from the collection's name and a
counter, so the first card is `cards-1`, the next is `cards-2`, and so on.
The `{"_id": ..., **doc}` line makes a new dictionary with the `_id` first
and then everything from the card you passed in, so the card you're
holding isn't changed. Put the three imports at the top of the file too;
you'll use them in later steps.

```python
import json
import operator
from pathlib import Path
```

```python
class Collection:
    """A named folder of documents, each one stamped with its own _id."""

    def __init__(self, name):
        self.name = name
        self.documents = []
        self.next_id = 1

    def insert(self, doc):
        """File a copy of the document under a new _id and return the _id."""
        doc = {"_id": f"{self.name}-{self.next_id}", **doc}
        self.next_id += 1
        self.documents.append(doc)
        return doc["_id"]
```

File five cards. Look at how different they are: Vulpix has a nickname,
and Growlithe has no trainer at all. A document database is happy with
that, where a table would want every row to have the same columns.

```python
cards = Collection("cards")
cards.insert({"name": "Pikachu", "type": "Electric", "power": 55,
              "trainer": {"name": "Ash", "town": "Pallet"}})
cards.insert({"name": "Charmander", "type": "Fire", "power": 52,
              "trainer": {"name": "Ash", "town": "Pallet"}})
cards.insert({"name": "Vulpix", "type": "Fire", "power": 50, "nickname": "Foxy",
              "trainer": {"name": "Brock", "town": "Pewter"}})
cards.insert({"name": "Onix", "type": "Rock", "power": 45,
              "trainer": {"name": "Brock", "town": "Pewter"}})
print(cards.insert({"name": "Growlithe", "type": "Fire", "power": 70}))
print(cards.documents[2])
```

```text
cards-5
{'_id': 'cards-3', 'name': 'Vulpix', 'type': 'Fire', 'power': 50, 'nickname': 'Foxy', 'trainer': {'name': 'Brock', 'town': 'Pewter'}}
```

MongoDB stamps an `_id` on every document too. Its ids are called
ObjectIds, and they start with a timestamp instead of coming from a
counter.

## Step 2: Follow a Dotted Path

To ask which town a card's trainer lives in, you need to look inside
`trainer` and then find `town`. Document databases write that as one
string with a dot in it, `"trainer.town"`, like an address that says
"look in here, then in there".

`get_path` splits the string at the dots and steps down one level at a
time. If a step is missing, it gives back `None` instead of crashing,
because a card that has no trainer simply has no trainer's town. Add this
function above the class:

```python
def get_path(doc, path):
    """Follow a dotted path like "trainer.town" into nested documents."""
    value = doc
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value
```

Try it on Vulpix, then on Growlithe:

```python
vulpix = cards.documents[2]
print(get_path(vulpix, "trainer.town"))
print(get_path(vulpix, "trainer.age"))
print(get_path(cards.documents[4], "trainer.town"))
```

```text
Pewter
None
None
```

## Step 3: Ask With a Query Document

A query is a document too. Each key is a path to look at, and each value
says what you want to find there. A plain value like `"Fire"` means
"equal to this". A dictionary of operators like `{"$gt": 50}` means
"greater than 50", and you can put more than one operator in it, so
`{"$gte": 50, "$lte": 60}` means "from 50 to 60". These are the same
operator names MongoDB uses.

Python's `operator` module already has a function for each comparison
(`operator.gt(70, 50)` is the same as `70 > 50`), so a small dictionary
turns each `$` name into the function that does the work:

```python
OPERATORS = {
    "$eq": operator.eq,
    "$gt": operator.gt,
    "$gte": operator.ge,
    "$lt": operator.lt,
    "$lte": operator.le,
}
```

`matches` checks one document against a whole query. It turns a plain
value into `{"$eq": value}` so that both kinds of condition go through the
same loop, and a card has to pass every condition to match. A card that
doesn't have the field at all never matches, so Growlithe can't sneak into
a search on `trainer.town`. Add it under `get_path`:

```python
def matches(doc, query):
    """Return True if the document passes every condition in the query."""
    for path, condition in query.items():
        value = get_path(doc, path)
        if not isinstance(condition, dict):
            condition = {"$eq": condition}
        for name, target in condition.items():
            if value is None or not OPERATORS[name](value, target):
                return False
    return True
```

Now `find` is one line: keep every document that matches. With no query
at all you get every document back. Add it to the class:

<!-- fmt:off -->
```python
    def find(self, query=None):
        """Return every document that matches the query (all of them if there's none)."""
        return [doc for doc in self.documents if matches(doc, query or {})]
```
<!-- fmt:on -->

Ask some questions:

```python
print([card["name"] for card in cards.find({"type": "Fire"})])
print([card["name"] for card in cards.find({"type": "Fire", "power": {"$gt": 50}})])
print([card["name"] for card in cards.find({"trainer.town": "Pewter"})])
print(len(cards.find()))
```

```text
['Charmander', 'Vulpix', 'Growlithe']
['Charmander', 'Growlithe']
['Vulpix', 'Onix']
5
```

Vulpix is a Fire card, but its power is exactly 50, so it fails the
"greater than 50" test.

## Step 4: Change Your Cards

To update, find the matching cards and copy the changes into each one.
Fields that are already there get the new value, and new fields are
added. `update` tells you how many cards it changed, so you can see
whether the query found anything:

<!-- fmt:off -->
```python
    def update(self, query, changes):
        """Copy the changes into every matching document and return how many changed."""
        found = self.find(query)
        for doc in found:
            doc.update(changes)
        return len(found)
```
<!-- fmt:on -->

This works because `find` hands back the very same dictionaries that sit
in the collection, so changing one changes the card in the folder. Give
everyone from Pewter a badge:

```python
print(cards.update({"trainer.town": "Pewter"}, {"badge": "Boulder"}))
print(cards.find({"badge": "Boulder"})[1])
```

```text
2
{'_id': 'cards-4', 'name': 'Onix', 'type': 'Rock', 'power': 45, 'trainer': {'name': 'Brock', 'town': 'Pewter'}, 'badge': 'Boulder'}
```

In MongoDB you'd wrap the changes in `$set`, as in
`{"$set": {"badge": "Boulder"}}`. Your version sets top-level fields only,
so it can't reach inside `trainer` to change the town.

## Step 5: Put the Cards in a Box

Everything so far lives in memory, so it all vanishes when the program
stops. To keep it, `save` writes each document as one line of JSON, and
`load` reads the lines back in. One JSON document per line is a common
format called JSON Lines, and you can open the file in any text editor to
read your cards.

`load` also has to set the counter again, or the next new card would be
`cards-1` all over again. This tiny version never deletes anything, so the
cards are numbered with no gaps, and the next number is one more than the
number of cards. Add both methods to the class:

<!-- fmt:off -->
```python
    def save(self, path):
        """Write every document to a file, one line of JSON each."""
        with Path(path).open("w") as file:
            for doc in self.documents:
                file.write(json.dumps(doc) + "\n")

    def load(self, path):
        """Read the documents back from a file written by save."""
        with Path(path).open() as file:
            self.documents = [json.loads(line) for line in file]
        self.next_id = len(self.documents) + 1
```
<!-- fmt:on -->

Save the folder, load it into a brand-new collection, and check that
nothing went missing:

```python
cards.save("cards.jsonl")
print(Path("cards.jsonl").read_text().splitlines()[0])
box = Collection("cards")
box.load("cards.jsonl")
print(len(box.documents), box.next_id)
print(box.find({"badge": "Boulder"}) == cards.find({"badge": "Boulder"}))
```

```text
{"_id": "cards-1", "name": "Pikachu", "type": "Electric", "power": 55, "trainer": {"name": "Ash", "town": "Pallet"}}
5 6
True
```

The nested trainer box survives the trip, because JSON can hold
dictionaries inside dictionaries just as Python can. MongoDB itself
stores documents in BSON, a binary cousin of JSON.

## The Whole Program

Here's everything together, with a small `names` helper for printing and
a demo at the bottom. It files the five cards, asks some questions,
evolves Charmander into Charmeleon, saves the folder, then "restarts" by
loading it into a new collection. Save it as `tiny_docdb.py` and run
`python tiny_docdb.py`:

<!-- tutorial:program:start -->
```python
import json
import operator
from pathlib import Path

OPERATORS = {
    "$eq": operator.eq,
    "$gt": operator.gt,
    "$gte": operator.ge,
    "$lt": operator.lt,
    "$lte": operator.le,
}


def get_path(doc, path):
    """Follow a dotted path like "trainer.town" into nested documents."""
    value = doc
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value


def matches(doc, query):
    """Return True if the document passes every condition in the query."""
    for path, condition in query.items():
        value = get_path(doc, path)
        if not isinstance(condition, dict):
            condition = {"$eq": condition}
        for name, target in condition.items():
            if value is None or not OPERATORS[name](value, target):
                return False
    return True


class Collection:
    """A named folder of documents, each one stamped with its own _id."""

    def __init__(self, name):
        self.name = name
        self.documents = []
        self.next_id = 1

    def insert(self, doc):
        """File a copy of the document under a new _id and return the _id."""
        doc = {"_id": f"{self.name}-{self.next_id}", **doc}
        self.next_id += 1
        self.documents.append(doc)
        return doc["_id"]

    def find(self, query=None):
        """Return every document that matches the query (all of them if there's none)."""
        return [doc for doc in self.documents if matches(doc, query or {})]

    def update(self, query, changes):
        """Copy the changes into every matching document and return how many changed."""
        found = self.find(query)
        for doc in found:
            doc.update(changes)
        return len(found)

    def save(self, path):
        """Write every document to a file, one line of JSON each."""
        with Path(path).open("w") as file:
            for doc in self.documents:
                file.write(json.dumps(doc) + "\n")

    def load(self, path):
        """Read the documents back from a file written by save."""
        with Path(path).open() as file:
            self.documents = [json.loads(line) for line in file]
        self.next_id = len(self.documents) + 1


def names(docs):
    """Return just the names of some documents, for printing."""
    return [doc["name"] for doc in docs]


if __name__ == "__main__":
    cards = Collection("cards")
    cards.insert({"name": "Pikachu", "type": "Electric", "power": 55,
                  "trainer": {"name": "Ash", "town": "Pallet"}})
    cards.insert({"name": "Charmander", "type": "Fire", "power": 52,
                  "trainer": {"name": "Ash", "town": "Pallet"}})
    cards.insert({"name": "Vulpix", "type": "Fire", "power": 50, "nickname": "Foxy",
                  "trainer": {"name": "Brock", "town": "Pewter"}})
    cards.insert({"name": "Onix", "type": "Rock", "power": 45,
                  "trainer": {"name": "Brock", "town": "Pewter"}})
    cards.insert({"name": "Growlithe", "type": "Fire", "power": 70})
    print(len(cards.documents), "cards filed")

    print("Fire:", names(cards.find({"type": "Fire"})))
    print("Fire, power over 50:", names(cards.find({"type": "Fire", "power": {"$gt": 50}})))
    print("Trainer from Pewter:", names(cards.find({"trainer.town": "Pewter"})))

    print("Updated", cards.update({"name": "Charmander"}, {"name": "Charmeleon", "power": 64}))
    print(cards.find({"name": "Charmeleon"}))

    cards.save("cards.jsonl")
    cards = Collection("cards")  # Pretend the program stopped and started again.
    cards.load("cards.jsonl")
    print(len(cards.documents), "cards loaded from cards.jsonl")
    print("Power 50 to 60:", names(cards.find({"power": {"$gte": 50, "$lte": 60}})))
    print("New card:", cards.insert({"name": "Squirtle", "type": "Water", "power": 48}))
```
<!-- tutorial:program:end -->

<!-- tutorial:output:start -->
```text
5 cards filed
Fire: ['Charmander', 'Vulpix', 'Growlithe']
Fire, power over 50: ['Charmander', 'Growlithe']
Trainer from Pewter: ['Vulpix', 'Onix']
Updated 1
[{'_id': 'cards-2', 'name': 'Charmeleon', 'type': 'Fire', 'power': 64, 'trainer': {'name': 'Ash', 'town': 'Pallet'}}]
5 cards loaded from cards.jsonl
Power 50 to 60: ['Pikachu', 'Vulpix']
New card: cards-6
```
<!-- tutorial:output:end -->

Charmeleon kept Charmander's `_id`, `cards-2`, and its trainer, because
the update only changed the two fields it was given. After the restart the
loaded folder still knew everything, including Charmeleon's new power of
64, which is why Charmeleon no longer shows up in the 50 to 60 search.
Squirtle got `cards-6`, so the counter carried on from where it left off.

## Make It Better

Your database works, but it has gaps. PyDocDB shows one way to fill each
of them:

- Hand out copies. Your `find` gives back the real cards, so anyone who
  changes a result changes the database by accident. PyDocDB hands back
  copies, and only its update methods change the filed cards. See
  [documents](concepts/documents.md) and [collections](concepts/collections.md),
  which also show how to delete cards.
- Ask cleverer questions. PyDocDB's query language adds `$ne`, `$in` and
  `$exists`, and joins whole conditions together with `$and`, `$or` and
  `$not`. See [the query language](concepts/queries.md).
- Search faster. Your `find` reads every card, every time. PyDocDB can
  build an index on a field, so a search for one exact value jumps straight
  to the matching cards. See [indexing](concepts/indexing.md).
- Save safely. If the computer crashed halfway through your `save`, you'd
  be left with half a file. PyDocDB writes to a temporary file first and
  then swaps it in, so there's always a complete file on disk. See
  [persistence](concepts/persistence.md).
- Show only some fields, or sum things up. [Projection](concepts/projection.md)
  picks which fields come back, and [aggregation](concepts/aggregation.md)
  groups and counts cards, like "how much power does each type have in
  total?".

Or install PyDocDB and compare it with yours: `pip install fromscratch-pydocdb`.

<!-- series:next-tutorial:start -->
## What's Next

Want to go deeper? The [PyDocDB docs](index.md) explain every idea from this tutorial in more detail and show what the full project can do.

Next tutorial: [PyGraphDB](https://robcox2910.github.io/pygraphdb/tutorial/): you'll build a whiteboard of friends that finds the fewest handshakes between two people and suggests who to meet next.

Or pick any other tutorial from the [Build It Yourself](https://robcox2910.github.io/tutorials/) page. Each one stands on its own, so you can start wherever you like.
<!-- series:next-tutorial:end -->
