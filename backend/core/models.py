from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class District(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.code} - {self.name}"

class Profile(models.Model):
    # link Django user to a district (optional)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    district = models.ForeignKey(District, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return f"Profile: {self.user.username} -> {self.district}"

class Task(models.Model):
    TASK_STATUS = [('draft','Draft'),('published','Published'),('completed','Completed')]
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    published_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='published_tasks')
    status = models.CharField(max_length=20, choices=TASK_STATUS, default='draft')
    cutoff = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    # JSON schema describing columns/rows/validation for AG Grid
    schema = models.JSONField(default=dict, blank=True)

    def is_past_cutoff(self):
        return self.cutoff and timezone.now() > self.cutoff

    def all_districts_submitted(self):
        from core.models import District
        total_districts = District.objects.count()
        submitted = self.submissions.count()
        return submitted >= total_districts

    def __str__(self):
        return self.title

class Submission(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='submissions')
    district = models.ForeignKey(District, on_delete=models.CASCADE)
    data = models.JSONField(default=dict)
    submitted_at = models.DateTimeField(auto_now_add=True)
    # validation meta
    is_valid = models.BooleanField(default=True)
    validation_errors = models.JSONField(default=list, blank=True)
    # audit
    submitted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='submissions')
    submitted_from_ip = models.CharField(max_length=50, blank=True)

    class Meta:
        unique_together = ('task','district')

    def __str__(self):
        return f"Submission: {self.task.id} - {self.district.code}"
