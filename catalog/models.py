from django.db import models
from django.urls import reverse
from django.utils.text import slugify

class Category(models.Model):

    name = models.CharField('Название', max_length=100, unique=True)
    slug = models.SlugField('ЧПУ-ссылка', max_length=120, unique=True, blank=True)

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'
        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('catalog:product_list') + f'?category={self.slug}'

class Product(models.Model):

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='products',
        verbose_name='Категория',
    )
    title = models.CharField('Название', max_length=200)
    description = models.TextField('Описание')
    price = models.DecimalField('Цена', max_digits=10, decimal_places=2)
    stock_quantity = models.PositiveIntegerField('Остаток на складе', default=0)
    image_url = models.URLField('Ссылка на изображение', max_length=500, blank=True)
    created_at = models.DateTimeField('Дата добавления', auto_now_add=True)

    class Meta:
        verbose_name = 'Товар'
        verbose_name_plural = 'Товары'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['category']),
        ]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('catalog:product_detail', args=[self.pk])

    @property
    def in_stock(self):
        return self.stock_quantity > 0

