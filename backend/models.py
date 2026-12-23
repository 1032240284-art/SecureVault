
from datetime import datetime, timezone

from backend.database import db


class ActivityHistory(db.Model):

    __tablename__ = "activity_history"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    operation = db.Column(
        db.String(20),
        nullable=False
    )

    original_filename = db.Column(
        db.String(255),
        nullable=False
    )

    output_filename = db.Column(
        db.String(255),
        nullable=False
    )

    file_size = db.Column(
        db.Integer,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    def to_dict(self):

        return {
            "id": self.id,
            "operation": self.operation,
            "original_filename": self.original_filename,
            "output_filename": self.output_filename,
            "file_size": self.file_size,
            "status": self.status,
            "created_at": self.created_at.isoformat()
        }
