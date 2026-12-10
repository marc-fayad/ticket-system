# TicketQueue
### A streamlined shared ticketing system for an IT team.

TicketQueue gives small IT teams one place to track helpdesk requests, identity & access management procedures, and internal project tasks. Requesters can see the status of their tickets, and staff can share queues to see what needs attention, reassign tasks, and note progress for the sake of review.

The application supports authenticated ticket submission, ticket details, and a My Tickets page for requesters. Staff can view the shared queue, filter tickets by category, status, and assignee, assign tickets to active staff accounts, and update ticket status.

## Installation

TicketQueue requires Python 3.11 and Git. The following commands are for Windows PowerShell.

Clone the repository and open the cloned folder in your terminal.

```powershell
git clone https://github.com/marc-fayad/ticket-system.git
cd ticket-system
```

From the folder containing `manage.py`, create a virtual environment, install the dependencies, and initialize the SQLite database.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
```

## Usage

Create a local account the first time you set up TicketQueue. Follow the prompts to choose a username and password.

```powershell
.\.venv\Scripts\python.exe manage.py createsuperuser
```

Start the development server.

```powershell
.\.venv\Scripts\python.exe manage.py runserver
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) and sign in with the account you created. TicketQueue opens the **My Tickets** page. A fresh database shows an empty ticket list.

Press **Ctrl+C** in the terminal to stop the server.

## Live Application

[Open TicketQueue](https://ticket-system-ns1n.onrender.com/)

TicketQueue is hosted on Render with a PostgreSQL database. The free
web service may take about a minute to respond after being inactive.

Demonstration accounts are available for peer review. Passwords are
provided separately through Canvas.

| Account | Access |
| --- | --- |
| demo_requester | Submit tickets and view their own tickets |
| demo_staff | View, assign, and update all tickets through the staff queue |

Use fictional information when testing.

## Security and Permissions

Ticket pages require authentication. Requesters can view their own
tickets, while active staff can manage all tickets. This MVP uses a
single shared staff queue.

The server assigns new tickets to the signed-in requester. Submitted
requester, status, and assignee values cannot override this behavior.
Only staff can update assignment and status.

Django forms validate required fields, title length, category, status,
and assignee choices. POST forms include CSRF protection, and Django
templates escape user-entered text.

The deployment uses HTTPS, secure session and CSRF cookies, and
environment variables for the secret key and database connection.

## Testing

Run the automated tests from the project folder with the virtual
environment active:

```powershell
python manage.py test tickets --verbosity 2
```

The 13 automated tests cover ticket creation, invalid input, requester
impersonation attempts, ticket visibility, unauthorized access,
staff updates, and queue filtering.

GitHub Actions runs configuration checks, migration checks, and the
automated tests on pushes and pull requests.

[View GitHub Actions runs](https://github.com/marc-fayad/ticket-system/actions)

### Live Verification

| Test | Expected outcome | Actual outcome |
| --- | --- | --- |
| Requester submits a ticket | Ticket appears as Open under that requester | Passed |
| Staff assigns and updates the ticket | Assignee and status are saved | Passed |
| Requester checks the updated ticket | In Progress is displayed | Passed |
| Requester opens the staff queue directly | Access is denied with HTTP 403 | Passed |

## Deployment Configuration

The Render service uses these commands:

- Build command: `bash build.sh`
- Start command: `python -m gunicorn config.wsgi:application --bind 0.0.0.0:$PORT`

Configure `SECRET_KEY`, `DATABASE_URL`, `DEBUG=false`, and
`PYTHON_VERSION=3.11.9` in Render. Render provides `RENDER` and
`RENDER_EXTERNAL_HOSTNAME`.

Local development uses SQLite. The Render deployment uses PostgreSQL.
Accounts and tickets are stored separately in each environment.

## Remaining Limitations

Staff have access to all tickets. Department-specific queue permissions
are not implemented. Accounts are created by an administrator.

The free Render PostgreSQL database expires 30 days after creation.
Hosting and database availability must be maintained for peer review.

## License

TicketQueue is licensed under the [MIT License](LICENSE).
