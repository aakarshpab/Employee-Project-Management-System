from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Employee, Project


@login_required
def home(request):
    context = {
        'employee_count': Employee.objects.count(),
        'active_employee_count': Employee.objects.filter(is_active=True).count(),
        'project_count': Project.objects.count(),
        'completed_project_count': Project.objects.filter(status='Completed').count(),
    }
    return render(request, 'home.html', context)


@login_required
def employee_list(request):
    employees = Employee.objects.all().order_by('id')

    # Normal users never receive salary data from the database
    if not request.user.is_staff:
        employees = employees.defer('salary')

    department = request.GET.get('department', '').strip()
    search_query = request.GET.get('q', '').strip()

    departments = list(
        Employee.objects.order_by('department')
        .values_list('department', flat=True)
        .distinct()
    )

    if search_query:
        employees = employees.filter(
            Q(employee_id__icontains=search_query) |
            Q(name__icontains=search_query)
        )

    # Only accept departments that really exist
    if department in departments:
        employees = employees.filter(department=department)
    else:
        department = ''

    paginator = Paginator(employees, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'employees': page_obj,
        'page_obj': page_obj,
        'departments': departments,
        'selected_department': department,
        'search_query': search_query,
    }
    return render(request, 'employee_list.html', context)


@login_required
def employee_detail(request, id):
    qs = Employee.objects.all()
    if not request.user.is_staff:
        qs = qs.defer('salary')
    employee = get_object_or_404(qs, id=id)
    return render(request, 'employee_details.html', {'employee': employee})


@login_required
def project_list(request):
    projects = Project.objects.all()
    return render(request, 'project_list.html', {'projects': projects})


@login_required
def project_detail(request, id):
    project = get_object_or_404(Project, id=id)
    return render(request, 'project_details.html', {'project': project})