
from fastapi import FastAPI

app = FastAPI(
    title="My First FastAPI Project",
    description="Day 1 Internship Learning API",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "FastAPI is running successfully!"
    }


# 2. About endpoint
@app.get("/about")
def about():
    return {
        "topic": "Python Backend Development",
        "framework": "FastAPI"
    }


@app.get("/hello/{name}")
def hello(name: str):
    return {
        "message": f"Hello {name}, welcome to FastAPI!"
    }


@app.get("/square/{number}")
def square(number: int):
    return {
        "number": number,
        "square": number ** 2
    }


@app.get("/add")
def add(num1: int, num2: int):
    return {
        "num1": num1,
        "num2": num2,
        "sum": num1 + num2
    }


@app.get("/status")
def status():
    return {
        "status": "healthy",
        "message": "API is working properly"
    }


@app.get("/profile")
def profile():
    return {
        "name": "Ali",
        "age": 22,
        "field": "Computer Science",
        "interest": "Data Science and Machine Learning"
    }
