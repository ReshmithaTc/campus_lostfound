from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse


CATEGORY_CHOICES = [
    ('electronics', 'Electronics'),
    ('id_card', 'ID Card / Documents'),
    ('books', 'Books & Stationery'),
    ('clothing', 'Clothing & Accessories'),
    ('keys', 'Keys'),
    ('bags', 'Bags'),
    ('other', 'Other'),
]

STATUS_CHOICES = [
    ('lost', 'Lost'),
    ('found', 'Found'),
]


class Item(models.Model):
    title = models.CharField(max_length=150)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    status = models.CharField(max_length=5, choices=STATUS_CHOICES)
    location = models.CharField(max_length=150, help_text="Where it was lost/found on campus")
    date_reported = models.DateField(help_text="Date the item was lost or found")
    image = models.ImageField(upload_to='item_images/', blank=True, null=True)

    reported_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reported_items')
    contact_info = models.CharField(max_length=150, help_text="Email or phone to reach you")

    is_resolved = models.BooleanField(default=False)
    claimed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='claimed_items'
    )
    resolved_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"[{self.get_status_display()}] {self.title}"

    def get_absolute_url(self):
        return reverse('item_detail', kwargs={'pk': self.pk})


class Comment(models.Model):
    """Lets people ask questions or provide leads on an item."""
    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']

    def __str__(self):
        return f"Comment by {self.author} on {self.item}"
