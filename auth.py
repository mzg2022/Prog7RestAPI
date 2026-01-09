from fastapi import Security, HTTPException, status, Depends
from fastapi.security import APIKeyHeader

API_KEY = "secret-api-key-12345"
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

async def verify_api_key(api_key: str = Security(api_key_header)):
    """
    Проверка API ключа.
    Если ключ неверный, возвращается ошибка 403.
    """
    if api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Неверный API ключ. Используйте заголовок X-API-Key со значением 'secret-api-key-12345'"
        )
    return api_key

def get_current_api_key(api_key: str = Depends(verify_api_key)):
    """
    Получает текущий API ключ после проверки.
    """
    return api_key