"""major refactor

Revision ID: 3df9c9d82c6f
Revises: 404ccc422052
Create Date: 2025-05-23 17:35:08.072887

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '3df9c9d82c6f'
down_revision: Union[str, None] = 'dbded092e963'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    # 1. Create new schema
    op.execute("CREATE SCHEMA ab_test")

    # 2. Create new tables
    op.create_table(
        'criterion',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('alias', sa.Text(), nullable=False),
        sa.Column('name', sa.Text(), nullable=False),
        sa.Column('prompt_system', sa.Text(), nullable=False),
        sa.Column('prompt_user', sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('alias'),
        schema='ranking'
    )
    op.create_table(
        'weighting',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('name', sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        schema='ranking'
    )
    op.create_table(
        'test_criterion',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('criterion_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.Text(), nullable=False),
        sa.Column('prompt_system', sa.Text(), nullable=False),
        sa.Column('prompt_user', sa.Text(), nullable=False),
        sa.Column('creation_date', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['criterion_id'], ['ranking.criterion.id'], ),
        sa.PrimaryKeyConstraint('id'),
        schema='ab_test'
    )
    op.create_table(
        'weighting_criterion',
        sa.Column('criterion_id', sa.Integer(), nullable=False),
        sa.Column('weighting_id', sa.Integer(), nullable=False),
        sa.Column('weight', sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(['criterion_id'], ['ranking.criterion.id'], ),
        sa.ForeignKeyConstraint(['weighting_id'], ['ranking.weighting.id'], ),
        sa.PrimaryKeyConstraint('criterion_id', 'weighting_id'),
        schema='ranking'
    )
    op.create_table(
        'historique_duels_test',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('document_1_id', sa.BigInteger(), nullable=False),
        sa.Column('document_2_id', sa.BigInteger(), nullable=False),
        sa.Column('winner_id', sa.BigInteger(), nullable=True),
        sa.Column('test_id', sa.Integer(), nullable=False),
        sa.Column('timestamp_duel', sa.DateTime(), nullable=False),
        sa.Column('done', sa.Boolean(), nullable=False),
        sa.Column('has_failed', sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(['document_1_id'], ['library.documents.id'], ),
        sa.ForeignKeyConstraint(['document_2_id'], ['library.documents.id'], ),
        sa.ForeignKeyConstraint(['test_id'], ['ab_test.test_criterion.id'], ),
        sa.ForeignKeyConstraint(['winner_id'], ['library.documents.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('document_1_id', 'document_2_id', 'test_id'),
        schema='ab_test'
    )
    op.create_table(
        'score_document_test',
        sa.Column('test_id', sa.Integer(), nullable=False),
        sa.Column('document_id', sa.BigInteger(), nullable=False),
        sa.Column('elo', sa.Float(), nullable=True),
        sa.Column('score', sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(['document_id'], ['library.documents.id'], ),
        sa.ForeignKeyConstraint(['test_id'], ['ab_test.test_criterion.id'], ),
        sa.PrimaryKeyConstraint('test_id', 'document_id'),
        schema='ab_test'
    )
    op.create_table(
        'selected_docs_test',
        sa.Column('test_id', sa.Integer(), nullable=False),
        sa.Column('document_id', sa.BigInteger(), nullable=False),
        sa.ForeignKeyConstraint(['document_id'], ['library.documents.id'], ),
        sa.ForeignKeyConstraint(['test_id'], ['ab_test.test_criterion.id'], ),
        sa.PrimaryKeyConstraint('test_id', 'document_id'),
        schema='ab_test'
    )

    # 3. Add new columns to existing tables
    op.drop_constraint('score_documents_pkey', 'score_documents', schema='ranking', type_='primary')

    op.alter_column('publications', "id_original", new_column_name="original_id", schema='library')

    op.add_column(
        'score_documents', sa.Column('document_id', sa.Integer, sa.ForeignKey('library.documents.id'), nullable=True),
        schema='ranking'
    )
    op.add_column(
        'score_documents', sa.Column('criterion_id', sa.Integer, sa.ForeignKey('ranking.criterion.id'), nullable=True),
        schema='ranking'
    )
    op.add_column('score_documents', sa.Column('elo', sa.Float, nullable=True), schema='ranking')
    op.add_column('score_documents', sa.Column('score', sa.Float, nullable=True), schema='ranking')
    op.alter_column('score_documents', 'id_document', schema='ranking', nullable=True)

    op.add_column(
        'historique_duels', sa.Column('criterion_id', sa.Integer, sa.ForeignKey('ranking.criterion.id'), nullable=True),
        schema='ranking'
    )
    op.add_column('historique_duels', sa.Column('done', sa.Boolean, nullable=True), schema='ranking')
    op.execute("UPDATE ranking.historique_duels SET done = true")

    # 4. Data migration from old wide columns to normalized format
    old_criteria = [
        'etape_marquante_ita',
        'ancien_pertinent_actuel',
        'impact_economique',
        'impact_environnemental',
        'impact_social',
        'effet_large_acteurs',
        'reponse_enjeux_acta',
        'accessible_non_experts',
        'mise_en_oeuvre_locale',
        'exemplarite_valeur_technique'
    ]

    conn = op.get_bind()

    for alias in old_criteria:
        conn.execute(
            sa.sql.text(
                """
                INSERT INTO ranking.criterion (alias, name, prompt_system, prompt_user)
                VALUES (:alias, :name, '', '')
                """
            ),
            {"alias": alias, "name": alias.replace('_', ' ').capitalize()}
        )

        conn.execute(
            sa.sql.text(
                f"""
                INSERT INTO ranking.score_documents (document_id, criterion_id, elo, score)
                SELECT id_document, c.id, sd.{alias}_elo, sd.{alias}_score
                FROM ranking.score_documents AS sd, ranking.criterion AS c
                WHERE c.alias = :alias AND (sd.{alias}_elo IS NOT NULL OR sd.{alias}_score IS NOT NULL)
            """
            ),
            {"alias": alias}
        )

        conn.execute(
            sa.sql.text(
                """
                UPDATE ranking.historique_duels hd
                SET criterion_id = c.id FROM ranking.criterion c
                WHERE hd.comparison_criterion = :alias AND c.alias = :alias
                """
            ),
            {"alias": alias}
        )

        conn.execute(
            sa.sql.text(
                """
                UPDATE ranking.historique_duels hd
                SET done = (winner_id IS NOT NULL)
                """
            ),
            {"alias": alias}
        )

    # Drop old wide columns
    for suffix in ('elo', 'score'):
        for alias in old_criteria:
            op.drop_column('score_documents', f"{alias}_{suffix}", schema='ranking')

    op.drop_column('score_documents', 'global_score', schema='ranking')
    op.drop_column('score_documents', 'id_document', schema='ranking')
    op.drop_column('historique_duels', 'comparison_criterion', schema='ranking')
    op.drop_column('historique_duels', 'justification', schema='ranking')

    # Remove rows with NULL scores (after wide columns are gone)
    conn.execute(
        sa.sql.text(
            """
            DELETE
            FROM ranking.score_documents
            WHERE elo IS NULL
              AND score IS NULL
            """
        )
    )

    # Finalize schema: add constraints
    op.alter_column('score_documents', 'document_id', schema='ranking', nullable=False)
    op.alter_column('score_documents', 'criterion_id', schema='ranking', nullable=False)
    op.alter_column('historique_duels', 'criterion_id', schema='ranking', nullable=False)
    op.create_primary_key('pk_score_documents', 'score_documents', ['document_id', 'criterion_id'], schema='ranking')
    op.create_unique_constraint(
        'uq_document1_document2_criterion',
        'historique_duels',
        ['document_1_id', 'document_2_id', 'criterion_id'],
        schema='ranking'
    )


def downgrade() -> None:
    """Downgrade schema."""
    # ### commands auto generated by Alembic - please adjust! ###
    # ### end Alembic commands ###
    op.execute("DROP SCHEMA ab_test CASCADE")
