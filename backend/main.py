from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.routes import router

app = FastAPI(title='AI Test Case Generator API', version='0.1.0')
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:5173'], allow_methods=['GET', 'POST'], allow_headers=['*'])
app.include_router(router, prefix='/api')
