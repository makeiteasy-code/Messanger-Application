from fastapi import FastAPI

app = FastAPI(title="Messenger Application",description="Backend API for secure messaging and communication medium between fontend and database.",version="1.0.0")

@app.get("/")
#simple function for testing
def home():
    return {
        #impicit conversion of dictionary to json format
        "testAPI": "API is running"
    }