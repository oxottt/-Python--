from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from .models import Quote, Source
from .forms import QuoteForm

def random_quote(request):
    quote = Quote.get_random()
    if quote:
        quote.views += 1
        quote.save()
    
    return render(request, 'quotes/random_quote.html', {'quote': quote})

def add_quote(request):
    if request.method == 'POST':
        form = QuoteForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                messages.success(request, 'Цитата успешно добавлена!')
                return redirect('random_quote')
            except Exception as e:
                messages.error(request, f'Ошибка при добавлении цитаты: {str(e)}')
    else:
        form = QuoteForm()
    
    return render(request, 'quotes/add_quote.html', {'form': form})

@csrf_exempt
def like_quote(request, quote_id):
    if request.method == 'POST':
        quote = get_object_or_404(Quote, id=quote_id)
        quote.add_like()
        return JsonResponse({
            'likes': quote.likes, 
            'dislikes': quote.dislikes,
            'weight': quote.weight
        })
    return JsonResponse({'error': 'Invalid request method'})

@csrf_exempt
def dislike_quote(request, quote_id):
    if request.method == 'POST':
        quote = get_object_or_404(Quote, id=quote_id)
        quote.add_dislike()
        return JsonResponse({
            'likes': quote.likes, 
            'dislikes': quote.dislikes,
            'weight': quote.weight
        })
    return JsonResponse({'error': 'Invalid request method'})

def top_quotes(request):
    top_quotes = Quote.objects.all().order_by('-likes')[:10]
    return render(request, 'quotes/top_quotes.html', {'quotes': top_quotes})

def manage_quotes(request):
    quotes = Quote.objects.all().order_by('-created_at')
    return render(request, 'quotes/manage_quotes.html', {'quotes': quotes})

def delete_quote(request, quote_id):
    if request.method == 'POST':
        quote = get_object_or_404(Quote, id=quote_id)
        quote.delete()
        messages.success(request, 'Цитата успешно удалена!')
        return redirect('manage_quotes')
    else:
        messages.error(request, 'Неверный метод запроса')
        return redirect('manage_quotes')