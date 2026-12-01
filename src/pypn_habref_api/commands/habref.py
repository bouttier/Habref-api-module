import click

from flask.cli import with_appcontext
from sqlalchemy import func, select

from pypn_habref_api.env import db
from pypn_habref_api.models import Habref, HabrefSources, TypoRef

from .habref_v7 import import_v07, apply_v07

import logging

logger = logging.getLogger("habref_commands")


@click.group(help="Manager HabRef referentials.")
def habref():
    pass


@habref.command()
@with_appcontext
def info():
    """
    Affiche des statistiques sur le référentiel HABREF
    """
    typo_count = db.session.scalar(select(func.count()).select_from(TypoRef))
    habitat_count = db.session.scalar(select(func.count()).select_from(Habref))
    source_count = db.session.scalar(select(func.count()).select_from(HabrefSources))

    click.echo("HabRef :")
    click.echo(f"\tNombre de typologies : {typo_count}")
    click.echo(f"\tNombre d'habitats : {habitat_count}")
    click.echo(f"\tNombre de sources : {source_count}")

    if habitat_count:
        click.echo("Habitats par validité :")
        q = (
            select(Habref.fg_validite, func.count(Habref.cd_hab))
            .group_by(Habref.fg_validite)
            .order_by(Habref.fg_validite)
        )
        for fg_validite, count in db.session.execute(q).all():
            click.echo(f"\t{fg_validite} : {count}")


habref.add_command(import_v07)
habref.add_command(apply_v07)
