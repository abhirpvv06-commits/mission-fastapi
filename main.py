from fastapi import FastAPI
 
app = FastAPI()
 
@app.get("/")
def home():
     return {"message": "Welcome to my first API"}
 
@app.get("/about")
def about():
     return {
         "project": "AI Engineering",
         "mission": "Mission 01",
         "framework": "FastAPI"
    }
@app.get("/student")
def about():
     return {
          "name":"Abhishek Roy",
          "branch":"CSAI",
          "Role":"AI Engg",
          "phase":"1"
     }
@app.get("/skills")
def about():
     return {
          "python":"Intermediate",
          "C++":"Intermediate",
          "ML":"Intermediate not an Expert",
          "flask":"NIL Knowledge"
     }
@app.get("/health")
def about():
     return {
          "status":"Healthy"
     }
 