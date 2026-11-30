from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import WorkshopForm, WorkshopProposalForm
from .models import Workshop, WorkshopProposal


def _paginate_queryset(request, queryset, per_page=5):
    """Paginate queryset safely, handling invalid and out-of-range page numbers."""
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get('page', 1)
    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    return page_obj


def workshop_list(request):
    """Display paginated workshops with optional search and status filter."""
    query = request.GET.get('q', '').strip()
    status_filter = request.GET.get('status', '').strip()

    workshops = Workshop.objects.select_related('created_by').all()
    if query:
        workshops = workshops.filter(
            Q(title__icontains=query)
            | Q(speaker_name__icontains=query)
            | Q(venue__icontains=query)
        )
    if status_filter and status_filter in dict(Workshop.STATUS_CHOICES):
        workshops = workshops.filter(status=status_filter)

    page_obj = _paginate_queryset(request, workshops, per_page=5)

    return render(
        request,
        'workshops/workshop_list.html',
        {
            'page_obj': page_obj,
            'query': query,
            'status_filter': status_filter,
            'status_choices': Workshop.STATUS_CHOICES,
            'total_count': workshops.count(),
        },
    )


def workshop_detail(request, pk):
    """Display full details for a single workshop."""
    workshop = get_object_or_404(Workshop.objects.select_related('created_by'), pk=pk)
    return render(request, 'workshops/workshop_detail.html', {'workshop': workshop})


@login_required
def workshop_create(request):
    """Create a new workshop record using Django ORM."""
    if request.method == 'POST':
        form = WorkshopForm(request.POST)
        if form.is_valid():
            workshop = form.save(commit=False)
            workshop.created_by = request.user
            workshop.save()
            messages.success(request, f'Workshop "{workshop.title}" created successfully.')
            return redirect('workshops:workshop_detail', pk=workshop.pk)
    else:
        form = WorkshopForm()

    return render(
        request,
        'workshops/workshop_form.html',
        {'form': form, 'page_title': 'Create Workshop', 'submit_label': 'Save Workshop'},
    )


@login_required
def workshop_update(request, pk):
    """Update an existing workshop record using Django ORM."""
    workshop = get_object_or_404(Workshop, pk=pk)
    if request.method == 'POST':
        form = WorkshopForm(request.POST, instance=workshop)
        if form.is_valid():
            form.save()
            messages.success(request, f'Workshop "{workshop.title}" updated successfully.')
            return redirect('workshops:workshop_detail', pk=workshop.pk)
    else:
        form = WorkshopForm(instance=workshop)

    return render(
        request,
        'workshops/workshop_form.html',
        {
            'form': form,
            'workshop': workshop,
            'page_title': f'Edit: {workshop.title}',
            'submit_label': 'Update Workshop',
        },
    )


@login_required
def workshop_delete(request, pk):
    """Confirm and delete a workshop record via POST."""
    workshop = get_object_or_404(Workshop, pk=pk)
    if request.method == 'POST':
        title = workshop.title
        workshop.delete()
        messages.success(request, f'Workshop "{title}" has been deleted.')
        return redirect('workshops:workshop_list')

    return render(request, 'workshops/workshop_confirm_delete.html', {'workshop': workshop})


def proposal_create(request):
    """Submit a validated workshop proposal."""
    if request.method == 'POST':
        form = WorkshopProposalForm(request.POST)
        if form.is_valid():
            proposal = form.save(commit=False)
            if request.user.is_authenticated:
                proposal.submitted_by = request.user
            proposal.save()
            messages.success(request, 'Your workshop proposal has been submitted for coordinator review.')
            return redirect('workshops:proposal_list')
    else:
        form = WorkshopProposalForm()

    return render(request, 'workshops/proposal_form.html', {'form': form})


def proposal_list(request):
    """List submitted workshop proposals with pagination."""
    proposals = WorkshopProposal.objects.select_related('submitted_by').all()
    page_obj = _paginate_queryset(request, proposals, per_page=5)
    return render(request, 'workshops/proposal_list.html', {'page_obj': page_obj})
