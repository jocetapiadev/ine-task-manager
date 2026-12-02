from django.core.management.base import BaseCommand
from tasks.models import Task, UnemploymentHistory


class Command(BaseCommand):
    help = "Carga serie histórica ENE y tareas iniciales de demostración"

    def handle(self, *args, **kwargs):
        history_data = [
            ("May-Jul 2026", 9.5, 1),
            ("Jun-Ago 2026", 9.6, 2),
            ("Jul-Sep 2026", 9.8, 3),
            ("Ago-Oct 2026", 10.0, 4),
        ]
        for period, rate, order in history_data:
            UnemploymentHistory.objects.get_or_create(
                period=period, defaults={"rate": rate, "order": order}
            )

        if not Task.objects.exists():
            Task.objects.create(
                title="Validar tasa de desocupación nacional trimestre móvil",
                description="Revisar el alza de la tasa de desocupación nacional al 10,0% en el trimestre móvil agosto-octubre y contrastar con el periodo anterior (9,8%).",
                status="pendiente",
                category="Tasa de Desocupación",
                trend_direction="alza",
                projected_rate=10.2,
            )
            Task.objects.create(
                title="Analizar brecha regional en la Región Metropolitana",
                description="Evaluar el incremento interanual en la tasa de desocupación de la Región Metropolitana (10,5%) respecto al promedio nacional.",
                status="pendiente",
                category="Variación Regional",
                trend_direction="alza",
                projected_rate=10.2,
            )
            Task.objects.create(
                title="Revisar evolución de ocupación informal",
                description="Verificar variación de personas ocupadas informales y el comportamiento en sectores comercio y construcción según boletín ENE.",
                status="completada",
                category="Empleo e Informalidad",
                trend_direction="alza",
                projected_rate=10.2,
            )
        self.stdout.write(self.style.SUCCESS("Seed ENE cargado correctamente."))
