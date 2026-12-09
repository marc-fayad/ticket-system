from django import forms
from django.contrib.auth import get_user_model
from .models import Ticket


class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["title", "category", "description"]

class TicketUpdateForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["assignee", "status"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["assignee"].queryset = (
            get_user_model().objects.filter(
                is_staff=True,
                is_active=True,
            )
        )

class TicketFilterForm(forms.Form):
    category = forms.ChoiceField(
        choices=[("", "All categories"), *Ticket.Category.choices],
        required=False,
    )
    status = forms.ChoiceField(
        choices=[("", "All statuses"), *Ticket.Status.choices],
        required=False,
    )
    assignee = forms.ModelChoiceField(
        queryset=get_user_model().objects.none(),
        required=False,
        empty_label="All assignees",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["assignee"].queryset = (
            get_user_model().objects.filter(
                is_staff=True,
                is_active=True,
            )
        )