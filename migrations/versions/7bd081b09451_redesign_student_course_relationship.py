"""redesign student course relationship

Revision ID: 7bd081b09451
Revises: 89888308ce72
Create Date: 2026-12-19 18:36:47.044558

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7bd081b09451'
down_revision: Union[str, Sequence[str], None] = '89888308ce72'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # Step 1: Rebuild courses table
    op.create_table(
        "courses_new",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("course_code", sa.String(), nullable=False),
        sa.Column("title", sa.String(), nullable=False),
        sa.Column("credits", sa.Integer(), nullable=True),
        sa.UniqueConstraint("course_code", name="uq_courses_course_code")
    )

    # Step 2: Copy existing course records
    op.execute("""
        INSERT INTO courses_new (id, course_code, title, credits)
        SELECT id, course_code, title, credits
        FROM courses
    """)

    # Step 3: Replace old table
    op.drop_table("courses")
    op.rename_table("courses_new", "courses")
    op.create_index("ix_courses_id", "courses", ["id"])

    # Step 4: Transfer distinct course names
    op.execute("""
    INSERT INTO courses (course_code, title, credits)
    SELECT DISTINCT course, course, NULL::INTEGER
    FROM students
    WHERE course IS NOT NULL
""")
    # Temporary table to preserve relationships during migration
    op.create_table(
    "enrollment_staging",
    sa.Column("student_id", sa.Integer(), nullable=False),
    sa.Column("course_id", sa.Integer(), nullable=False),
    sa.Column("enrollment_date", sa.Date(), nullable=True)
)

     # Step 5: Transfer student-course relationships
    op.execute("""
        INSERT INTO enrollment_staging (student_id, course_id, enrollment_date)
        SELECT students.id, courses.id, NULL
        FROM students
        JOIN courses
        ON students.course = courses.title
        """)
    
   
    # Step 6: Update students table
    with op.batch_alter_table("students", recreate="always") as batch_op:
       batch_op.add_column(
            sa.Column("email", sa.String(), nullable=True)
            )
       batch_op.create_unique_constraint(
           "uq_students_email",["email"]
           )
       batch_op.drop_column("course")

    # Step 7: Create final enrollment table
    op.drop_table("enrollment")
    op.create_table(
    "enrollment",
    sa.Column("student_id", sa.Integer(), nullable=False),
    sa.Column("course_id", sa.Integer(), nullable=False),
    sa.Column("enrollment_date", sa.Date(), nullable=True),

    sa.ForeignKeyConstraint(
        ["student_id"], ["students.id"],
        name="fk_enrollment_student",
        ondelete="CASCADE"
    ),
    sa.ForeignKeyConstraint(
        ["course_id"], ["courses.id"],
        name="fk_enrollment_course",
        ondelete="CASCADE"
    ),
    sa.PrimaryKeyConstraint(
        "student_id", "course_id",
        name="pk_enrollment"
    )
)

   # Step 8: Copy preserved relationships
    op.execute("""
    INSERT INTO enrollment (student_id, course_id, enrollment_date)
    SELECT student_id, course_id, enrollment_date
    FROM enrollment_staging
""")
    # Step 9: Remove temporary table
    op.drop_table("enrollment_staging")


def downgrade() -> None:

    # Step 1: Check for multiple enrollments
    connection = op.get_bind()

    multiple_courses = connection.execute(
        sa.text("""
            SELECT student_id
            FROM enrollment
            GROUP BY student_id
            HAVING COUNT(*) > 1
        """)
    ).first()

    if multiple_courses:
        raise RuntimeError(
            "Cannot downgrade: a student has multiple course enrollments."
        )
    students_without_courses = connection.execute(
            sa.text("""
                SELECT students.id
                FROM students
                LEFT JOIN enrollment
                    ON students.id = enrollment.student_id
                WHERE enrollment.student_id IS NULL
                LIMIT 1
            """)
        ).first()
    if students_without_courses:
            raise RuntimeError(
                "Cannot downgrade: a student has no course enrollment."
            )

    # Step 2: Add the old course column
    op.add_column(
        "students",
        sa.Column("course", sa.String(), nullable=True)
    )

    # Step 3: Restore student course values
    op.execute("""
        UPDATE students
        SET course = (
            SELECT courses.title
            FROM enrollment
            JOIN courses
            ON enrollment.course_id = courses.id
            WHERE enrollment.student_id = students.id
        )
    """)

    # Step 4: Remove enrollment before rebuilding students
    op.drop_table("enrollment")

    # Step 5: Restore original student schema
    with op.batch_alter_table("students", recreate="always") as batch_op:
        batch_op.alter_column(
            "course",
            existing_type=sa.String(),
            nullable=False
        )
        batch_op.drop_column("email")

    # Step 6: Restore original courses table
    op.drop_table("courses")

    op.create_table(
        "courses",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("course_code", sa.String(length=20), nullable=False),
        sa.Column("title", sa.String(length=15), nullable=False),
        sa.Column("credits", sa.Integer(), nullable=False)
    )
    op.create_index("ix_courses_id", "courses", ["id"])