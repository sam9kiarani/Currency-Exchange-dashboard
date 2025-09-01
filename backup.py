from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .forms import UserProfileForm
from django.views.decorators.csrf import csrf_exempt
import requests
from django.core.cache import cache

# Create your views here.
app_id = 'fbe1399bcb3342af9b01432e4c03c328'
url = f'https://openexchangerates.org/api/latest.json?app_id=fbe1399bcb3342af9b01432e4c03c328'
CACHE_TIMEOUT = 60 * 30  # Cache for 1 hour
#list of popular pairs we want to display
currency_codes = ['USD', 'KES', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF', 'CNY']
POPULAR_PAIRS = [(a,b) for a in currency_codes for b in currency_codes if a != b ]
def currency_rate(request):
    error = None
    currency_pairs = []

    try:
        #fetch data
        response = requests.get(url)
        data = response.json()
        rates = data.get('rates', {})

        if not rates:
            raise ValueError("No rates found in the response")
        #Add USD manually(not included in rates)
        currencies = sorted(rates.keys())
        if 'USD' not in rates:
            rates['USD'] = 1.0

        #Calculate only popular pairs
        for from_cur, to_cur in POPULAR_PAIRS:
            if from_cur == 'USD':
                rate = rates[to_cur]
            elif to_cur == 'USD':
                rate = 1 / rates[from_cur]
            else:
                rate = rates[to_cur] / rates[from_cur]
            currency_pairs.append({
                "pair": f"{from_cur} - {to_cur}",
                "rate": round(rate, 4)
            })

        #Handle form submission
        if request.method == 'POST':
            from_currency = request.POST.get('from_currency')
            to_currency = request.POST.get('to_currency')
            amount = request.POST.get('amount', '1')
            if selected_pair and amount:
                try:
                    amount = float(amount)
                    from_cur, to_cur = selected_pair.split(' - ')
                    if from_cur == 'USD':
                        rate = rates[to_cur]
                    elif to_cur == 'USD':
                        rate = 1 / rates[from_cur]
                    else:
                        rate = rates[to_cur] / rates[from_cur]
                    result = {
                        "pair": selected_pair,
                        "from_cur": from_cur,
                        "to_cur": to_cur,
                        "rate": round(rate, 4),
                        "amount": amount,
                        "converted_amount": round(amount * rate, 2)
                    }
                except ValueError:
                    error = "Invalid amount entered."
                    
    except Exception as e:
        error = str(e)
    
    return render(request, 'dashboard.html', {
        'currency_pairs': currency_pairs,
        'error': error,
        'result': result if 'result' in locals() else None
    })