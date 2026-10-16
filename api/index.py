"""
Vercel Serverless Function Entrypoint
Routes all /api/* requests to FastAPI app instance.
"""
import sys
import os

# Ensure backend modules are discoverable in Vercel environment
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import app
