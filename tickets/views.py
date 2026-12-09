from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .forms import TicketForm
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