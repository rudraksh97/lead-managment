"""initial_migration

Revision ID: 4746897bb5ac
Revises: 
Create Date: 2026-07-10 19:39:49.112784

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4746897bb5ac'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Attorneys table
    op.create_table(
        'attorneys',
        sa.Column('id', sa.dialects.postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('hashed_password', sa.String(), nullable=False),
        sa.Column('current_pending_leads', sa.Integer(), nullable=False, default=0),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False)
    )
    op.create_index(op.f('ix_attorneys_email'), 'attorneys', ['email'], unique=True)

    # Leads table
    op.create_table(
        'leads',
        sa.Column('id', sa.dialects.postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('first_name', sa.String(), nullable=False),
        sa.Column('last_name', sa.String(), nullable=False),
        sa.Column('email', sa.String(), nullable=False),
        sa.Column('resume_path', sa.String(), nullable=False),
        sa.Column('state', sa.Enum('PENDING', 'REACHED_OUT', name='leadstate'), nullable=False),
        sa.Column('attorney_id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('idempotency_key', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['attorney_id'], ['attorneys.id'], )
    )
    op.create_index(op.f('ix_leads_idempotency_key'), 'leads', ['idempotency_key'], unique=True)

    # Email Notifications table
    op.create_table(
        'email_notifications',
        sa.Column('id', sa.dialects.postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('lead_id', sa.dialects.postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('type', sa.Enum('PROSPECT', 'ATTORNEY', name='emailtype'), nullable=False),
        sa.Column('status', sa.Enum('PENDING', 'SENT', 'FAILED', name='emailstatus'), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['lead_id'], ['leads.id'], )
    )

    pass


def downgrade() -> None:
    op.drop_table('email_notifications')
    op.drop_index(op.f('ix_leads_idempotency_key'), table_name='leads')
    op.drop_table('leads')
    op.drop_index(op.f('ix_attorneys_email'), table_name='attorneys')
    op.drop_table('attorneys')
    op.execute('DROP TYPE leadstate')
    op.execute('DROP TYPE emailtype')
    op.execute('DROP TYPE emailstatus')
