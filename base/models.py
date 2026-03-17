import uuid

from django.db import models
from django.db.models.fields import DateField


# Create your models here.

class BaseModel(models.Model):
    id=models.UUIDField(primary_key=True,editable=False,default=uuid.uuid4,unique=True)
    created_at=models.DateTimeField(auto_now_add=True      )
    updated_at=models.DateTimeField(auto_now_add=True)