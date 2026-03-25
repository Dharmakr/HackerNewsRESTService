import time
from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List

import database, schemas, security

app = FastAPI(title="Secure Tech News API")

# ==========================================
# MIDDLEWARE IMPLEMENTATION
# ==========================================
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    
    # Process the request
    response = await call_next(request)
    
    # Calculate processing time
    process_time = time.time() - start_time
    
    # Add a custom header to the response
    response.headers["X-Process-Time"] = str(process_time)
    
    # Logging the request (in a real app, use the `logging` module)
    print(f"Request: {request.method} {request.url.path} - Completed in {process_time:.4f} secs")
    
    return response

# ==========================================
# ENDPOINTS
# ==========================================

@app.post("/register", response_model=schemas.Token)
def register_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    db_user = db.query(database.UserDB).filter(database.UserDB.username == user.username).first()
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    
    hashed_pw = security.get_password_hash(user.password)
    new_user = database.UserDB(username=user.username, hashed_password=hashed_pw)
    db.add(new_user)
    db.commit()
    
    access_token = security.create_access_token(data={"sub": new_user.username})
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(database.get_db)):
    user = db.query(database.UserDB).filter(database.UserDB.username == form_data.username).first()
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    
    access_token = security.create_access_token(data={"sub": user.username})
    return {"access_token": access_token, "token_type": "bearer"}

# SECURED ENDPOINT: Requires valid JWT Token
@app.get("/articles", response_model=List[schemas.ArticleResponse])
def get_articles(
    db: Session = Depends(database.get_db), 
    current_user: str = Depends(security.get_current_user) # Security injected here!
):
    articles = db.query(database.ArticleDB).all()
    return articles
