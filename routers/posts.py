from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Post, User, Follow
from schemas import PostCreate, PostResponse
from auth import decode_access_token
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError

router = APIRouter(prefix="/posts", tags=["posts"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    try:
        payload = decode_access_token(token)
        user_id = int(payload.get("sub"))
    except (JWTError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user


@router.get("/feed", response_model=list[PostResponse])
def get_feed(
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    followed_ids = db.query(Follow.followed_id).filter(
        Follow.follower_id == current_user.id
    )
    return (
        db.query(Post)
        .filter(Post.author_id.in_(followed_ids))
        .order_by(Post.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )


@router.get("", response_model=list[PostResponse])
def get_posts(
    limit: int = 20,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    return db.query(Post).order_by(Post.created_at.desc()).offset(offset).limit(limit).all()


@router.post("", status_code=201, response_model=PostResponse)
def create_post(
    post_data: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role != "organizer":
        raise HTTPException(status_code=403, detail="Only organizers can post")
    post = Post(text=post_data.text, author_id=current_user.id)
    db.add(post)
    db.commit()
    db.refresh(post)
    return post