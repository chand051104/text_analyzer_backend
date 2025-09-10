"""Fix foreign key constraints with cascade delete

Revision ID: 73bd15f16a14
Revises: 26e03d022bcf
Create Date: 2025-09-10 10:57:15.885491

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = '73bd15f16a14'           # from generated migration
down_revision = '26e03d022bcf'      # from initial migration file
branch_labels = None
depends_on = None


def upgrade():
    # Drop existing foreign key constraints and recreate with CASCADE
    op.drop_constraint('submissions_user_id_fkey', 'submissions', type_='foreignkey')
    op.drop_constraint('paragraphs_submission_id_fkey', 'paragraphs', type_='foreignkey')
    op.drop_constraint('word_frequencies_user_id_fkey', 'word_frequencies', type_='foreignkey')
    op.drop_constraint('paragraph_word_frequencies_word_frequency_id_fkey', 'paragraph_word_frequencies', type_='foreignkey')
    op.drop_constraint('paragraph_word_frequencies_paragraph_id_fkey', 'paragraph_word_frequencies', type_='foreignkey')
    
    # Recreate with CASCADE DELETE
    op.create_foreign_key(
        'submissions_user_id_fkey', 
        'submissions', 'users', 
        ['user_id'], ['id'], 
        ondelete='CASCADE'
    )
    
    op.create_foreign_key(
        'paragraphs_submission_id_fkey', 
        'paragraphs', 'submissions', 
        ['submission_id'], ['id'], 
        ondelete='CASCADE'
    )
    
    op.create_foreign_key(
        'word_frequencies_user_id_fkey', 
        'word_frequencies', 'users', 
        ['user_id'], ['id'], 
        ondelete='CASCADE'
    )
    
    op.create_foreign_key(
        'paragraph_word_frequencies_word_frequency_id_fkey', 
        'paragraph_word_frequencies', 'word_frequencies', 
        ['word_frequency_id'], ['id'], 
        ondelete='CASCADE'
    )
    
    op.create_foreign_key(
        'paragraph_word_frequencies_paragraph_id_fkey', 
        'paragraph_word_frequencies', 'paragraphs', 
        ['paragraph_id'], ['id'], 
        ondelete='CASCADE'
    )


def downgrade():
    # Recreate without CASCADE (original constraints)
    op.drop_constraint('submissions_user_id_fkey', 'submissions', type_='foreignkey')
    op.drop_constraint('paragraphs_submission_id_fkey', 'paragraphs', type_='foreignkey')
    op.drop_constraint('word_frequencies_user_id_fkey', 'word_frequencies', type_='foreignkey')
    op.drop_constraint('paragraph_word_frequencies_word_frequency_id_fkey', 'paragraph_word_frequencies', type_='foreignkey')
    op.drop_constraint('paragraph_word_frequencies_paragraph_id_fkey', 'paragraph_word_frequencies', type_='foreignkey')
    
    op.create_foreign_key('submissions_user_id_fkey', 'submissions', 'users', ['user_id'], ['id'])
    op.create_foreign_key('paragraphs_submission_id_fkey', 'paragraphs', 'submissions', ['submission_id'], ['id'])
    op.create_foreign_key('word_frequencies_user_id_fkey', 'word_frequencies', 'users', ['user_id'], ['id'])
    op.create_foreign_key('paragraph_word_frequencies_word_frequency_id_fkey', 'paragraph_word_frequencies', 'word_frequencies', ['word_frequency_id'], ['id'])
    op.create_foreign_key('paragraph_word_frequencies_paragraph_id_fkey', 'paragraph_word_frequencies', 'paragraphs', ['paragraph_id'], ['id'])