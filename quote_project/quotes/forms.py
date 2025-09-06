from django import forms
from .models import Quote, Source

class QuoteForm(forms.Form):
    source_name = forms.CharField(max_length=200, label='Название источника')
    source_type = forms.ChoiceField(
        choices=Source.type_choices, 
        label='Тип источника',
        initial='other'
    )
    text = forms.CharField(widget=forms.Textarea, label='Текст цитаты')
    base_weight = forms.IntegerField(min_value=1, initial=1, label='Базовый вес')
    
    def clean(self):
        cleaned_data = super().clean()
        text = cleaned_data.get('text')
        source_name = cleaned_data.get('source_name')
        
        # Проверка на дубликаты
        if text and Quote.objects.filter(text=text).exists():
            raise forms.ValidationError('Такая цитата уже существует')
        
        # Проверка лимита цитат для источника
        if source_name:
            try:
                source = Source.objects.get(name=source_name)
                if source.quotes.count() >= 3:
                    raise forms.ValidationError('У одного источника не может быть больше трех цитат')
            except Source.DoesNotExist:
                # Если источник не существует, лимит не превышен
                pass
        
        return cleaned_data
    
    def save(self):
        source_name = self.cleaned_data['source_name']
        source_type = self.cleaned_data['source_type']
        text = self.cleaned_data['text']
        base_weight = self.cleaned_data['base_weight']
        
        # Получаем или создаем источник
        source, created = Source.objects.get_or_create(
            name=source_name,
            defaults={'type': source_type}
        )
        
        # Создаем цитату
        quote = Quote.objects.create(
            text=text,
            source=source,
            base_weight=base_weight
        )
        
        return quote