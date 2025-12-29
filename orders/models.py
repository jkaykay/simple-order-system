from django.db import models
from users.models import User
import uuid

class Item(models.Model):
    DIETARY_CHOICES = [
        ('none', 'No Dietary Info'),
        ('v', 'Vegetarian'),
        ('vg', 'Vegan'),
        ('gf', 'Gluten Free'),
        ('df', 'Dairy Free'),
        ('n', 'Contains Nuts'),
        ('s', 'Contains Seafood'),
        ('e', 'Contains Eggs'),
        ('so', 'Contains Soy'),
        ('c', 'Contains Celery'),
        ('m', 'Contains Mustard'),
        ('ss', 'Contains Sesame'),
        ('sf', 'Contains Shellfish'),
        ('h', 'Halal'),
    ]
    type = [
        (0, "Type"),
        (1, "Main"),
        (2, "Side"),
        (3, "Drink"),
        (4, "Dessert"),
    ]

    image = models.ImageField(default='static/images/dawg.jpg', upload_to='images/')
    name = models.CharField(max_length=200)
    dietary_info = models.CharField(
        max_length=500,  # Increased to store multiple comma-separated values
        default='none',
        verbose_name='Dietary Information'
    )
    price = models.DecimalField(decimal_places=2,max_digits=4)
    type = models.IntegerField(choices=type, default=0)

    def __str__(self):
        return f'{self.name} - {self.price}'

    def remove_on_image_update(self):
        try:
            # is the object in the database yet?
            obj = Item.objects.get(id=self.id)
        except Item.DoesNotExist:
            # object is not in db, nothing to worry about
            return
        # is the save due to an update of the actual image file?
        if obj.image and self.image and obj.image != self.image:
            # delete the old image file from the storage in favor of the new file
            obj.image.delete()

    def set_dietary_info(self, values):
        self.dietary_info = ','.join(values) if values else 'none'

    def get_dietary_info(self):
        return self.dietary_info.split(',') if self.dietary_info != 'none' else ['none']

    def delete(self, *args, **kwargs):
        # object is being removed from db, remove the file from storage first
        self.image.delete()
        return super(Item, self).delete(*args, **kwargs)

    def save(self, *args, **kwargs):
        # object is possibly being updated, if so, clean up.
        self.remove_on_image_update()
        return super(Item, self).save(*args, **kwargs)

class Order(models.Model):
    username = models.ForeignKey(User, on_delete=models.CASCADE)
    itemid = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='orders')
    count = models.IntegerField(default=1)
    table = models.IntegerField()
    notes = models.CharField(max_length=500, default="")
    status = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    order_group = models.UUIDField(default=uuid.uuid4, editable=False)  # Unique identifier for grouped orders

    class Meta:
        unique_together = ('id', 'username', 'itemid')  # Composite key
        constraints = [
            models.UniqueConstraint(
                fields=['id', 'username', 'itemid'],
                name='unique_order_item'
            )
        ]

    def __str__(self):
        return f'Order {self.id} - {self.itemid.name} x{self.count}'

    @property
    def type(self):
        """Get the type directly from the associated item"""
        return self.itemid.type