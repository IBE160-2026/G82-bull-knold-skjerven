"""Story 7.2 (AD-6): `Okt.emne` er alltid satt, og `Okt.notat` kan være tom ved øving for et emne."""

import django.db.models.deletion
from django.db import migrations, models


def fyll_emne(apps, schema_editor):
    Okt = apps.get_model("studier", "Okt")
    for okt in Okt.objects.select_related("notat").only("pk", "notat__emne_id").iterator():
        Okt.objects.filter(pk=okt.pk).update(emne_id=okt.notat.emne_id)


class Migration(migrations.Migration):
    dependencies = [
        ("studier", "0002_notat_navn"),
    ]

    operations = [
        migrations.AddField(
            model_name="okt",
            name="emne",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="okter",
                to="studier.emne",
            ),
        ),
        migrations.RunPython(fyll_emne, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="okt",
            name="emne",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name="okter",
                to="studier.emne",
            ),
        ),
        migrations.AlterField(
            model_name="okt",
            name="notat",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="okter",
                to="studier.notat",
            ),
        ),
        migrations.AddConstraint(
            model_name="okt",
            constraint=models.CheckConstraint(
                condition=models.Q(("notat__isnull", False), ("type", "oving"), _connector="OR"),
                name="okt_uten_notat_bare_for_oving",
            ),
        ),
        migrations.AddConstraint(
            model_name="okt",
            constraint=models.UniqueConstraint(
                condition=models.Q(("notat__isnull", True), ("status", "pabegynt"), ("type", "oving")),
                fields=("emne",),
                name="okt_en_pabegynt_oving_per_emne",
            ),
        ),
    ]
