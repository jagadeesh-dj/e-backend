from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
import uuid


class SessionMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.cookie_name = "session_id"
        self.cookie_max_age = 86400 * 30  # 30 days
    
    async def dispatch(self, request: Request, call_next):
        # Get or create session ID
        session_id = request.cookies.get(self.cookie_name)
        
        if not session_id:
            session_id = str(uuid.uuid4())
            request.state.new_session = True
        else:
            request.state.new_session = False
        
        request.state.session_id = session_id
        
        response = await call_next(request)
        
        # Set session cookie if new session
        if request.state.new_session:
            response.set_cookie(
                key=self.cookie_name,
                value=session_id,
                max_age=self.cookie_max_age,
                httponly=True,
                secure=True,
                samesite="lax"
            )
        
        return response
