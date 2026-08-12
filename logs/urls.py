from django.urls import path
from .views import upload_log, list_logs, delete_log, summary, levels, services, top_users, report, hourly, server_errors

urlpatterns = [
    path("logs", upload_log),
    path("logs_list", list_logs),
    path("logs/<str:file_id>/summary",summary),
    path("logs/<str:file_id>/levels", levels),
    path("logs/<str:file_id>/services", services),
    path("logs/<str:file_id>/users/top",top_users),
    path("logs/<str:file_id>/report",report),
    path("logs/<str:file_id>",delete_log),
    path("logs/<str:file_id>/hourly",hourly),
    path("logs/<str:file_id>/server_errors",server_errors),
]