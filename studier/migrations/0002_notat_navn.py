"""Story 7.3 (FR-32, AD-14): `Notat.navn`, fylt med filnavnet uten endelse for notater som finnes."""

from pathlib import PurePosixPath

from django.db import migrations, models


def navn_fra_fil(originalnavn):
    """Samme regel som `studier.services.notater.navn_fra_fil`. En test sjekker at de er like."""
    stamme = PurePosixPath(originalnavn).stem.strip()
    return (stamme or originalnavn.strip() or "Notat")[:100]


def fyll_navn(apps, schema_editor):
    Notat = apps.get_model("studier", "Notat")
    for notat in Notat.objects.only("pk", "originalnavn").iterator():
        Notat.objects.filter(pk=notat.pk).update(navn=navn_fra_fil(notat.originalnavn))


class Migration(migrations.Migration):
    dependencies = [
        ("studier", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="notat",
            name="navn",
            field=models.CharField(default="", max_length=100),
            preserve_default=False,
        ),
        migrations.RunPython(fyll_navn, migrations.RunPython.noop),
    ]
