from datetime import datetime, timezone
from app import db


class Design(db.Model):
    __tablename__ = "designs"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    capacity_t = db.Column(db.Float, nullable=False)
    span_m = db.Column(db.Float, nullable=False)
    lifting_height_m = db.Column(db.Float, nullable=False)
    end_approach_m = db.Column(db.Float, nullable=False, default=0.235)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "capacity_t": self.capacity_t,
            "span_m": self.span_m,
            "lifting_height_m": self.lifting_height_m,
            "end_approach_m": self.end_approach_m,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
