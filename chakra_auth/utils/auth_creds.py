import environ
env = environ.Env()
environ.Env.read_env()

CLIENT_ID = env('CLIENT_ID')
SECRET_TOKEN = env('SECRET_TOKEN')

AUTH_TOKEN_URL = "https://stage.channeli.in/open_auth/token/"
AUTH_USER_DATA_URL = "https://stage.channeli.in/open_auth/get_user_data/"
GRANT_TYPE = "authorization_code"
REDIRECT_URI = "https://chakra.channeli.in/loading"
SCOPE = "read"
