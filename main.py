"""
Bazaar AI — API Main Entry Point
FastAPI application configuration and router registration.
"""

from contextlib import asynccontextmanager
from ml.loader import get_dataset
from ml.predictor import predictor

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    print("🚀 Starting Bazaar AI Backend lifespan...")
    
    # Pre-load dataset
    try:
        get_dataset()
    except Exception as e:
        print(f"⚠️ Warning: Dataset pre-loading failed: {e}")
        
    # Pre-load ML Model
    try:
        predictor.load_model()
    except Exception as e:
        print(f"⚠️ Warning: ML model pre-loading failed: {e}")
        
    print("✅ Startup sequence complete. Application is ready.")
    yield
    # Shutdown logic
    print("🛑 Shutting down Bazaar AI Backend...")

app = FastAPI(
    title="Bazaar AI API",
    description="AI-Powered Market Demand Prediction Engine for Pakistan",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Route registration
app.include_router(predict.router, prefix="/api")
app.include_router(data.router, prefix="/api")
app.include_router(history.router, prefix="/api")

@app.get("/")
async def root():
    return {
        "status": "online",
        "service": "Bazaar AI Prediction Engine",
        "version": "1.0.0",
        "environment": settings.environment
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=not settings.is_production
    )
