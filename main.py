from fastapi import FastAPI, HTTPException, status, Depends, Query
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from collections import Counter
from sqlalchemy.orm import Session

from database import get_db, BookDB
from auth import verify_api_key

app = FastAPI(
    title="Books API",
    description="REST API для управления библиотекой книг с поддержкой фильтрации, пагинации и аутентификации",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

class Book(BaseModel):
    id: Optional[int] = None
    title: str = Field(..., min_length=1, max_length=200, description="Название книги")
    author: str = Field(..., min_length=1, max_length=100, description="Автор книги")
    year: int = Field(..., ge=1000, le=datetime.now().year, description="Год издания")
    isbn: Optional[str] = Field(None, min_length=10, max_length=13, description="ISBN книги")
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Мастер и Маргарита",
                "author": "Михаил Булгаков",
                "year": 1967,
                "isbn": "9785170123456"
            }
        }

class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    author: Optional[str] = Field(None, min_length=1, max_length=100)
    year: Optional[int] = Field(None, ge=1000, le=datetime.now().year)
    isbn: Optional[str] = Field(None, min_length=10, max_length=13)

class BookStats(BaseModel):
    total_books: int
    books_by_author: dict
    books_by_century: dict

@app.get("/", tags=["Root"])
async def root():
    """
    Корневой эндпоинт API.
    Возвращает приветственное сообщение и ссылки на документацию.
    """
    return {
        "message": "Добро пожаловать в Books API!",
        "docs": "/docs",
        "redoc": "/redoc",
        "openapi": "/openapi.json",
        "version": "1.0.0"
    }

@app.get("/api/books", response_model=List[Book], tags=["Books"])
async def get_books(
    skip: int = Query(0, ge=0, description="Количество книг для пропуска (offset)"),
    limit: int = Query(10, ge=1, le=100, description="Максимальное количество книг в ответе"),
    author: Optional[str] = Query(None, description="Фильтр по автору (частичное совпадение)"),
    year_from: Optional[int] = Query(None, ge=1000, le=datetime.now().year, description="Минимальный год издания"),
    year_to: Optional[int] = Query(None, ge=1000, le=datetime.now().year, description="Максимальный год издания"),
    db: Session = Depends(get_db)
):
    """
    Получить список книг с фильтрацией и пагинацией.
    - **skip**: Количество книг для пропуска (offset)
    - **limit**: Максимальное количество книг в ответе
    - **author**: Фильтр по автору (частичное совпадение)
    - **year_from**: Минимальный год издания
    - **year_to**: Максимальный год издания
    """
    query = db.query(BookDB)
    
    if author:
        query = query.filter(BookDB.author.ilike(f"%{author}%"))
    if year_from:
        query = query.filter(BookDB.year >= year_from)
    if year_to:
        query = query.filter(BookDB.year <= year_to)
    
    books = query.offset(skip).limit(limit).all()
    return books

@app.get("/api/books/{book_id}", response_model=Book, tags=["Books"])
async def get_book(book_id: int, db: Session = Depends(get_db)):
    """
    Получить книгу по ID.
    - **book_id**: ID книги (целое число)
    
    Возвращает информацию о книге с указанным ID.
    Если книга не найдена, возвращается ошибка 404.
    """
    book = db.query(BookDB).filter(BookDB.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Книга с ID {book_id} не найдена"
        )
    return book

@app.post("/api/books", response_model=Book, status_code=status.HTTP_201_CREATED, tags=["Books"])
async def create_book(book: Book, db: Session = Depends(get_db), api_key: str = Depends(verify_api_key)):
    """
    Создать новую книгу (требуется аутентификация).
    Принимает данные новой книги и добавляет её в базу данных.
    Автоматически генерирует уникальный ID для книги.
    Возвращает созданную книгу с присвоенным ID.
    """
    db_book = BookDB(**book.model_dump(exclude={"id"}))
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book

@app.put("/api/books/{book_id}", response_model=Book, tags=["Books"])
async def update_book(book_id: int, updated_book: Book, db: Session = Depends(get_db), api_key: str = Depends(verify_api_key)):
    """
    Полностью обновить информацию о книге (требуется аутентификация).
    - **book_id**: ID книги для обновления
    - **updated_book**: Новые данные книги (все поля обязательны)
    
    Заменяет все данные книги новыми значениями.
    Если книга не найдена, возвращается ошибка 404.
    """
    book = db.query(BookDB).filter(BookDB.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Книга с ID {book_id} не найдена"
        )
    
    for field, value in updated_book.model_dump(exclude={"id"}).items():
        setattr(book, field, value)
    
    db.commit()
    db.refresh(book)
    return book

@app.patch("/api/books/{book_id}", response_model=Book, tags=["Books"])
async def partial_update_book(book_id: int, book_update: BookUpdate, db: Session = Depends(get_db), api_key: str = Depends(verify_api_key)):
    """
    Частично обновить информацию о книге (требуется аутентификация).
    - **book_id**: ID книги для обновления
    - **book_update**: Данные для обновления (только указанные поля будут изменены)
    
    Обновляет только те поля, которые были переданы в запросе.
    Если книга не найдена, возвращается ошибка 404.
    """
    book = db.query(BookDB).filter(BookDB.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Книга с ID {book_id} не найдена"
        )
    
    update_data = book_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(book, field, value)
    
    db.commit()
    db.refresh(book)
    return book

@app.delete("/api/books/{book_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Books"])
async def delete_book(book_id: int, db: Session = Depends(get_db), api_key: str = Depends(verify_api_key)):
    """
    Удалить книгу по ID (требуется аутентификация).
    - **book_id**: ID книги для удаления
    
    Удаляет книгу из базы данных.
    Если книга не найдена, возвращается ошибка 404.
    """
    book = db.query(BookDB).filter(BookDB.id == book_id).first()
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Книга с ID {book_id} не найдена"
        )
    
    db.delete(book)
    db.commit()
    return

@app.get("/api/books/stats", response_model=BookStats, tags=["Statistics"])
async def get_statistics(db: Session = Depends(get_db)):
    """
    Получить статистику по книгам.
    Возвращает общее количество книг, распределение по авторам и векам.
    """
    books = db.query(BookDB).all()
    total_books = len(books)
    
    authors = Counter(book.author for book in books)
    centuries = Counter(book.year // 100 + 1 for book in books)
    
    return {
        "total_books": total_books,
        "books_by_author": dict(authors),
        "books_by_century": {f"{century} век": count for century, count in centuries.items()}
    }

@app.get("/health", tags=["Health"])
async def health_check():
    """
    Проверка работоспособности API.
    """
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)