"""add student age check constraint

Revision ID: 89888308ce72
Revises: 
Create Date: 2026-12-14 17:43:12.767696

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '89888308ce72'
down_revision: Union[str, Sequence[str], None] = '8e07a8aee96e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
  with op.batch_alter_table("students") as batch_op:
     batch_op.create_check_constraint("check_student_age","age>=1")


def downgrade() -> None:
     with op.batch_alter_table("students") as batch_op:
        batch_op.drop_constraint("check_student_age", type_="check")