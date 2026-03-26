from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def main():
    return {"message": "Hello World"}

@app.get("/about")
def about():
    return {"message": "About Page"}