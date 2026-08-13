from rest_framework.response import Response
from rest_framework.decorators import api_view
from rest_framework import status
import os
from django.conf import settings
from .parser import get_summary, get_level_counts, get_services, get_top_users, analyze_log_file, get_hourly_stats, get_server_error_count

def get_file_path(file_id):
    file_path = os.path.join(settings.UPLOAD_DIR, file_id)
    if not os.path.exists(file_path):
        return None
    return file_path

@api_view(["POST"])
def upload_log(request):
    uploaded_file = request.FILES.get("file")
    if not uploaded_file:
        return Response(
            {"detail" : "No file provided"},
            status=status.HTTP_400_BAD_REQUEST
        )
    upload_dir = settings.UPLOAD_DIR

     # Create uploads folder if it doesn't exist
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join (upload_dir, uploaded_file.name)
    total_lines = 0
    with open(file_path,"wb+") as destination:
        for chunk in uploaded_file.chunks():
            destination.write(chunk)

    #Count lines
    with open(file_path, "r", encoding="utf-8") as file:
        for line in file:
            total_lines += 1

    return Response({
        "file_id": uploaded_file.name,
        "total_lines":total_lines
    }, status=status.HTTP_201_CREATED)
    
@api_view(["GET"])
def list_logs(request):
    upload_directory = settings.UPLOAD_DIR
    if not os.path.exists(upload_directory):
        return Response({"files" : []})
    files = os.listdir(upload_directory)
    log_files = []
    for file_name in files:
        if file_name.endswith(".log"):
            log_files.append(file_name)
    log_files.sort()
    return Response({"files" : log_files})

@api_view(["GET"])
def summary(request, file_id):
    file_path = get_file_path(file_id)
    if file_path is None:
        return Response(
            {"error" : "file not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    result = get_summary(file_path)
    result["file_id"] = file_id
    return Response(result)

@api_view(["GET"])
def levels(request, file_id):
    file_path = get_file_path(file_id)
    if file_path is None:
        return Response(
            {"error": "file not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    result = get_level_counts(file_path)
    return Response(result)    

@api_view(["GET"])
def services(request, file_id):
    file_path = get_file_path(file_id)
    if file_path is None:
        return Response(
            {"error" : "file not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    result = get_services(file_path)
    return Response({"services" : result})


@api_view(["GET"])
def top_users(request, file_id):
    file_path = get_file_path(file_id)
    if file_path is None:
        return Response(
            {"error":"file not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    limit = request.query_params.get("limit","5")
    try:
        limit = int(limit)
    except ValueError:
        return Response(
            {"error" : "limit must be an integer"},
            status=status.HTTP_400_BAD_REQUEST
        )
    if limit <= 0:
        return Response(
            {"error": "limit must be greater than 0"},
            status=status.HTTP_400_BAD_REQUEST
        )
    users = get_top_users(file_path, limit)
    return Response({
        "limit":limit,
        "users":users
    })

@api_view(["GET"])
def report(request, file_id):
    file_path = get_file_path(file_id)
    if file_path is None:
        return Response(
            {"error": "file not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    report_data = analyze_log_file(file_path)
    report_data["summary"]["file_id"] = file_id
    return Response(report_data)


@api_view(["DELETE"])
def delete_log(request, file_id):
    file_path = get_file_path(file_id)
    if file_path is None:
        return Response(
            {"error" : "file not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    os.remove(file_path)
    return Response({
        "message" : "file deleted successfully",
        "file_id" : file_id
    })

@api_view(["GET"])
def hourly(request, file_id):
    file_path = get_file_path(file_id)
    if file_path is None:
        return Response(
            {"error" : "file not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    result = get_hourly_stats(file_path)
    return Response(result)

@api_view(["GET"])
def server_errors(request, file_id):
    file_path = get_file_path(file_id)
    if file_path is None:
        return Response(
            {"error" : "file not found"},
            status=status.HTTP_404_NOT_FOUND
        )
    count = get_server_error_count(file_path)

    return Response({"server_error_count_status_gte_500": count})