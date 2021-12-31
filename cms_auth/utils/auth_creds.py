import environ
env = environ.Env()
environ.Env.read_env()

CLIENT_ID = env('CLIENT_ID')
SECRET_TOKEN = env('SECRET_TOKEN')

AUTH_TOKEN_URL = "https://stage.channeli.in/open_auth/token/"
AUTH_USER_DATA_URL = "https://stage.channeli.in/open_auth/get_user_data/"
GRANT_TYPE = "authorization_code"
# REDIRECT_URI = "http://localhost:3000/loading"
REDIRECT_URI = "http://127.0.0.1:8000/cms_auth/oauth_redirect"
SCOPE = "read"
