"""SQLAlchemy ORM models for all database tables."""
from datetime import datetime
from sqlalchemy import (
    String, Integer, Float, Boolean, Text, DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base


class Ingredient(Base):
    __tablename__ = "ingredients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    ingredient_id: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    ingredient_name: Mapped[str] = mapped_column(String(200), index=True)
    category: Mapped[str] = mapped_column(String(100))

    # Molecular descriptors
    molecular_weight: Mapped[float] = mapped_column(Float, nullable=True)
    logp: Mapped[float] = mapped_column(Float, nullable=True)
    tpsa: Mapped[float] = mapped_column(Float, nullable=True)
    h_donors: Mapped[int] = mapped_column(Integer, nullable=True)
    h_acceptors: Mapped[int] = mapped_column(Integer, nullable=True)
    rotatable_bonds: Mapped[int] = mapped_column(Integer, nullable=True)

    # Risk indicators
    ewg_score: Mapped[int] = mapped_column(Integer, nullable=True)
    known_irritant: Mapped[bool] = mapped_column(Boolean, default=False)
    known_sensitizer: Mapped[bool] = mapped_column(Boolean, default=False)
    hyperpigmentation_risk: Mapped[bool] = mapped_column(Boolean, default=False)
    sensitive_label: Mapped[int] = mapped_column(Integer, default=0)  # 0=safe, 1=sensitive

    # Derived features
    lipophilicity_flag: Mapped[int] = mapped_column(Integer, default=0)
    high_ewg_flag: Mapped[int] = mapped_column(Integer, default=0)
    dual_risk_flag: Mapped[int] = mapped_column(Integer, default=0)
    molecular_complexity: Mapped[int] = mapped_column(Integer, default=0)

    black_skin_note: Mapped[str] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    product_id: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    product_name: Mapped[str] = mapped_column(String(300), index=True)
    category: Mapped[str] = mapped_column(String(100))
    brand: Mapped[str] = mapped_column(String(200))
    price_usd: Mapped[float] = mapped_column(Float, nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    ingredients_list: Mapped[list] = mapped_column(JSON)  # list of ingredient names
    overall_risk_score: Mapped[float] = mapped_column(Float, default=0.0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(200))
    hashed_password: Mapped[str] = mapped_column(String(300))
    fitzpatrick_type: Mapped[int] = mapped_column(Integer, nullable=True)  # IV, V, VI
    skin_concerns: Mapped[list] = mapped_column(JSON, default=list)  # ["hyperpigmentation", ...]
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    predictions: Mapped[list["Prediction"]] = relationship(back_populates="user")


class Prediction(Base):
    __tablename__ = "predictions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=True)
    ingredient_name: Mapped[str] = mapped_column(String(200))
    prediction_label: Mapped[str] = mapped_column(String(20))  # "sensitive" | "safe"
    confidence_score: Mapped[float] = mapped_column(Float)
    risk_level: Mapped[str] = mapped_column(String(20))  # low | medium | high | critical
    model_used: Mapped[str] = mapped_column(String(50))
    feature_snapshot: Mapped[dict] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["User"] = relationship(back_populates="predictions")
