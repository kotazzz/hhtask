from enum import IntFlag, auto
from tortoise import fields
from tortoise.models import Model

class PermissionActions(IntFlag):
    READ = auto()
    WRITE = auto()
    DELETE = auto()


class User(Model):
    id = fields.IntField(primary_key=True)
    username = fields.CharField(max_length=50, unique=True, db_index=True)
    email = fields.CharField(max_length=100, unique=True, db_index=True)
    hashed_password = fields.CharField(max_length=255)
    token_version = fields.IntField(default=0)
    is_active = fields.BooleanField(default=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    role: fields.ForeignKeyRelation["Role"] = fields.ForeignKeyField(
        "models.Role", related_name="users", on_delete=fields.CASCADE
    )
    
    class Meta:
        table = "users"
    
    def __str__(self):
        return f"User: {self.username}"


class Role(Model):
    id = fields.IntField(primary_key=True)
    name = fields.CharField(max_length=50, unique=True)
    description = fields.TextField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    users: fields.ReverseRelation["User"]
    
    permissions: fields.ReverseRelation["Permission"]
    
    class Meta:
        table = "roles"
    
    def __str__(self):
        return f"Role: {self.name}"


class Resource(Model):
    id = fields.IntField(primary_key=True)
    name = fields.CharField(max_length=50, unique=True)
    description = fields.TextField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    permissions: fields.ReverseRelation["Permission"]
    
    class Meta:
        table = "resources"
    
    def __str__(self):
        return f"Resource: {self.name}"


class Permission(Model):
    id = fields.IntField(primary_key=True)

    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    
    role: fields.ForeignKeyRelation[Role] = fields.ForeignKeyField(
        "models.Role", related_name="permissions", on_delete=fields.CASCADE
    )
    
    resource: fields.ForeignKeyRelation[Resource] = fields.ForeignKeyField(
        "models.Resource", related_name="permissions", on_delete=fields.CASCADE
    )

    actions = fields.IntField()
    
    class Meta:
        table = "permissions"
        unique_together = (("role", "resource"),)
    
    def __str__(self):
        actions = PermissionActions(self.actions).name
        return f"Permission: {self.role.name} -> {self.resource.name} [{actions}]"
