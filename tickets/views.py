from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.core.exceptions import PermissionDenied

from .forms import TicketFilterForm, TicketForm, TicketUpdateForm
from .models import Ticket


@login_required
def my_tickets(request):
    tickets = Ticket.objects.filter(requester=request.user).order_by("-pk")
    return render(request, "tickets/my_tickets.html", {"tickets": tickets})


@login_required
def create_ticket(request):
    if request.method == "POST":
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.requester = request.user
            ticket.save()
            return redirect("my_tickets")
    else:
        form = TicketForm()

    return render(request, "tickets/create_ticket.html", {"form": form})

@login_required
def ticket_detail(request, pk):
    tickets = Ticket.objects.all()

    if not request.user.is_staff:
        tickets = tickets.filter(requester=request.user)

    ticket = get_object_or_404(tickets, pk=pk)

    return render(
        request,
        "tickets/ticket_detail.html",
        {"ticket": ticket},
    )

@login_required
def update_ticket(request, pk):
    if not request.user.is_active or not request.user.is_staff:
        raise PermissionDenied

    ticket = get_object_or_404(Ticket, pk=pk)

    if request.method == "POST":
        form = TicketUpdateForm(request.POST, instance=ticket)
        if form.is_valid():
            form.save()
            return redirect("ticket_detail", pk=ticket.pk)
    else:
        form = TicketUpdateForm(instance=ticket)

    return render(
        request,
        "tickets/update_ticket.html",
        {"form": form, "ticket": ticket},
    )

@login_required
def staff_queue(request):
    if not request.user.is_active or not request.user.is_staff:
        raise PermissionDenied

    form = TicketFilterForm(request.GET)
    tickets = Ticket.objects.select_related(
        "requester",
        "assignee",
    ).order_by("-pk")

    if form.is_valid():
        category = form.cleaned_data["category"]
        status = form.cleaned_data["status"]
        assignee = form.cleaned_data["assignee"]

        if category:
            tickets = tickets.filter(category=category)
        if status:
            tickets = tickets.filter(status=status)
        if assignee:
            tickets = tickets.filter(assignee=assignee)
    else:
        tickets = tickets.none()

    return render(
        request,
        "tickets/staff_queue.html",
        {"form": form, "tickets": tickets},
    )