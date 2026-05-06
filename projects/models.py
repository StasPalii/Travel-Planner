from django.db import models

class Project(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True,null=True)
    start_date = models.DateField(blank=True, null=True)
    is_completed = models.BooleanField(default=False)


    def __str__(self):
        return self.name

class Place(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="places")
    external_id = models.IntegerField()
    name = models.CharField(max_length=255)
    visited = models.BooleanField(default=False)
    notes = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = ('project', 'external_id')

    def __str__(self):
        return self.name
