from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./books.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class BookDB(Base):
    __tablename__ = "books"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    author = Column(String(100), nullable=False)
    year = Column(Integer, nullable=False)
    isbn = Column(String(13), nullable=True)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    print("База данных создана успешно!")
    
    from sqlalchemy.orm import Session
    db = SessionLocal()
    
    initial_books = [
        BookDB(title="Война и мир", author="Лев Толстой", year=1869, isbn="9785170987654"),
        BookDB(title="Преступление и наказание", author="Федор Достоевский", year=1866, isbn="9785170876543"),
        BookDB(title="Евгений Онегин", author="Александр Пушкин", year=1833, isbn="9785170765432")
    ]
    
    if db.query(BookDB).count() == 0:
        for book in initial_books:
            db.add(book)
        db.commit()
        print("Начальные данные добавлены в базу!")
    else:
        print("База данных уже содержит данные.")
    
    db.close()