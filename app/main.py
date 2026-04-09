from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import auth, products, orders, chat # 🎯 Added chat
from app.db.mongodb import connect_to_mongo, close_mongo_connection
import os

app = FastAPI(title="E-Commerce Pro")

# Ensure the uploads directory exists to avoid startup errors
if not os.path.exists("uploads"):
    os.makedirs("uploads")
    os.makedirs("uploads/products")

# 🎯 MOUNT STATIC FILES
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_db():
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_db():
    await close_mongo_connection()

# 🎯 ROUTE REGISTRATION
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Auth"])
app.include_router(products.router, prefix="/api/v1/products", tags=["Products"])
app.include_router(orders.router, prefix="/api/v1/orders", tags=["Orders"])

# 🎯 CHAT ROUTER: Added for the Live AI Chatbot
app.include_router(chat.router, prefix="/api/v1/chat", tags=["AI Chat"])