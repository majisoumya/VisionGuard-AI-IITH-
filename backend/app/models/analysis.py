import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text, JSON, Index
from sqlalchemy.orm import relationship
from app.core.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class Analysis(Base):
    """
    Primary image quality assessment record.
    """
    __tablename__ = "analyses"

    id = Column(String(36), primary_key=True, default=generate_uuid, index=True)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)
    file_size = Column(Integer, nullable=False)
    image_width = Column(Integer, nullable=False)
    image_height = Column(Integer, nullable=False)
    
    # Model predictions and scoring
    quality_score = Column(Float, nullable=False)
    quality_label = Column(String(50), nullable=False, index=True)
    overall_confidence = Column(Float, nullable=False)
    
    # Performance & Versioning
    processing_time_ms = Column(Float, nullable=False)
    model_version = Column(String(50), nullable=False, default="v1.0.0")
    
    # Explainability, Heatmap & Extra Statistics (JSON format)
    image_statistics = Column(JSON, nullable=True)
    explanation = Column(JSON, nullable=True)
    heatmap_data = Column(JSON, nullable=True)
    
    # Timestamp
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        index=True
    )

    # Relationships
    issues = relationship(
        "DetectedIssue",
        back_populates="analysis",
        cascade="all, delete-orphan",
        order_by="DetectedIssue.created_at.asc()",
        lazy="selectin"
    )

    __table_args__ = (
        Index("ix_analyses_created_at_desc", created_at.desc()),
    )

    def __repr__(self) -> str:
        return f"<Analysis(id={self.id}, file={self.original_filename}, score={self.quality_score}, label={self.quality_label})>"


class DetectedIssue(Base):
    """
    Individual visual quality defect or degradation detected in an image.
    """
    __tablename__ = "detected_issues"

    id = Column(String(36), primary_key=True, default=generate_uuid, index=True)
    analysis_id = Column(
        String(36),
        ForeignKey("analyses.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    issue_type = Column(String(100), nullable=False, index=True)  # blur, underexposure, overexposure, noise, etc.
    severity = Column(String(50), nullable=False)                 # low, medium, high, critical
    confidence = Column(Float, nullable=False)                    # 0.0 to 1.0
    score_or_measurement = Column(Float, nullable=False)          # Quantitative feature score
    description = Column(Text, nullable=True)                     # Human-readable explanation of the defect
    
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    analysis = relationship("Analysis", back_populates="issues")

    def __repr__(self) -> str:
        return f"<DetectedIssue(id={self.id}, type={self.issue_type}, severity={self.severity}, conf={self.confidence})>"
