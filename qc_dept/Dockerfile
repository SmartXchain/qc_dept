# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set the working directory in the container
WORKDIR /usr/src/app

# Install system dependencies (optional, but often needed for packages like psycopg2)
# RUN apt-get update \
#     && apt-get install -y postgresql-client \
#     && rm -rf /var/lib/apt/lists/*

# Copy the requirements file into the working directory
COPY requirements.txt /usr/src/app/

# WeasyPrint native deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libcairo2 \
    libpango-1.0-0 \
    libpangoft2-1.0-0 \
    libpangocairo-1.0-0 \
    libgdk-pixbuf-2.0-0 \
    fonts-dejavu \
    shared-mime-info \
    netcat-traditional \
 && rm -rf /var/lib/apt/lists/*


# Install Python dependencies
RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Copy the entire project code into the container
COPY . /usr/src/app/

# Expose the port Gunicorn will run on
EXPOSE 8000

# Command to run the Django application using Gunicorn
# Adjust 'your_project_name' to the name of your main Django project directory
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "qc_dept.wsgi:application"]
