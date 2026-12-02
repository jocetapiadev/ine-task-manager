from django.test import TestCase
from rest_framework import status
from rest_framework.test import APIClient

from .agent import analyze_unemployment_task, fallback_analysis
from .models import Task, UnemploymentHistory, ValidationLog
from .predictor import estimate_unemployment_trend


class ENETaskValidationAndStatsTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_rejects_off_domain_task_with_400_and_logs_it(self):
        response = self.client.post(
            "/api/tasks/",
            {"title": "hacer comprar", "description": "comprar frutas en la feria"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Task.objects.count(), 0)
        self.assertEqual(ValidationLog.objects.filter(is_valid=False).count(), 1)

    def test_creates_valid_ene_task_with_201_and_updates_stats(self):
        response = self.client.post(
            "/api/tasks/",
            {
                "title": "Revisar ocupación en la Región Metropolitana",
                "description": "Analizar variación de personas ocupadas según datos ENE",
            },
            format="json",
        )
        self.assertIn(response.status_code, (status.HTTP_200_OK, status.HTTP_201_CREATED))
        self.assertEqual(Task.objects.count(), 1)
        self.assertEqual(ValidationLog.objects.filter(is_valid=True).count(), 1)

        stats_res = self.client.get("/api/stats/")
        self.assertEqual(stats_res.status_code, status.HTTP_200_OK)
        self.assertEqual(stats_res.data["total"], 1)
        self.assertEqual(stats_res.data["valid_count"], 1)

    def test_predictor_handles_numeric_series(self):
        result = estimate_unemployment_trend([8.5, 8.7, 8.9])
        self.assertIsNotNone(result)

    def test_fallback_analysis_returns_dict(self):
        res = fallback_analysis("Tasa de desocupación ENE", "Trimestre móvil nacional")
        self.assertIsInstance(res, dict)
        self.assertIn("is_consistent_with_unemployment", res)
