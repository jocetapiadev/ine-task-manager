import csv
from pathlib import Path
from django.core.management.base import BaseCommand, CommandError
from tasks.models import Task, UnemploymentHistory
from tasks.predictor import estimate_unemployment_trend


class Command(BaseCommand):
    help = "Importa la serie nacional ENE_OCU_P2017 y genera tareas iniciales desde el CSV oficial del INE"

    def add_arguments(self, parser):
        parser.add_argument(
            "csv_path",
            type=str,
            help="Ruta al archivo ENE_OCU_02122026122405233.csv",
        )

    def handle(self, *args, **options):
        csv_file = Path(options["csv_path"]).expanduser()
        if not csv_file.exists():
            raise CommandError(f"No se encontró el archivo: {csv_file}")

        national_series = []
        latest_regions = []
        latest_quarter_code = None

        with open(csv_file, mode="r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        p2017_rows = [r for r in rows if r["DTI_CL_INDICADOR"] == "ENE_OCU_P2017"]
        if not p2017_rows:
            raise CommandError("El CSV no contiene registros para ENE_OCU_P2017.")

        for row in p2017_rows:
            if row["DTI_CL_REGION"] == "_T" and row["DTI_CL_SEXO"] == "_T":
                national_series.append(
                    {
                        "code": row["DTI_CL_TRIMESTRE_MOVIL"],
                        "label": row["Mobile Quarter"],
                        "value": round(float(row["Value"]), 2),
                    }
                )

        latest_quarter_code = national_series[-1]["code"]
        latest_quarter_label = national_series[-1]["label"]

        for row in p2017_rows:
            if (
                row["DTI_CL_TRIMESTRE_MOVIL"] == latest_quarter_code
                and row["DTI_CL_REGION"] != "_T"
                and row["DTI_CL_SEXO"] == "_T"
            ):
                latest_regions.append(
                    {
                        "region": row["Region"],
                        "value": round(float(row["Value"]), 2),
                    }
                )

        # Limpiar historial anterior y cargar serie real ENE_OCU_P2017 (en miles de personas ocupadas)
        UnemploymentHistory.objects.all().delete()
        history_objs = [
            UnemploymentHistory(
                period=item["label"],
                rate=item["value"],
                order=idx + 1,
            )
            for idx, item in enumerate(national_series)
        ]
        UnemploymentHistory.objects.bulk_create(history_objs)

        values = [item["value"] for item in national_series]
        prediction = estimate_unemployment_trend(values)

        # Crear tareas iniciales basadas en datos reales del último trimestre disponible
        latest_regions.sort(key=lambda x: x["value"], reverse=True)
        top_region = latest_regions[0]
        bottom_region = latest_regions[-1]

        Task.objects.get_or_create(
            title=f"Validar total nacional de ocupados ({latest_quarter_label})",
            defaults={
                "description": (
                    f"Revisar el total nacional de personas ocupadas de {national_series[-1]['value']} mil "
                    f"en el trimestre móvil {latest_quarter_label} (serie ENE_OCU_P2017) respecto al periodo "
                    f"anterior ({national_series[-2]['value']} mil)."
                ),
                "status": "pendiente",
                "category": "Tasa de Desocupación",
                "trend_direction": prediction["trend"],
                "projected_rate": prediction["next_rate"],
            },
        )

        Task.objects.get_or_create(
            title=f"Comparar brecha regional de ocupación en {latest_quarter_label}",
            defaults={
                "description": (
                    f"Analizar la diferencia regional de ocupación entre {top_region['region']} "
                    f"({top_region['value']} mil ocupados) y {bottom_region['region']} "
                    f"({bottom_region['value']} mil ocupados) según serie ENE."
                ),
                "status": "pendiente",
                "category": "Variación Regional",
                "trend_direction": prediction["trend"],
                "projected_rate": prediction["next_rate"],
            },
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Importados {len(history_objs)} trimestres reales (ENE_OCU_P2017) hasta {latest_quarter_label}. "
                f"Tendencia: {prediction['trend']} | Proyección próximo trimestre: {prediction['next_rate']} mil."
            )
        )
