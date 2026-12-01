
# FastAPI  Project

## Overview

This project was developed as part of a
Python Backend Development.

It covers FastAPI fundamentals and the development
of a Student Management REST API.

## Technologies Used

- Python
- FastAPI
- Uvicorn
- Pydantic
- Git and GitHub
- VS Code

## Project Structure

fastapi-internship-task/
    day_1/
        main.py
    day_2/
        main.py
        models.py
    screenshots/
    .gitignore
    README.md
    requirements.txt

## Installation

Clone the repository:

git clone YOUR_REPOSITORY_URL

Navigate into the project:

cd fastapi-internship-task

Create virtual environment:

python -m venv venv

Activate on Windows:

venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

## Run Day 1

python -m uvicorn day_1.main:app --reload

## Run Day 2

python -m uvicorn day_2.main:app --reload

## API Documentation

Open:

http://127.0.0.1:8000/docs

## Day 1 Features

- Basic GET endpoints
- Path parameters
- Query parameters
- Type validation
- API health status

## Day 2 Features

- Create student
- Retrieve students
- Update student
- Delete student
- Search students by name
- Pydantic validation
- HTTP exception handling

## Storage

Day 2 uses temporary in-memory storage.
No database is connected.

## Screenshots

See the screenshots folder for API testing evidence.
