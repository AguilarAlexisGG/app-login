pip install fastapi uvicorn sqlalchemy psycopg2-binary passlib[bcrypt] python-jose authlib jinja2 python-multipart python-dotenv httpx

pip freeze > requirements.txt


models.py:
Cambiar 
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
a
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=True)

import sqlalchemy import JSON


Agregar tabla SocialProvider y relacion con User:



    # Relación con Provedores para Loging
    social_providers: Mapped[list["SocialProvider"]] = relationship(
        "SocialProvider", back_populates="user", cascade="all, delete-orphan")


    # ─── SocialProvider ─────────────────────────────────────────────────────────────

    class SocialProvider(Base):
        __tablename__ = "social_providers"

        id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
        user_id: Mapped[int] = mapped_column(
            Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
        provider: Mapped[str] = mapped_column(String, nullable=False)
        provider_user_id: Mapped[str] = mapped_column(String, unique=True, nullable=False)
        raw_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)

        user: Mapped["User"] = relationship("User", back_populates="social_providers")



Agregar archivo oauth.py



auth.py  -  Modificar:
    from fastapi import APIRouter, Depends, Request, HTTPException
    from oauth import oauth

    #########Final del archivo#######

    @router.get("/login/google")
    async def google_login(request: Request):
        """Redirige al usuario a la página de Google"""
        redirect_uri = request.url_for('auth_callback') 
        return await oauth.google.authorize_redirect(request, str(redirect_uri))

    @router.get("/callback/google")
    async def auth_callback(request: Request, db: Session = Depends(get_db)):
        """Recibe la respuesta de Google y procesa el login"""
        token = await oauth.google.authorize_access_token(request)
        user_info = token.get('userinfo')
        
        if not user_info:
            raise HTTPException(status_code=400, detail="No se pudo obtener informacion de Google")

        return auth_service.authenticate_or_register_social_user("google", user_info, db)



auth_service.py  -  Modificar:
    #########Final del archivo#######

    def authenticate_or_register_social_user(
        provider: str, 
        user_info: dict, 
        db: Session
    ) -> schemas.TokenResponse:
        # Extraer datos normalizados del proveedor
        email = user_info.get("email").lower()
        provider_user_id = user_info.get("sub")  # ID único del proveedor
        name = user_info.get("name", email.split("@")[0])

        social_acc = db.query(models.SocialProvider).filter(
            models.SocialProvider.provider == provider,
            models.SocialProvider.provider_user_id == provider_user_id
        ).first()

        if social_acc:
            user = social_acc.user
        else:
            user = db.query(models.User).filter(models.User.email == email).first()

            if not user:
                user = models.User(
                    name=name,
                    email=email,
                    hashed_password=None, 
                    onboarding_done=False
                )
                db.add(user)
                db.flush()
                db.add(models.UserProgress(user_id=user.id))
            
            new_social = models.SocialProvider(
                user_id=user.id,
                provider=provider,
                provider_user_id=provider_user_id,
                raw_data=user_info
            )
            db.add(new_social)
            db.commit()
        
        return schemas.TokenResponse(
            access_token=create_access_token(user.id),
            user_id=user.id,
            name=user.name,
            onboarding_done=user.onboarding_done,
        )



main.py  -  modificar:
    from .config import settings
    from starlette.middleware.sessions import SessionMiddleware
    

    app.add_middleware(SessionMiddleware, secret_key = settings.SECRET_KEY)



.env - modificar:
    # ─── App ──────────────────────────────────────────────────────────────────────
    GOOGLE_CLIENT_ID=
    GOOGLE_CLIENT_SECRET=


security.py - modificar:
    _pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")


config.py - modificar clase:
    GOOGLE_CLIENT_ID: str 
    GOOGLE_CLIENT_SECRET: str 

INSTALL:
    pip install itsdangerous
    pip install argon2-cffi

    itsdangerous==2.1.2
    argon2-cffi==23.1.0
    authlib==1.3.0