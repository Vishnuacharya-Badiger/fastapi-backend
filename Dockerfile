# Start with a tiny version of Python 3.11
FROM python:3.11-slim

# Set the directory where code will live inside the container
WORKDIR /src/app

# Copy the requirements file first
COPY requirements.txt .

# Install libraries
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the app code
COPY . .

# Tell Docker which port app uses
EXPOSE 8000

# The command to start FastAPI app
# Start the app through the New Relic Admin wrapper
CMD ["newrelic-admin", "run-program", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]