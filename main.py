import random

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()


class Note(BaseModel):
    term: str
    defination: str
    js_equivalent: str | None = None
    tags: list[str] = []
    learned: bool = False


class NoteUpdate(BaseModel):
    term: str | None = None
    defination: str | None = None
    s_equivalent: str | None = None
    tags: list[str] | None = None
    learned: bool | None = None


notes = [
    {
        "id": 1,
        "term": "variable",
        "definition": "A name that stores a value.",
        "js_equivalent": "let / const",
        "tags": ["python", "basics"],
        "learned": True,
    },
    {
        "id": 2,
        "term": "list",
        "definition": "An ordered collection of values.",
        "js_equivalent": "Array",
        "tags": ["python", "data"],
        "learned": True,
    },
    {
        "id": 3,
        "term": "dict",
        "definition": "Key-value pairs, like a JavaScript object.",
        "js_equivalent": "Object",
        "tags": ["python", "data"],
        "learned": False,
    },
    {
        "id": 4,
        "term": "function",
        "definition": "A reusable block of code defined with def.",
        "js_equivalent": "function",
        "tags": ["python", "basics"],
        "learned": False,
    },
]


@app.get("/")
def root():
    return {"message": "Learning notebook API is running"}


@app.get("/terms")
def get_terms(tag: str | None = None, q: str | None = None):
    result = []
    for note in notes:
        if tag and tag not in note["tags"]:
            continue
        if q and q.lower() not in note["term"].lower():
            continue
        result.append(note)
    return result


@app.get("/terms/random")
def random_term():
    if len(notes) == 0:
        raise HTTPException(status_code=404, detail="No Terms yet")

    return random.choice(notes)


@app.get("/terms/{term_id}")
def get_term(term_id: int):
    for note in notes:
        if note["id"] == term_id:
            return note
    raise HTTPException(status_code=404, detail="term not found")


@app.post("/terms", status_code=201)
def add_term(note: Note):
    for existing in notes:
        if existing["term"].lower() == note.term.lower():
            raise HTTPException(status_code=409, detail="Term already exist")
    new_id = 1
    for existing in notes:
        if existing["id"] >= new_id:
            new_id = existing["id"] + 1
    new_note = {"id": new_id}
    new_note.update(note.model_dump())

    notes.append(new_note)
    return new_note


@app.patch("/terms/{term_id}")
def update_term(term_id: int, changes: NoteUpdate):
    for note in notes:
        if note["id"] == term_id:
            note.update(changes.model_dump(exclude_unset=True))
            return note
    raise HTTPException(status_code=404, detail="term not found")


@app.delete("/terms/{term_id}", status_code=204)
def delete_term(term_id: int):
    for note in notes:
        if note["id"] == term_id:
            notes.remove(note)
            return
    raise HTTPException(status_code=404, detail="term not found")


@app.get("/stats")
def get_stats():
    learned = 0
    by_tags = {}
    for note in notes:
        if note["learned"]:
            learned += 1

        for tag in note["tags"]:
            by_tags[tag] = by_tags.get(tag, 0) + 1
    return {"total": len(notes), "learned": learned, "by_tags": by_tags}
