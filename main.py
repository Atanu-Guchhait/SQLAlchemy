from fastapi import FastAPI, Depends, HTTPException
from models import Product
import database_models
from database import engine, session
from sqlalchemy.orm import Session


app = FastAPI()

database_models.Base.metadata.create_all(bind=engine)

@app.get('/')
def greet():
    return {'message': 'Welcome to codelogicX'}


products = [
    Product(id=1, name= 'Samsung', description= 'A smart phone' , price= 15999.0, quantity=10),
    Product(id=2, name= 'Victus' , description= 'A gaming laptop' , price= 70000.0 , quantity=5),
    Product(id=4, name= 'Boat' , description= 'A headphone', price= 1699.0, quantity=20),
    Product(id=6, name= 'Fastrack' , description= 'A analog watch' , price= 699.0 , quantity=50)
]

def init_db():
    
    db = session()

    count = db.query(database_models.Product).count()

    if count==0:
        for product in products:
            db.add(database_models.Product(**product.model_dump()))

        db.commit()   

init_db()

def get_db():
    db = session()
    try:
        yield db
    finally:
        db.close()    

@app.get('/products')
def get_products(db: Session = Depends(get_db)):
    db_products = db.query(database_models.Product).all()
    return db_products


@app.get('/products/{id}')
def find_product(id: int, db: Session=Depends(get_db)):
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first() 
    if db_product:
        return db_product
    return "Product Not found"  


@app.post('/product')
def add_product(product: Product, db: Session=Depends(get_db)):
    db.add(database_models.Product(**product.model_dump()))
    db.commit()
    return product


@app.put('/product/{id}')
def update_product(id: int, product: Product, db: Session = Depends(get_db)):
    
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()

    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")

    db_product.name = product.name
    db_product.description = product.description
    db_product.price = product.price
    db_product.quantity = product.quantity

    db.commit()
    db.refresh(db_product)

    return {
        "message": "Product updated successfully",
        "data": db_product
    }
        

@app.delete("/product/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):
    
    db_product = db.query(database_models.Product).filter(database_models.Product.id == id).first()

    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")

    db.delete(db_product)
    db.commit()

    return {"message": "Product deleted successfully"}


