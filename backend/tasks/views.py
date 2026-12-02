from django.db.models import Avg
from rest_framework import status, viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .agent import analyze_unemployment_task
from .models import Task, UnemploymentHistory, ValidationLog
from .predictor import estimate_unemployment_trend
from .serializers import TaskSerializer


def _extract_history_series(queryset):
    series = []
    candidate_fields = ("rate", "value", "unemployment_rate", "amount", "ocupados")
    for obj in queryset.order_by("id"):
        val = None
        for field in candidate_fields:
            if hasattr(obj, field) and getattr(obj, field) is not None:
                val = getattr(obj, field)
                break
        if val is None:
            for f in obj._meta.fields:
                if f.name not in ("id", "period", "quarter", "mobile_quarter", "date", "created_at"):
                    v = getattr(obj, f.name, None)
                    if isinstance(v, (int, float)):
                        val = v
                        break
        if isinstance(val, (int, float)):
            series.append(float(val))
    return series


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    def create(self, request, *args, **kwargs):
        title = request.data.get("title", "").strip()
        description = request.data.get("description", "").strip()

        if not title:
            return Response(
                {"error": "El título es obligatorio."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        word_count = len(f"{title} {description}".split())
        ai_result = analyze_unemployment_task(title, description)

        if not ai_result.get("is_consistent_with_unemployment", False):
            reason = ai_result.get(
                "reason",
                "La tarea no corresponde al dominio laboral o de ocupación (ENE).",
            )
            ValidationLog.objects.create(
                title=title,
                description=description,
                is_valid=False,
                word_count=word_count,
                reason=reason[:255],
            )
            return Response(
                {
                    "error": "La tarea no corresponde al dominio de desempleo (ENE).",
                    "detail": reason,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        history_series = _extract_history_series(UnemploymentHistory.objects.all())
        raw_trend = estimate_unemployment_trend(history_series)

        if isinstance(raw_trend, dict):
            trend_dir = raw_trend.get("trend", "estable")
            projected_val = raw_trend.get("projected_rate", 0)
        elif isinstance(raw_trend, (tuple, list)) and len(raw_trend) >= 2:
            trend_dir, projected_val = raw_trend[0], raw_trend[1]
        else:
            trend_dir, projected_val = "estable", 0

        task = Task.objects.create(
            title=title,
            description=description,
            category=ai_result.get("category", "Análisis General ENE"),
            trend_direction=trend_dir,
            projected_rate=projected_val,
        )

        ValidationLog.objects.create(
            title=title,
            description=description,
            is_valid=True,
            word_count=word_count,
            reason=f"Aprobada ({task.category})",
        )

        serializer = self.get_serializer(task)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(["GET"])
def validation_stats(request):
    logs = ValidationLog.objects.all()
    total = logs.count()
    valid_qs = logs.filter(is_valid=True)
    invalid_qs = logs.filter(is_valid=False)

    valid_count = valid_qs.count()
    invalid_count = invalid_qs.count()

    valid_avg_words = round(valid_qs.aggregate(avg=Avg("word_count"))["avg"] or 0, 1)
    invalid_avg_words = round(invalid_qs.aggregate(avg=Avg("word_count"))["avg"] or 0, 1)

    recent = [
        {
            "id": item.id,
            "title": item.title,
            "is_valid": item.is_valid,
            "word_count": item.word_count,
            "reason": item.reason,
        }
        for item in logs[:8]
    ]

    return Response(
        {
            "total": total,
            "valid_count": valid_count,
            "invalid_count": invalid_count,
            "valid_pct": round((valid_count / total) * 100, 1) if total else 0,
            "invalid_pct": round((invalid_count / total) * 100, 1) if total else 0,
            "valid_avg_words": valid_avg_words,
            "invalid_avg_words": invalid_avg_words,
            "recent": recent,
        }
    )
