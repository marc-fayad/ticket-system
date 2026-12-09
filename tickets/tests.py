from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Ticket


class TicketTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        User = get_user_model()

        cls.requester = User.objects.create_user(username="requester")
        cls.other_user = User.objects.create_user(username="other")
        cls.staff = User.objects.create_user(
            username="staff",
            is_staff=True,
        )

        cls.ticket = Ticket.objects.create(
            title="VPN connection problem",
            description="The VPN disconnects after sign-in.",
            category=Ticket.Category.HELPDESK,
            requester=cls.requester,
        )

    def setUp(self):
        self.client.force_login(self.requester)

    def ticket_data(self, **changes):
        data = {
            "title": "Finance dashboard access",
            "description": "I need access for monthly reporting.",
            "category": Ticket.Category.IAM,
        }
        data.update(changes)
        return data

    def test_anonymous_users_must_sign_in(self):
        self.client.logout()

        urls = [
            reverse("my_tickets"),
            reverse("create_ticket"),
            reverse("ticket_detail", args=[self.ticket.pk]),
            reverse("update_ticket", args=[self.ticket.pk]),
            reverse("staff_queue"),
        ]

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(
                    response,
                    f"{reverse('login')}?next={url}",
                )

    def test_requester_can_create_ticket(self):
        response = self.client.post(
            reverse("create_ticket"),
            self.ticket_data(),
        )

        self.assertRedirects(response, reverse("my_tickets"))

        ticket = Ticket.objects.get(title="Finance dashboard access")
        self.assertEqual(ticket.requester, self.requester)
        self.assertEqual(ticket.status, Ticket.Status.OPEN)
        self.assertIsNone(ticket.assignee)

    def test_requester_cannot_forge_owner_status_or_assignee(self):
        response = self.client.post(
            reverse("create_ticket"),
            self.ticket_data(
                requester=self.other_user.pk,
                status=Ticket.Status.CLOSED,
                assignee=self.staff.pk,
            ),
        )

        self.assertRedirects(response, reverse("my_tickets"))

        ticket = Ticket.objects.get(title="Finance dashboard access")
        self.assertEqual(ticket.requester, self.requester)
        self.assertEqual(ticket.status, Ticket.Status.OPEN)
        self.assertIsNone(ticket.assignee)

    def test_invalid_ticket_input_is_rejected(self):
        invalid_inputs = [
            {"title": ""},
            {"title": " "},
            {"title": "x" * 151},
            {"description": ""},
            {"category": "invalid-category"},
        ]

        for changes in invalid_inputs:
            with self.subTest(changes=changes):
                count_before = Ticket.objects.count()
                response = self.client.post(
                    reverse("create_ticket"),
                    self.ticket_data(**changes),
                )

                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context["form"].errors)
                self.assertEqual(Ticket.objects.count(), count_before)

    def test_my_tickets_only_lists_requesters_tickets(self):
        other_ticket = Ticket.objects.create(
            title="Another employee's private ticket",
            description="Private request.",
            category=Ticket.Category.IAM,
            requester=self.other_user,
        )

        response = self.client.get(reverse("my_tickets"))

        self.assertContains(response, self.ticket.title)
        self.assertNotContains(response, other_ticket.title)

    def test_requester_can_view_own_ticket(self):
        response = self.client.get(
            reverse("ticket_detail", args=[self.ticket.pk]),
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.ticket.description)

    def test_requester_cannot_view_another_users_ticket(self):
        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse("ticket_detail", args=[self.ticket.pk]),
        )

        self.assertEqual(response.status_code, 404)
        self.assertNotContains(
            response,
            self.ticket.description,
            status_code=404,
        )

    def test_requester_cannot_access_staff_queue(self):
        response = self.client.get(reverse("staff_queue"))

        self.assertEqual(response.status_code, 403)

    def test_requester_cannot_edit_own_or_another_users_ticket(self):
        for user in [self.requester, self.other_user]:
            self.client.force_login(user)

            with self.subTest(username=user.username):
                url = reverse("update_ticket", args=[self.ticket.pk])
                self.assertEqual(self.client.get(url).status_code, 403)

                response = self.client.post(
                    url,
                    {
                        "status": Ticket.Status.CLOSED,
                        "assignee": self.staff.pk,
                    },
                )

                self.assertEqual(response.status_code, 403)
                self.ticket.refresh_from_db()
                self.assertEqual(self.ticket.status, Ticket.Status.OPEN)
                self.assertIsNone(self.ticket.assignee)

    def test_staff_can_view_and_update_ticket(self):
        self.client.force_login(self.staff)

        detail_url = reverse("ticket_detail", args=[self.ticket.pk])
        self.assertEqual(self.client.get(detail_url).status_code, 200)

        response = self.client.post(
            reverse("update_ticket", args=[self.ticket.pk]),
            {
                "status": Ticket.Status.IN_PROGRESS,
                "assignee": self.staff.pk,
            },
        )

        self.assertRedirects(response, detail_url)

        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.Status.IN_PROGRESS)
        self.assertEqual(self.ticket.assignee, self.staff)

        self.client.force_login(self.requester)
        response = self.client.get(reverse("my_tickets"))
        self.assertContains(response, "In Progress")

    def test_staff_cannot_assign_ticket_to_regular_requester(self):
        self.client.force_login(self.staff)

        response = self.client.post(
            reverse("update_ticket", args=[self.ticket.pk]),
            {
                "status": Ticket.Status.IN_PROGRESS,
                "assignee": self.other_user.pk,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("assignee", response.context["form"].errors)

        self.ticket.refresh_from_db()
        self.assertIsNone(self.ticket.assignee)
        self.assertEqual(self.ticket.status, Ticket.Status.OPEN)

    def test_staff_cannot_save_invalid_status(self):
        self.client.force_login(self.staff)

        response = self.client.post(
            reverse("update_ticket", args=[self.ticket.pk]),
            {"status": "invalid-status", "assignee": ""},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("status", response.context["form"].errors)

        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, Ticket.Status.OPEN)

    def test_staff_queue_filters_category_status_and_assignee(self):
        self.client.force_login(self.staff)

        matching_ticket = Ticket.objects.create(
            title="Assigned IAM request",
            description="Access request.",
            category=Ticket.Category.IAM,
            status=Ticket.Status.IN_PROGRESS,
            requester=self.other_user,
            assignee=self.staff,
        )

        filters = [
            {},
            {"category": Ticket.Category.IAM},
            {"status": Ticket.Status.IN_PROGRESS},
            {"assignee": self.staff.pk},
            {
                "category": Ticket.Category.IAM,
                "status": Ticket.Status.IN_PROGRESS,
                "assignee": self.staff.pk,
            },
        ]

        for query in filters:
            with self.subTest(query=query):
                response = self.client.get(reverse("staff_queue"), query)

                self.assertEqual(response.status_code, 200)
                tickets = list(response.context["tickets"])

                expected = [matching_ticket]
                if not query:
                    expected.append(self.ticket)

                self.assertEqual(tickets, expected)