#!/bin/bash

# 1. Install dependencies
pip install -r requirements.txt

# 2. Set up database (MODIFY THIS)
export DATABASE_URL="YOUR_DATABASE_CONNECTION_STRING"

# 3. Create database tables
python -c "from backend.database import Base, engine; from backend import models; Base.metadata.create_all(bind=engine)"

# 4. Run the server
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
