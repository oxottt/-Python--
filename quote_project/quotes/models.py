from django.db import models
from django.core.exceptions import ValidationError
import random

class Source(models.Model):
    name = models.CharField(max_length=200, unique=True)
    type_choices = [
        ('movie', 'Фильм'),
        ('book', 'Книга'),
        ('other', 'Другое'),
    ]
    type = models.CharField(max_length=10, choices=type_choices, default='other')
    
    def __str__(self):
        return f"{self.get_type_display()}: {self.name}"
    
    def quote_count(self):
        return self.quotes.count()

class Quote(models.Model):
    text = models.TextField(unique=True)
    source = models.ForeignKey(Source, on_delete=models.CASCADE, related_name='quotes')
    base_weight = models.PositiveIntegerField(default=1, verbose_name="Базовый вес")
    likes = models.PositiveIntegerField(default=0)
    dislikes = models.PositiveIntegerField(default=0)
    views = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    @property
    def weight(self):
        # Вычисляемый вес: базовый вес + лайки - дизлайки (минимум 1)
        calculated_weight = self.base_weight + self.likes - self.dislikes
        return max(1, calculated_weight)
    
    def clean(self):
        # Проверяем, что у источника не больше 3 цитат
        if not self.pk and self.source.quotes.count() >= 3:
            raise ValidationError('У одного источника не может быть больше трех цитат')
    
    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f'"{self.text[:50]}..." from {self.source}'
    
    @classmethod
    def get_random(cls):
        # Выбор случайной цитаты с учетом веса
        quotes = list(cls.objects.all())
        if not quotes:
            return None
        
        weights = [quote.weight for quote in quotes]
        return random.choices(quotes, weights=weights, k=1)[0]
    
    def add_like(self):
        self.likes += 1
        self.save()
    
    def add_dislike(self):
        self.dislikes += 1
        self.save()