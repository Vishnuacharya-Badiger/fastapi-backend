from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Database stuff
    database_hostname: str
    database_port: str
    database_password: str
    database_name: str
    database_username: str
    
    # JWT stuff
    secret_key: str
    algorithm: str
    access_token_expire_minutes: int

    refresh_token_duration: int

    # Cloudinary stuff
    cloud_name: str
    api_key: str
    api_secret: str

    # NEW RELIC STUFF
    new_relic_key: str
    
    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()



#in this file we store/validate all or environment variables using pydantic,
# they aren't techinacally storeed here,
# they are stored on the machine thats running the app but this does give us the idea of all 
# the environmental varibles we're using in our app
#

# Environment Varibles : 
# In simple terms, an environment variable is a piece of information stored outside of your code,
#  directly inside your computer's operating system (or your Docker container).
# 
# Think of it like a sticky note attached to the outside of your application. 
# Your Python code can read the sticky note while it runs, but the text on the note isn't 
# actually written inside your main.py or models.py files.

# Top-tier software engineering teams use environment variables for two major reasons:

# 1. Security (Hiding Secrets) :

# In your previous code snippet, you had secret_key: str = "rghjsdk324gdjk".
# If you upload that code to GitHub, anyone in the world can see your secret key and 
# use it to forge fake JWT tokens, completely bypassing your authentication system.
# By using an environment variable, you replace the hardcoded string with a command that says, 
# "Hey computer, what is the secret key?" The key stays safely hidden on your 
# local machine or your secure production server, and hackers looking at your code on GitHub see 
# absolutely nothing.

# 2. Portability (Changing Environments) :

# Right now, you are building your social media backend on your laptop, 
# so your database URL probably looks like localhost or 127.0.0.1.
# When you eventually deploy your app to the internet, your database URL will change.
# If you hardcode the URL, you have to rewrite your Python code every single time you move it.
# With an environment variable, your code never changes; you simply write a different "sticky note" 
# for your laptop and a different one for your live server.