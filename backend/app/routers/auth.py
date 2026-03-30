from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime, timedelta

from ..database import get_db
from ..models.user import User
from ..models.user import Profile
from ..schemas.user import UserCreate, UserResponse, TokenResponse, UserLogin
from ..auth import hash_password, verify_password, create_access_token
from ..dependencies import get_current_user

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=TokenResponse, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(status_code=400, detail="Email sudah terdaftar")

    user = User(
        email=data.email,
        username=data.username,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
        role="free",
        is_active=True,
        is_verified=False,
    )
    db.add(user)
    db.flush()

    # Buat profil kosong
    profile = Profile(user_id=user.id)
    db.add(profile)
    db.commit()
    db.refresh(user)

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/login", response_model=TokenResponse)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.email == form.username).first()
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email atau password salah",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Akun tidak aktif")

    user.last_login = datetime.utcnow()
    db.commit()

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.post("/login-json", response_model=TokenResponse)
def login_json(
    data: UserLogin,
    db: Session = Depends(get_db),
):
    """Login dengan JSON request (email & password)"""
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email atau password salah",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Akun tidak aktif")

    user.last_login = datetime.utcnow()
    db.commit()

    token = create_access_token({"sub": str(user.id), "role": user.role})
    return TokenResponse(access_token=token, user=UserResponse.model_validate(user))


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.post("/logout")
def logout(current_user: User = Depends(get_current_user)):
    # JWT stateless — client harus hapus token
    return {"message": "Berhasil logout"}


@router.put("/change-password")
def change_password(
    old_password: str,
    new_password: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not verify_password(old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Password lama tidak benar")
    if len(new_password) < 8:
        raise HTTPException(status_code=400, detail="Password baru minimal 8 karakter")

    current_user.hashed_password = hash_password(new_password)
    db.commit()
    return {"message": "Password berhasil diubah"}


@router.post("/forgot-password")
def forgot_password(
    email: str,
    db: Session = Depends(get_db),
):
    """Request password reset link."""
    user = db.query(User).filter(User.email == email).first()
    if not user:
        # Don't reveal if user exists for security
        return {"message": "If an account exists with this email, a reset link has been sent."}
    
    # Generate reset token (JWT with short expiry)
    from ..auth import create_access_token
    from ..utils.email import email_service
    
    # Create reset token valid for 1 hour
    reset_token = create_access_token(
        {"sub": str(user.id), "purpose": "password_reset"},
        expires_delta=timedelta(hours=1)
    )
    
    # Send email using email service
    email_sent = email_service.send_password_reset_email(
        to_email=user.email,
        reset_token=reset_token,
        user_name=user.full_name or user.username
    )
    
    if email_sent:
        return {
            "message": "Password reset link has been sent to your email.",
            "expires_in": "1 hour"
        }
    else:
        # Fallback for development when SMTP not configured
        reset_url = f"/reset-password?token={reset_token}"
        return {
            "message": "Email service not configured. Here's your reset token (development only):",
            "reset_url": reset_url,
            "token": reset_token,  # Remove this in production
            "expires_in": "1 hour",
            "note": "Configure SMTP in .env for real email delivery"
        }


@router.post("/reset-password")
def reset_password(
    token: str,
    new_password: str,
    db: Session = Depends(get_db),
):
    """Reset password using token."""
    from ..auth import decode_access_token
    
    try:
        payload = decode_access_token(token)
        
        # Verify token purpose
        if payload.get("purpose") != "password_reset":
            raise HTTPException(status_code=400, detail="Invalid token purpose")
        
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=400, detail="Invalid token")
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if len(new_password) < 8:
            raise HTTPException(status_code=400, detail="Password baru minimal 8 karakter")
        
        user.hashed_password = hash_password(new_password)
        db.commit()
        
        # Optional: Invalidate all existing sessions/tokens for user
        # For now, just return success
        
        return {"message": "Password berhasil direset. Silakan login dengan password baru."}
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid or expired token: {str(e)}")
