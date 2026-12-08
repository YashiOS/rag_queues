from dotenv import load_dotenv
from fastapi import FastAPI, Query
from .queues.workers import process_query
from .client.rq_client import queue

load_dotenv()

app = FastAPI()

@app.get("/")
def root():
    return {"status": 'Server up and running'}

@app.post("/chat")
def chat(
        query:str = Query(..., description="Chat query of user")
):
    job = queue.enqueue(process_query, query)

    return {"status": "queued", "job": job.id}


@app.post("/get_results")
def get_results(
    job_id:str = Query(..., description="Job id needs to be passed")
):
    job = queue.fetch_job(job_id=job_id)
    result = job.return_value()
    return {"result": result}