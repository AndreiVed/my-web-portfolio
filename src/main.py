from fastapi import FastAPI
from starlette.responses import FileResponse

from src.users.routers import router as user_routers
from src.contacts.routers import router as contacts_routers

app = FastAPI()

app.include_router(user_routers)
# app.include_router(education.router)
# app.include_router(projects.router)
app.include_router(contacts_routers)
# app.include_router(hobbies.router)
# app.include_router(send_message.router)

@app.get("/")
async def root():
    html_index_page = "index.html"
    return FileResponse(html_index_page, media_type="text/html")


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}
