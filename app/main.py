from fastapi import FastAPI
from .routers import posts, users, auth, votes, comments, follow
from fastapi.middleware.cors import CORSMiddleware

import cloudinary
import cloudinary.uploader
from .config import settings

import os
from dotenv import load_dotenv


load_dotenv()


cloudinary.config(
    cloud_name = settings.cloud_name,
    api_key = settings.api_key,
    api_secret = settings.api_secret
)


origin = ["*"]

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins = origin,      #only allows requests from these domains
    allow_credentials = ["*"],  #only allows requests with these credentials
    allow_methods = ["*"],      #only allows requests with these methods(get, post, put, delete etc..)
    allow_headers = ["*"]       #only allows requests with these headers
    
)
# notes on CORS below.

app.include_router(posts.router)
app.include_router(users.router)
app.include_router(auth.router)
app.include_router(votes.router)
app.include_router(comments.router)
app.include_router(follow.router)

@app.get("/")
async def read_root():
    return {"Hello": "W"}


# The Definition of CORS

# CORS (Cross-Origin Resource Sharing) is a browser-based security mechanism that allows a backend server to explicitly control which external websites are permitted to interact with its API, and exactly how those interactions can happen.

# By configuring CORS, a server defines a strict "VIP Guest List" based on four main pillars:

# Domains (Origins): Exactly who is allowed to connect (e.g., granting access to http://localhost:3000 but blocking http://evil-website.com).

# Methods: Exactly what actions they can take (e.g., allowing GET to read data, but blocking DELETE to protect records).

# Headers: Exactly what custom data they can attach to their request (e.g., allowing an Authorization header for login tokens).

# Credentials: Whether or not the browser is allowed to send sensitive information, like cookies or authenticated sessions, across the connection.

# The "Browser Catch" (How it Actually Works)

# The most important thing to understand about CORS is that it is enforced entirely by the user's web browser (like Chrome, Safari, or Firefox), not by your server. * The Protection: If a user visits a malicious website, and that website's Javascript tries to secretly pull data from your API, the user's browser will look at your API's CORS list. Seeing the malicious site isn't on the list, the browser instantly blocks the request to protect the user.

# The Limitation: Because CORS is just a browser rule, it does absolutely nothing to stop direct server attacks. If a hacker bypasses the browser entirely and uses a tool like Postman, cURL, or a Python script, those tools ignore CORS rules and will hit your server directly.

# This is why CORS is used to protect the frontend user, while secure authentication (like JWTs) is used to protect the backend server.