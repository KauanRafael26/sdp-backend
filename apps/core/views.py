from django.shortcuts import render
from django.db import OperationalError, connection
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

class HealthCheckView(APIView):
  authentication_classes = []
  permission_classes = [AllowAny]

  def get(self, request):
    try:
      with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
    except OperationalError:
      return Response(
        {"status": "error", "database": "unavailable"},
        status=status.HTTP_503_SERVICE_UNAVAILABLE,
      )

    return Response(
      {"status": "ok", "database": "connected"},
      status=status.HTTP_200_OK,
    )