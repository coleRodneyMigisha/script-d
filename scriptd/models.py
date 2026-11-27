"""Database models: the entity-relationship diagram in docs/design.md section 1, plus course units (CR-03).

Design decisions DM-1 to DM-9 and integrity rules are cited where the code enforces them. Rules that need more than
one row (for example "exactly one correct MCQ option") are checked by the forms in T17-T22, not here.
"""
from datetime import datetime, timezone
from decimal import Decimal

import sqlalchemy as sa
from flask import current_app
from flask_login import UserMixin
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import TypeDecorator
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db

ROLES = ("lecturer", "student")
QUESTION_TYPES = ("mcq", "true_false", "exact_text", "numeric")
ASSESSMENT_TYPES = ("test", "assignment", "exam")
ASSESSMENT_STATUSES = ("draft", "published")


def utcnow() -> datetime:
    """Current time in UTC, stored without tzinfo (DM-8: the database holds UTC only)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


def one_of(column: str, values: tuple[str, ...], name: str) -> sa.CheckConstraint:
    allowed = ", ".join(f"'{v}'" for v in values)
    return sa.CheckConstraint(f"{column} IN ({allowed})", name=name)


class ExactDecimal(TypeDecorator):
    """Decimal stored as text, so tolerances survive SQLite unchanged (design 2.2: exact decimal arithmetic)."""

    impl = sa.String(40)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        return None if value is None else str(Decimal(value))

    def process_result_value(self, value, dialect):
        return None if value is None else Decimal(value)


# ---------------------------------------------------------------- people
class User(UserMixin, db.Model):
    """Lecturers and students share one table (DM-1); self-registration needs a number on the pre-loaded list (CR-05, RegistrationNumber)."""

    __tablename__ = "user"
    __table_args__ = (one_of("role", ROLES, "ck_user_role"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(sa.String(50), unique=True)
    password_hash: Mapped[str] = mapped_column(sa.String(255))
    role: Mapped[str] = mapped_column(sa.String(10))
    display_name: Mapped[str] = mapped_column(sa.String(100))

    def set_password(self, password: str) -> None:
        method = current_app.config.get("PASSWORD_HASH_METHOD", "scrypt")  # tests use a faster method
        self.password_hash = generate_password_hash(password, method=method)  # US-01 AC3: hashed, never plain

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_lecturer(self) -> bool:
        return self.role == "lecturer"

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"


# ---------------------------------------------------------------- course units (CR-03)
lecturer_unit = sa.Table(
    "lecturer_unit",
    db.metadata,
    sa.Column("user_id", sa.ForeignKey("user.id", ondelete="CASCADE"), primary_key=True),
    sa.Column("course_unit_id", sa.ForeignKey("course_unit.id", ondelete="CASCADE"), primary_key=True),
)
enrolment = sa.Table(
    "enrolment",
    db.metadata,
    sa.Column("user_id", sa.ForeignKey("user.id", ondelete="CASCADE"), primary_key=True),
    sa.Column("course_unit_id", sa.ForeignKey("course_unit.id", ondelete="CASCADE"), primary_key=True),
)


class CourseUnit(db.Model):
    """A course unit. A lecturer may teach several and a unit may have several lecturers (CR-03)."""

    __tablename__ = "course_unit"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(sa.String(20), unique=True)
    name: Mapped[str] = mapped_column(sa.String(100))

    lecturers: Mapped[list[User]] = relationship(secondary=lecturer_unit, order_by="User.display_name")
    students: Mapped[list[User]] = relationship(secondary=enrolment, order_by="User.display_name")

    def __repr__(self):
        return f"<CourseUnit {self.code}>"


# ---------------------------------------------------------------- pre-loaded registration numbers (CR-05)
registration_unit = sa.Table(
    "registration_unit",
    db.metadata,
    sa.Column("registration_number_id", sa.ForeignKey("registration_number.id", ondelete="CASCADE"), primary_key=True),
    sa.Column("course_unit_id", sa.ForeignKey("course_unit.id", ondelete="CASCADE"), primary_key=True),
)


class RegistrationNumber(db.Model):
    """A number that may sign up, loaded before anyone registers (CR-05). Claimed once: `claimed_by_id` is then set.

    `role` is stored on the list and must agree with the number's format. `units` are the course units a student
    is enrolled in on sign-up (empty for lecturers, who add or join units themselves, CR-04).
    """

    __tablename__ = "registration_number"
    __table_args__ = (one_of("role", ROLES, "ck_registration_number_role"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    number: Mapped[str] = mapped_column(sa.String(20), unique=True)
    role: Mapped[str] = mapped_column(sa.String(10))
    claimed_by_id: Mapped[int | None] = mapped_column(sa.ForeignKey("user.id", ondelete="SET NULL"), unique=True)

    claimed_by: Mapped[User | None] = relationship()
    units: Mapped[list[CourseUnit]] = relationship(secondary=registration_unit, order_by="CourseUnit.code")

    def __repr__(self):
        return f"<RegistrationNumber {self.number} ({self.role})>"


# ---------------------------------------------------------------- course content and question bank
assessment_topic = sa.Table(
    "assessment_topic",
    db.metadata,
    sa.Column("assessment_id", sa.ForeignKey("assessment.id", ondelete="CASCADE"), primary_key=True),
    sa.Column("topic_id", sa.ForeignKey("topic.id", ondelete="RESTRICT"), primary_key=True),
)


class Topic(db.Model):
    """A topic covered in one week of the single course (DM-2, US-03)."""

    __tablename__ = "topic"
    __table_args__ = (
        sa.CheckConstraint("week BETWEEN 1 AND 15", name="ck_topic_week"),
        sa.CheckConstraint("length(trim(title)) BETWEEN 1 AND 100", name="ck_topic_title"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    course_unit_id: Mapped[int] = mapped_column(sa.ForeignKey("course_unit.id", ondelete="RESTRICT"))
    week: Mapped[int]
    title: Mapped[str] = mapped_column(sa.String(100))

    course_unit: Mapped[CourseUnit] = relationship()

    questions: Mapped[list["Question"]] = relationship(back_populates="topic", passive_deletes="all")

    def __repr__(self):
        return f"<Topic W{self.week} {self.title!r}>"


class Question(db.Model):
    """A question in the bank, tagged with one topic (US-04)."""

    __tablename__ = "question"
    __table_args__ = (
        one_of("type", QUESTION_TYPES, "ck_question_type"),
        sa.CheckConstraint("marks >= 1", name="ck_question_marks"),
        sa.CheckConstraint("tolerance IS NULL OR type = 'numeric'", name="ck_question_tolerance"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    # integrity rule 5: a topic that a question uses cannot be deleted
    topic_id: Mapped[int] = mapped_column(sa.ForeignKey("topic.id", ondelete="RESTRICT"))
    created_by: Mapped[int] = mapped_column(sa.ForeignKey("user.id"))
    type: Mapped[str] = mapped_column(sa.String(12))
    body: Mapped[str] = mapped_column(sa.Text)
    marks: Mapped[int]
    correct_answer: Mapped[str | None] = mapped_column(sa.String(255))  # null for MCQ (DM-3)
    tolerance: Mapped[Decimal | None] = mapped_column(ExactDecimal)  # numeric only

    topic: Mapped[Topic] = relationship(back_populates="questions")
    author: Mapped[User] = relationship()
    options: Mapped[list["Option"]] = relationship(
        back_populates="question", order_by="Option.position", cascade="all, delete-orphan")

    def guide_answer(self) -> str | None:
        """The answer a marking guide copies from this question (DM-4): the correct option's id for MCQ."""
        if self.type == "mcq":
            correct = [o for o in self.options if o.is_correct]
            return str(correct[0].id) if len(correct) == 1 else None
        return self.correct_answer

    def __repr__(self):
        return f"<Question {self.id} {self.type}>"


class Option(db.Model):
    """One choice of a multiple-choice question; the correct one carries is_correct (DM-3)."""

    __tablename__ = "question_option"
    __table_args__ = (
        sa.UniqueConstraint("question_id", "position", name="uq_option_position"),
        sa.CheckConstraint("position BETWEEN 1 AND 6", name="ck_option_position"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    question_id: Mapped[int] = mapped_column(sa.ForeignKey("question.id", ondelete="CASCADE"))
    position: Mapped[int]
    text: Mapped[str] = mapped_column(sa.String(255))
    is_correct: Mapped[bool] = mapped_column(default=False)

    question: Mapped[Question] = relationship(back_populates="options")


# ---------------------------------------------------------------- assessments and marking guides
class Assessment(db.Model):
    """A test, assignment or exam built from topics (US-05)."""

    __tablename__ = "assessment"
    __table_args__ = (
        one_of("type", ASSESSMENT_TYPES, "ck_assessment_type"),
        one_of("status", ASSESSMENT_STATUSES, "ck_assessment_status"),
        sa.CheckConstraint("deadline > opens_at", name="ck_assessment_deadline"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    course_unit_id: Mapped[int] = mapped_column(sa.ForeignKey("course_unit.id", ondelete="RESTRICT"))
    created_by: Mapped[int] = mapped_column(sa.ForeignKey("user.id"))
    type: Mapped[str] = mapped_column(sa.String(10))
    title: Mapped[str] = mapped_column(sa.String(150))
    opens_at: Mapped[datetime]  # UTC (DM-8)
    deadline: Mapped[datetime]  # UTC, inclusive (design 2.4)
    status: Mapped[str] = mapped_column(sa.String(10), default="draft")
    results_released: Mapped[bool] = mapped_column(default=False)

    course_unit: Mapped[CourseUnit] = relationship()
    author: Mapped[User] = relationship()
    topics: Mapped[list[Topic]] = relationship(secondary=assessment_topic, order_by="Topic.week")
    items: Mapped[list["AssessmentQuestion"]] = relationship(
        back_populates="assessment", order_by="AssessmentQuestion.position", cascade="all, delete-orphan")
    guide: Mapped["MarkingGuide | None"] = relationship(back_populates="assessment", cascade="all, delete-orphan")
    submissions: Mapped[list["Submission"]] = relationship(back_populates="assessment")

    @property
    def questions(self) -> list[Question]:
        return [item.question for item in self.items]

    @property
    def total_marks(self) -> int:
        """US-05 AC3: the sum of the included questions' marks."""
        return sum(q.marks for q in self.questions)

    def is_open(self, at: datetime) -> bool:
        """Design 2.4: accepted when opens_at <= server time <= deadline."""
        return self.opens_at <= at <= self.deadline

    def __repr__(self):
        return f"<Assessment {self.id} {self.type} {self.status}>"


class AssessmentQuestion(db.Model):
    """A question placed in an assessment, in order."""

    __tablename__ = "assessment_question"
    __table_args__ = (sa.UniqueConstraint("assessment_id", "position", name="uq_assessment_question_position"),)

    assessment_id: Mapped[int] = mapped_column(sa.ForeignKey("assessment.id", ondelete="CASCADE"), primary_key=True)
    question_id: Mapped[int] = mapped_column(sa.ForeignKey("question.id", ondelete="RESTRICT"), primary_key=True)
    position: Mapped[int]

    assessment: Mapped[Assessment] = relationship(back_populates="items")
    question: Mapped[Question] = relationship()


class MarkingGuide(db.Model):
    """One guide per assessment (US-07); version rises at each correction (DM-5)."""

    __tablename__ = "marking_guide"
    __table_args__ = (sa.CheckConstraint("version >= 1", name="ck_guide_version"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    assessment_id: Mapped[int] = mapped_column(sa.ForeignKey("assessment.id", ondelete="CASCADE"), unique=True)
    version: Mapped[int] = mapped_column(default=1)
    updated_at: Mapped[datetime] = mapped_column(default=utcnow)

    assessment: Mapped[Assessment] = relationship(back_populates="guide")
    entries: Mapped[list["GuideEntry"]] = relationship(back_populates="guide", cascade="all, delete-orphan")

    def entry_for(self, question_id: int) -> "GuideEntry | None":
        return next((e for e in self.entries if e.question_id == question_id), None)


class GuideEntry(db.Model):
    """The answer, tolerance and marks the engine uses for one question, copied at publication (DM-4)."""

    __tablename__ = "guide_entry"
    __table_args__ = (
        sa.UniqueConstraint("guide_id", "question_id", name="uq_guide_entry_question"),
        sa.CheckConstraint("marks >= 1", name="ck_guide_entry_marks"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    guide_id: Mapped[int] = mapped_column(sa.ForeignKey("marking_guide.id", ondelete="CASCADE"))
    question_id: Mapped[int] = mapped_column(sa.ForeignKey("question.id", ondelete="RESTRICT"))
    correct_answer: Mapped[str] = mapped_column(sa.String(255))  # option id, true/false, text or number
    tolerance: Mapped[Decimal | None] = mapped_column(ExactDecimal)
    marks: Mapped[int]

    guide: Mapped[MarkingGuide] = relationship(back_populates="entries")
    question: Mapped[Question] = relationship()


# ---------------------------------------------------------------- submissions and marks
class Submission(db.Model):
    """One submission per student per assessment (DM-6, A-02)."""

    __tablename__ = "submission"
    __table_args__ = (sa.UniqueConstraint("assessment_id", "student_id", name="uq_submission_once"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    assessment_id: Mapped[int] = mapped_column(sa.ForeignKey("assessment.id", ondelete="RESTRICT"))
    student_id: Mapped[int] = mapped_column(sa.ForeignKey("user.id"))
    submitted_at: Mapped[datetime] = mapped_column(default=utcnow)  # server time, UTC
    total_marks: Mapped[int] = mapped_column(default=0)  # DM-9: recomputed after marking or override

    assessment: Mapped[Assessment] = relationship(back_populates="submissions")
    student: Mapped[User] = relationship()
    answers: Mapped[list["Answer"]] = relationship(back_populates="submission", cascade="all, delete-orphan")

    def recompute_total(self) -> int:
        """R-6: the total is the sum of the final marks."""
        self.total_marks = sum(a.final_marks or 0 for a in self.answers)
        return self.total_marks


class Answer(db.Model):
    """A student's response to one question, with its automatic mark and any override (DM-7)."""

    __tablename__ = "answer"
    __table_args__ = (
        sa.UniqueConstraint("submission_id", "question_id", name="uq_answer_question"),
        sa.CheckConstraint("auto_marks IS NULL OR auto_marks >= 0", name="ck_answer_auto_marks"),
        # integrity rule 4 (lower bound and reason; the upper bound needs the question, so the app checks it)
        sa.CheckConstraint("override_marks IS NULL OR (override_marks >= 0 AND override_reason IS NOT NULL "
                           "AND length(trim(override_reason)) > 0)",
                           name="ck_answer_override"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    submission_id: Mapped[int] = mapped_column(sa.ForeignKey("submission.id", ondelete="CASCADE"))
    question_id: Mapped[int] = mapped_column(sa.ForeignKey("question.id", ondelete="RESTRICT"))
    response: Mapped[str | None] = mapped_column(sa.String(1000))
    auto_marks: Mapped[int | None]
    guide_version: Mapped[int | None]  # version that produced auto_marks (DM-5)
    override_marks: Mapped[int | None]
    override_reason: Mapped[str | None] = mapped_column(sa.String(255))
    overridden_at: Mapped[datetime | None]

    submission: Mapped[Submission] = relationship(back_populates="answers")
    question: Mapped[Question] = relationship()

    @property
    def final_marks(self) -> int | None:
        """R-5: the override when set, otherwise the automatic mark."""
        return self.override_marks if self.override_marks is not None else self.auto_marks


def build_guide(assessment: Assessment) -> MarkingGuide:
    """Copy each question's answer, tolerance and marks into the assessment's guide (DM-4, integrity rule 2)."""
    guide = MarkingGuide(version=1, updated_at=utcnow())
    assessment.guide = guide  # set from the assessment side: SQLAlchemy 2 does not cascade through backrefs
    for q in assessment.questions:
        guide.entries.append(GuideEntry(question=q, correct_answer=q.guide_answer(), tolerance=q.tolerance,
                                        marks=q.marks))
    return guide
