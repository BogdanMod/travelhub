from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    role = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    tours = relationship("Tour", back_populates="organizer")
    bookings = relationship("Booking", back_populates="user")
    posts = relationship("Post", back_populates="author")
    following = relationship("Follow", foreign_keys="Follow.follower_id", back_populates="follower")
    followers = relationship("Follow", foreign_keys="Follow.followed_id", back_populates="followed")


class Tour(Base):
    __tablename__ = "tours"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    country = Column(String, nullable=False)
    price = Column(Integer, nullable=False)
    max_people = Column(Integer, nullable=False)
    organizer_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    description = Column(String, nullable=True)
    organizer = relationship("User", back_populates="tours")
    bookings = relationship("Booking", back_populates="tour")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True)
    tour_id = Column(Integer, ForeignKey("tours.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String, nullable=False, default="pending")

    tour = relationship("Tour", back_populates="bookings")
    user = relationship("User", back_populates="bookings")


class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True)
    text = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.now())
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    author = relationship("User", back_populates="posts")


class Follow(Base):
    __tablename__ = "follows"

    follower_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    followed_id = Column(Integer, ForeignKey("users.id"), primary_key=True)

    follower = relationship("User", foreign_keys=[follower_id], back_populates="following")
    followed = relationship("User", foreign_keys=[followed_id], back_populates="followers")
