#!/usr/bin/env python3
"""
Main entry point for the Voice AI Backend API.
This file is used by deployment platforms (Railway, Render, etc.)
"""

import uvicorn
from backend import app
import config

if __name__ == "__main__":
    # For local development
    uvicorn.run(
        "backend:app",
        host=config.BACKEND_HOST,
        port=config.BACKEND_PORT,
        reload=True
    )
else:
    # For production deployment (gunicorn, etc.)
    # The app is imported from backend.py
    pass