from django.contrib import admin
from .models import Item, Comment


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'category', 'location', 'date_reported',
                     'reported_by', 'is_resolved', 'created_at')
    list_filter = ('status', 'category', 'is_resolved')
    search_fields = ('title', 'description', 'location')
    date_hierarchy = 'created_at'


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('item', 'author', 'created_at')
