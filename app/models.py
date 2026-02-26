from tortoise import fields
from tortoise.models import Model


class User(Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100)
    email = fields.CharField(max_length=200, unique=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    bio = fields.TextField(null=True)

    class Meta:
        table = "users"

    def __str__(self) -> str:
        return self.name
