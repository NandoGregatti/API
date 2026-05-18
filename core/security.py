from fastapi.security import OAuth2PasswordBearer
from main import SECRET_KEY, ALGORITHM

oauth2_schema = OAuth2PasswordBearer(tokenUrl="/auth/login-form")

