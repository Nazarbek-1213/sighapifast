import random
from datetime import timedelta, datetime

from django.conf.global_settings import ADMINS
from django.contrib.auth.models import AbstractUser
from django.core.validators import FileExtensionValidator
from django.db import models

from config.settings import EXPIRATION_TIME

from base.models import BaseModel

ORDINARY_USER,ADMIN,MANAGER=('ordinary_user','admin','manager')
NEW,CODE_VERIFY,DONE,PHOTO_DONE = ('new','code_verify','done','photo_done')
VIA_EMAIL, VIA_PHONE=('via_email','via_phone')


class CustomUser(AbstractUser):
    USER_ROLES=(
        (ORDINARY_USER,ORDINARY_USER),
        (ADMIN, ADMIN),
        (MANAGER,MANAGER)
    )
    USER_STATUS=(
    (NEW,NEW),
    (CODE_VERIFY, CODE_VERIFY),
    (DONE,DONE),
    (PHOTO_DONE,PHOTO_DONE)
    )

    USER_AUTH_TYPE=(
    (VIA_EMAIL,VIA_EMAIL),
    (VIA_PHONE, VIA_PHONE)
    )

    user_role=models.CharField(max_length=20, choices=USER_ROLES, default=ORDINARY_USER)
    user_status=models.CharField(max_length=20, choices=USER_STATUS, default=NEW)
    user_auth_type=models.CharField(max_length=20,choices=USER_AUTH_TYPE)
    email=models.CharField(blank=True,unique=True,null=True)
    phone_number=models.CharField(max_length=13,blank=True,unique=True,null=True)
    photo=models.ImageField(upload_to='user/',validators=[FileExtensionValidator(allowed_extensions=['png','jpg','pdf'])])

    def __str__(self):
        return self.username

    def create_code(self,verify_type):
        code=''.join(str(random.randint(1000))[-1]for _ in range(4))

class CodeVerify(BaseModel):
    VERIFY_TYPE = (
        (VIA_EMAIL, VIA_EMAIL),
        (VIA_PHONE, VIA_PHONE),
    )

    code = models.CharField(max_length=4, blank=True, null=True)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='codes')
    verify_type = models.CharField(max_length=20, choices=VERIFY_TYPE)
    is_active = models.BooleanField(default=False)
    expiration_time = models.DateTimeField()

    def __str__(self):
        return f'{self.user}| {self.username}'

    def save(self, *args,**kwargs):
        self.expiration_time=datetime.now()+timedelta(minutes=EXPIRATION_TIME)
        super(CODE_VERIFY,self).save(*args,**kwargs)
