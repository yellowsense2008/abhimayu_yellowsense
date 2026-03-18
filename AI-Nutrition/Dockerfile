# Use official Python runtime as base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code and required data files
COPY backend.py .
COPY beneficiary_data.csv .
COPY NFHS-5-Districts.csv .
COPY NFHS-5-States.csv .
COPY risk_score_model.pkl .
COPY risk_category_model.pkl .
COPY encoder_age.pkl .
COPY encoder_gender.pkl .
COPY encoder_region.pkl .

# Expose port (Cloud Run will set PORT env variable)
ENV PORT=8080

# Run the application
CMD uvicorn backend:app --host 0.0.0.0 --port ${PORT}
