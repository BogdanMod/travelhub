from fastapi import FastAPI

from routers import auth, bookings, tours, users, posts

app = FastAPI()

app.include_router(tours.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(bookings.router)
app.include_router(posts.router)