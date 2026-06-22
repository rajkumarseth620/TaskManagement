from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Task

class TaskManagementTests(TestCase):
    def setUp(self):
        self.client = Client()
        # Create test users
        self.user1 = User.objects.create_user(username='user1', email='user1@test.com', password='password123')
        self.user2 = User.objects.create_user(username='user2', email='user2@test.com', password='password123')
        
        # Create initial tasks for user1
        self.task1 = Task.objects.create(
            user=self.user1,
            title='Task 1',
            description='Description 1',
            status='Pending'
        )
        self.task2 = Task.objects.create(
            user=self.user1,
            title='Task 2',
            description='Description 2',
            status='Completed'
        )
        # Create initial task for user2
        self.task3 = Task.objects.create(
            user=self.user2,
            title='Task 3',
            description='Description 3',
            status='Pending'
        )

    def test_home_page_redirects_authenticated_user(self):
        """Authenticated users should be redirected from home page to dashboard."""
        self.client.login(username='user1', password='password123')
        response = self.client.get(reverse('home'))
        self.assertRedirects(response, reverse('dashboard'))

    def test_unauthenticated_user_redirected_to_login(self):
        """Unauthenticated users should be redirected to login when accessing dashboard or CRUD."""
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_user_registration(self):
        """Users should be able to register, and then be logged in and redirected."""
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'email': 'newuser@test.com',
            'password1': 'Newpassword123!',
            'password2': 'Newpassword123!'
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_user_login_logout(self):
        """Users should be able to log in and out."""
        # Test Login
        response = self.client.post(reverse('login'), {
            'username': 'user1',
            'password': 'password123'
        })
        self.assertRedirects(response, reverse('dashboard'))
        
        # Test Logout
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('home'))

    def test_dashboard_shows_user_specific_tasks_and_kpis(self):
        """Dashboard should show only the logged-in user's tasks and accurate statistics."""
        self.client.login(username='user1', password='password123')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_color if hasattr(response, 'status_color') else response.status_code, 200)
        
        # Check task list content
        tasks = response.context['tasks']
        self.assertEqual(tasks.count(), 2)
        self.assertIn(self.task1, tasks)
        self.assertIn(self.task2, tasks)
        self.assertNotIn(self.task3, tasks)
        
        # Check KPI values
        self.assertEqual(response.context['total_count'], 2)
        self.assertEqual(response.context['completed_count'], 1)
        self.assertEqual(response.context['pending_count'], 1)

    def test_task_search(self):
        """Search functionality should filter tasks by title."""
        self.client.login(username='user1', password='password123')
        response = self.client.get(reverse('dashboard') + '?search=Task 1')
        self.assertEqual(response.status_code, 200)
        tasks = response.context['tasks']
        self.assertEqual(tasks.count(), 1)
        self.assertIn(self.task1, tasks)
        self.assertNotIn(self.task2, tasks)

    def test_task_status_filtering(self):
        """Dashboard filter options should filter tasks by Completed or Pending status."""
        self.client.login(username='user1', password='password123')
        
        # Test Pending filter
        response = self.client.get(reverse('dashboard') + '?status=Pending')
        self.assertEqual(response.status_code, 200)
        tasks = response.context['tasks']
        self.assertEqual(tasks.count(), 1)
        self.assertIn(self.task1, tasks)
        self.assertNotIn(self.task2, tasks)

        # Test Completed filter
        response = self.client.get(reverse('dashboard') + '?status=Completed')
        self.assertEqual(response.status_code, 200)
        tasks = response.context['tasks']
        self.assertEqual(tasks.count(), 1)
        self.assertIn(self.task2, tasks)
        self.assertNotIn(self.task1, tasks)

    def test_task_create(self):
        """Users should be able to create tasks, automatically assigned to themselves."""
        self.client.login(username='user1', password='password123')
        response = self.client.post(reverse('task_create'), {
            'title': 'New Test Task',
            'description': 'Test Description',
            'status': 'Pending'
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.assertTrue(Task.objects.filter(title='New Test Task', user=self.user1).exists())

    def test_task_edit(self):
        """Users should be able to edit their own tasks."""
        self.client.login(username='user1', password='password123')
        response = self.client.post(reverse('task_edit', args=[self.task1.pk]), {
            'title': 'Updated Task 1',
            'description': 'Updated Description',
            'status': 'Completed'
        })
        self.assertRedirects(response, reverse('dashboard'))
        self.task1.refresh_from_db()
        self.assertEqual(self.task1.title, 'Updated Task 1')
        self.assertEqual(self.task1.status, 'Completed')

    def test_task_edit_access_denied_for_other_users(self):
        """Users should be restricted from editing tasks owned by other users."""
        self.client.login(username='user2', password='password123')
        response = self.client.post(reverse('task_edit', args=[self.task1.pk]), {
            'title': 'Hack Title',
            'description': 'Hack Description',
            'status': 'Completed'
        })
        self.assertEqual(response.status_code, 404)  # Returns 404 since it filters by user
        self.task1.refresh_from_db()
        self.assertEqual(self.task1.title, 'Task 1')  # Remains unchanged

    def test_task_delete(self):
        """Users should be able to delete their own tasks via POST."""
        self.client.login(username='user1', password='password123')
        response = self.client.post(reverse('task_delete', args=[self.task1.pk]))
        self.assertRedirects(response, reverse('dashboard'))
        self.assertFalse(Task.objects.filter(pk=self.task1.pk).exists())

    def test_task_delete_access_denied_for_other_users(self):
        """Users should be restricted from deleting tasks owned by other users."""
        self.client.login(username='user2', password='password123')
        response = self.client.post(reverse('task_delete', args=[self.task1.pk]))
        self.assertEqual(response.status_code, 404)  # Returns 404 since it filters by user
        self.assertTrue(Task.objects.filter(pk=self.task1.pk).exists())  # Remains in DB
