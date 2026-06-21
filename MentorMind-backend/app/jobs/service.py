import json
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.jobs.models import BackgroundJob
from app.users.models import User


class JobService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, user: User | None, job_type: str, payload: dict[str, object]) -> BackgroundJob:
        job = BackgroundJob(user_id=user.id if user else None, job_type=job_type, status="queued", input_json=json.dumps(payload))
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def complete(self, job: BackgroundJob, result: dict[str, object]) -> BackgroundJob:
        job.status = "completed"
        job.result_json = json.dumps(result)
        self.db.commit()
        self.db.refresh(job)
        return job

    def fail(self, job: BackgroundJob, error: str) -> BackgroundJob:
        job.status = "failed"
        job.error = error
        self.db.commit()
        self.db.refresh(job)
        return job

    def get_for_user(self, user: User, job_id: UUID) -> BackgroundJob:
        job = self.db.get(BackgroundJob, job_id)
        if job is None or job.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
        return job

