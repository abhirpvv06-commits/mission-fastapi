from alembic import op
import sqlalchemy as sa

revision = '8e07a8aee96e'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'students',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('age', sa.Integer(), nullable=False),
        sa.Column('course', sa.String(), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(
        'ix_students_id',
        'students',
        ['id'],
        unique=False
    )

    op.create_table(
        'courses',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('course_code', sa.String(length=20), nullable=False),
        sa.Column('title', sa.String(length=15), nullable=False),
        sa.Column('credits', sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('course_code')
    )

    op.create_index(
        'ix_courses_id',
        'courses',
        ['id'],
        unique=False
    )

    op.create_table(
        'enrollment',
        sa.Column('student_id', sa.Integer(), nullable=False),
        sa.PrimaryKeyConstraint('student_id')
    )


def downgrade():
    op.drop_table('enrollment')

    op.drop_index('ix_courses_id', table_name='courses')
    op.drop_table('courses')

    op.drop_index('ix_students_id', table_name='students')
    op.drop_table('students')