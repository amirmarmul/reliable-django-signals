# Reliable Django Signals

This project demonstrates the implementation of *reliable signals* in Django using the new **Django Tasks Framework** (available starting from Django 6.0) and the third-party `django_task_db` library.

## 💡 Idea

Django signals are extremely useful for decoupling modules and implementing complicated workflows, for example, separating a `Payment` module from an `Order` module. However, Django's underlying transport for signals is executed synchronously. This makes them prone to several issues:
- **Circular Dependencies**: Inter-module circular dependencies can occur when a process from one model directly affects another model that also imports the original module.
- **Unreliable Execution**: If an error occurs in the *receiver*, the entire business process can be halted without an automatic *retry* mechanism.

As a solution, [Haki Benita (Reliable Django Signals)](https://hakibenita.com/django-reliable-signals) proposes using *background tasks* (a database-based queue system) as an alternative transport layer to execute *signal receivers*.

By integrating a Database-backed Task Queue:
1. Signal dispatching (*enqueueing*) is performed within the **same database transaction** as the *sender*.
2. Once the sender's transaction succeeds (*commits*), background *task workers* will immediately see and start executing the enqueued *receivers*.
3. If the sender's transaction fails (*rollbacks*), the enqueued *receiver tasks* are also rolled back, preventing data inconsistencies.
4. If a *receiver* encounters an error, the *worker* can safely perform a *retry* mechanism without disrupting the main user request-response cycle.
5. Heavy or mission-critical signals do not block responses to the client.

## 🚀 Project Setup

Here is a complete guide to setting up your project to use this feature.

### 1. Minimum System Requirements
Ensure your Python and Django environments meet the following minimum standards:
- Python 3.10 or higher
- Django >= 6.0 (the version where the Django Tasks Framework was introduced)
- SQLite Database (used as the default database)

### 2. Package Installation
Use a Python package manager like `uv` (or `pip`) to install Django and `django_task_db`:

```bash
uv add "Django>=6"
uv add django_task_db
```

*(Or using pip: `pip install "Django>=6" django_task_db`)*

### 3. `settings.py` Configuration
You need to register the supporting applications and adjust the default configuration for Django's Task system.

Add `django_task_db` and its database backend to your `INSTALLED_APPS` list:

```python
# settings.py

INSTALLED_APPS = [
    # ... other django apps ...
    'django_task_db',
]
```

Add a `TASKS` dictionary to configure the database backend as the default queue manager:

```python
# settings.py

TASKS = {
    'default': {
        'BACKEND': 'django_tasks_db.DatabaseBackend',
        'QUEUES': ['default'],
    }
}
```

Ensure you are using SQLite as your primary database (the default in Django):

```python
# settings.py
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

### 4. Execute Database Migrations
Since we are using a database backend to track queue statuses, additional tables are required in the main database. Run migrations with the following command:

```bash
python manage.py migrate
```

### 5. Run the Task Worker
Finally, for the queued signals to be executed in the background, you must run a separate *worker process* (make sure to run it alongside your `runserver` web server in another terminal).

```bash
# To run the background worker
python manage.py runtasksworker
```

---
*By following this approach, Django Signals in your project will avoid timeouts, accidental deadlocks, and ensure consistent execution.*
