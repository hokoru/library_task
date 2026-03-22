import re
import os
from utils import json_to_dict_list, dict_list_to_json
from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator
from datetime import date

path_to_json = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'clients.json')
app = FastAPI()

class Book(BaseModel):
    id: int = Field(default=None)
    title: str = Field(default=..., description="Название книги с большой буквы от 1 до 30 символов", min_length=1, max_length=30)
    author: str = Field(default=..., description="ФИО автора с большой буквы от 1 до 30 символов в формате И.О.Ф", min_length=1, max_length=30)
    year: int = Field(default=..., description="Год написания книги от 1950 до н.в.", ge=1950, le=date.today().year)
    phone_number: str | None = Field(default=..., description="Номер взявшего книгу в международном формате, если книга не взята то -")

    @field_validator("phone_number")
    @classmethod
    def validate_phone_number(cls, values: str) -> str:
        if not re.match(r'^\+\d{1,15}$', values):
            raise ValueError('Номер телефона должен начинаться с "+" и содержать от 1 до 15 цифр')
        return values


@app.get("/books")
def get_all_books():
    return json_to_dict_list(path_to_json)

@app.get("/books/{id}")
def get_book(id: int):
    books = json_to_dict_list(path_to_json)

    for book in books:
        if book["id"] == id:
            return book

    return {"error": "Книга не найдена"}

@app.post("/books")
def add_new_book(book: Book):
    books = json_to_dict_list(path_to_json)
    new_id = max(b["id"] for b in books) + 1
    new_book = book.dict()
    new_book["id"] = new_id
    books.append(new_book)
    dict_list_to_json(books, path_to_json)
    return {"message": "Книга добавлена", "book": book}

@app.put("/books/{id}")
def update_book(id: int, updated_book: Book):
    books = json_to_dict_list(path_to_json)

    for i, book in enumerate(books):
        if book["id"] == id:
            updated_data = updated_book.dict()
            updated_data["id"] = id  # сохраняем id

            books[i] = updated_data

            dict_list_to_json(books, path_to_json)

            return {"message": "Книга обновлена", "book": updated_data}

    return {"error": "Книга не найдена"}

@app.delete("/books/{id}")
def delete_book(id: int):
    books = json_to_dict_list(path_to_json)

    for book in books:
        if book["id"] == id:
            books.remove(book)

            dict_list_to_json(books, path_to_json)

            return {"message": "Книга удалена"}

    return {"error": "Книга не найдена"}